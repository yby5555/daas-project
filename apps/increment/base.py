#!/usr/bin/env python
# -*- coding:utf-8 -*-
"""
    base.py
    ~~~~~~~~~~~~~~~~~~~~~~~
    Description of this file
    
    :author: yatming
    :copyright: (c) 2025, Tungee
    :date created: 2025/8/11
    :python version: 3.6

"""
import json
import os
from contextlib import suppress
from copy import deepcopy
from gc import collect

from pymongo import UpdateOne

from apps.configs import cluster_configs
from apps.extensions import logger
from apps.increment.oss_utils import IncrementDataOss
from apps.model.base import Base


class IncrementMeta(type):

    def __init__(cls, name, bases, attrs):
        db_module = attrs.get('db_module')
        if not db_module:
            raise AttributeError(f"Class {name} must define a 'db_module' attribute.")
        super(IncrementMeta, cls).__init__(name, bases, attrs)


class BaseProcessor(metaclass=IncrementMeta):
    db_module = Base
    batch_limit = 1000
    object_content_length_limit = 5 * 1024 * 1024 * 1024

    def __init__(self, oss_path, increment_type):
        self.oss_path = oss_path
        self.increment_type = increment_type
        self.local_path = ''

    def preprocess_doc(self, doc):
        """
        ## 数据预处理
        """
        return doc

    def sync2es(self, create_list, update_list):
        """
        ## 同步到es
        """
        logger.info('start sync2es...')
        create_ops = list()
        for doc in create_list:
            create_ops.append(doc)
            if len(create_ops) >= self.batch_limit:
                self.db_module.es_connector.create(create_ops)
                create_ops = list()
        if create_ops:
            self.db_module.es_connector.create(create_ops)
        del create_ops
        update_ops = list()
        for doc in update_list:
            update_ops.append(doc)
            if len(update_ops) >= self.batch_limit:
                self.db_module.es_connector.upsert(update_ops)
                update_ops = list()
        if update_ops:
            self.db_module.es_connector.upsert(update_ops)
        del update_ops
        logger.info('finish sync2es...')

    def download(self):
        with suppress(Exception):
            cl = IncrementDataOss.info(self.oss_path).content_length

            # 如果增量文件过大 就忽略处理
            if cl >= self.object_content_length_limit:
                logger.info(f"{self.increment_type} - {self.oss_path} length: {cl} too big and drop it")
                return

        local_dir_path = cluster_configs['increment']['download_path']
        file_name = os.path.basename(self.oss_path)
        download_path = f"{local_dir_path}/{file_name}"
        logger.info(f"start download {self.increment_type} - {self.oss_path}...")
        IncrementDataOss.download_file(self.oss_path, download_path)
        logger.info(f"finish download {self.increment_type} - {self.oss_path}.")
        self.local_path = download_path

    def delete_file(self):
        if not self.local_path:
            return
        if not os.path.exists(self.local_path):
            return
        os.remove(self.local_path)
        logger.info('remove file: %s' % self.local_path)

    def filter_doc(self, doc) -> bool:
        """
        ## 用于校验文档有效性的方法
        """
        raise NotImplementedError

    def check_file_duplicate(self):
        """
        ## 扫描文件每一行对文件中存在重复的数据进行去重

            公共方法只对_id进行去重
        """
        create_doc_dict = dict()
        update_doc_dict = dict()
        with open(self.local_path, 'r') as f:
            for string in f:
                string = string.strip()
                if not string:
                    continue
                document = json.loads(string)
                op_type = document.get("op_type")
                _doc = document.get("document") or dict()
                if not _doc:
                    continue
                doc = self.preprocess_doc(_doc)
                if not self.filter_doc(_doc):
                    continue
                doc_id = doc['_id']
                if op_type == 'create':
                    create_doc_dict[doc_id] = doc
                elif op_type == 'update':
                    update_doc_dict[doc_id] = doc

        return list(create_doc_dict.values()), list(update_doc_dict.values())

    def update_mongo_docs(self, update_list):
        ops = list()
        for doc in update_list:
            _id = doc.pop("_id", "")
            ops.append(UpdateOne({"_id": _id}, {"$set": doc}, upsert=True))
            if len(ops) >= self.batch_limit:
                self.db_module.p_col.bulk_write(ops)
                ops = list()
        if ops:
            self.db_module.p_col.bulk_write(ops)

    def insert_mongo_docs(self, create_list):
        ids = [_['_id'] for _ in create_list]
        exists_ids = self.db_module.s_col.find({'_id': {'$in': ids}}, ['_id'])
        insert_list = list()
        for doc in create_list:
            if doc['_id'] in exists_ids:
                continue
            insert_list.append(doc)
            if len(insert_list) >= self.batch_limit:
                self.db_module.p_col.insert_many(insert_list)
                insert_list = list()
        if insert_list:
            self.db_module.p_col.insert_many(insert_list)

    def run(self):
        logger.info('start process %s - %s' % (self.increment_type, self.oss_path))
        try:
            self.download()
            create_list, update_list = self.check_file_duplicate()
            self.update_mongo_docs(deepcopy(update_list))
            self.insert_mongo_docs(deepcopy(create_list))
            if hasattr(self.db_module, 'es_connector'):
                self.sync2es(create_list, update_list)
            del create_list, update_list
        except Exception:
            import traceback
            logger.info(traceback.format_exc())
        finally:
            # 强制释放内存
            collect()
            self.delete_file()
            logger.info('finish process %s - %s' % (self.increment_type, self.oss_path))
