#!/usr/bin/env python
# -*- coding:utf-8 -*-
"""
    es.py
    ~~~~~~~~~~~~~~~~~~~~~~~
    

    
    :author: MartinFang
    :copyright: (c) 2025, Tungee
    :date created: 2025-04-25, 11:32:32
    :python version: 3.7
"""

import traceback
from copy import deepcopy

from elasticsearch import Elasticsearch
from elasticsearch.exceptions import NotFoundError
from elasticsearch.helpers import bulk, scan

from apps.extensions import logger

from ..configs import cluster_configs


def get_es(hosts, ignore_init: bool = False):
    """
    获取es实例
    :param hosts:
    :param ignore_init
    :return es:
    """
    if ignore_init:
        return None
    connection = Elasticsearch(hosts, timeout=30, maxsize=4)

    return connection


class Connector(object):

    def __init__(self, es_client, index):
        """
        :param index:
        """
        self._index = index
        # self._index = '%s_%s' % (cluster_configs['es.index_prefix'], index)
        self._doc_type = '_doc'
        # self._doc_type = 'record' # dev3 es 5.3版本
        self._es = es_client

    def create(self, docs, refresh=False):
        """
        创建数据
        需要在外部过滤不需要更新的数据
        """
        docs = deepcopy(docs)
        actions = list()
        for doc in docs:
            _id = doc.pop('_id')
            actions.append({
                '_op_type': 'index',
                '_index': self._index,
                '_type': self._doc_type,
                '_id': _id,
                '_source': doc
            })

        rsp = bulk(self._es, actions, False, refresh=refresh)

        return True

    def update(self, docs, refresh=False):
        """
        更新数据
        """
        docs = deepcopy(docs)
        actions = list()
        for doc in docs:
            _id = doc.pop('_id')
            script = doc.pop('script') if 'script' in doc else {}
            action = {
                '_op_type': 'update',
                '_index': self._index,
                '_type': self._doc_type,
                '_id': _id,
            }
            if script:
                action.update({
                    'script': doc.pop('script')
                })
            else:
                action.update({
                    'doc': doc,
                })
            actions.append(action)
        try:
            rsp = bulk(self._es, actions, True, refresh=refresh)
        except:
            # 重试一次
            rsp = bulk(self._es, actions, True, refresh=refresh)

        return True

    def update_one(self, doc, refresh=False):
        """
        更新一条数据
        :param doc:
        :return:
        """
        _id = doc.pop('_id')
        rsp = self._es.update(
            index=self._index,
            doc_type=self._doc_type,
            body={'doc': doc},
            id=_id,
            retry_on_conflict=2,  # 防止出现version conflict报错
            refresh=refresh
        )
        return True

    def search(self, body, *args, **kwargs):
        """
        搜索
        """

        rsp = self._es.search(
            index=self._index, doc_type=self._doc_type,
            body=body, *args, **kwargs)

        logger.debug("es.search response:%s" % rsp)
        return rsp

    def count(self, body, *args, **kwargs):
        """
        获取数据大小
        :param body:
        :param args:
        :param kwargs:
        :return:
        """
        rsp = self._es.count(
            index=self._index, doc_type=self._doc_type,
            body=body, *args, **kwargs)
        return rsp

    def get(self, _id, includes=None):
        try:
            if includes is not None:
                rsp = self._es.get(
                    index=self._index, doc_type=self._doc_type, id=_id,
                    _source=includes
                )
            else:
                rsp = self._es.get(
                    index=self._index, doc_type=self._doc_type, id=_id
                )
            return rsp
        except NotFoundError:
            return None

    def create_index(self, mappings, version_name):
        """创建索引"""
        index_name = '%s_%s' % (self._index, version_name)
        body = {'mappings': mappings}
        rsp = self._es.indices.create(
            index=index_name, body=body, ignore=400)
        print('Create index: %s' % self._index)
        print(rsp)

    def update_index(self, mappings):
        rsp = self._es.indices.put_mapping(
            doc_type=self._doc_type, index=self._index,
            body={"properties": mappings},
            include_type_name=True
        )
        print('Update index: %s' % self._index)
        print(rsp)

    def scan(self, query=None, scroll='5m', raise_on_error=False):
        """
        扫描
        :return:
        """
        rsp = scan(
            client=self._es, query=query, scroll=scroll,
            raise_on_error=raise_on_error, index=self._index
        )
        return rsp

    def is_exists(self, _id):
        """判断文档是否存在"""
        result = False
        try:
            result = self._es.exists(
                index=self._index, doc_type=self._doc_type, id=_id
            )
        except:
            logger.error(
                {
                    'title': '请求es失败',
                    'exception': traceback.format_exc()
                }
            )

        return result

    def delete_one(self, _id, refresh=False):
        try:
            self._es.delete(
                index=self._index, doc_type=self._doc_type, id=_id,
                refresh=refresh
            )
        except NotFoundError:
            return False

        return True

    def mget(self, ids, get_source=True):
        body = {'ids': ids}
        rsp = self._es.mget(
            body=body, index=self._index, doc_type=self._doc_type,
            _source=get_source
        )
        return rsp

    def delete(self, body, *args, **kwargs):
        """
        删除
        """
        rsp = self._es.delete_by_query(
            index=self._index, body=body,
            doc_type=self._doc_type, refresh=True,
            conflicts='proceed', *args, **kwargs)
        return rsp

    def upsert(self, docs):
        """
        更新数据
        """
        docs = deepcopy(docs)
        actions = list()
        for doc in docs:
            _id = doc.pop('_id')
            actions.append({
                '_op_type': 'update',
                '_index': self._index,
                '_type': self._doc_type,
                '_id': _id,
                'doc': doc,
                'doc_as_upsert': True
            })
        rsp = bulk(self._es, actions, False, refresh=True)

        return True


es_client = get_es(cluster_configs['es.hosts'])
