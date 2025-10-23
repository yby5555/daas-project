#!/usr/bin/env python
# -*- coding:utf-8 -*-
"""
    run.py
    ~~~~~~~~~~~~~~~~~~~~~~~
    Description of this file
    
    :author: yatming
    :copyright: (c) 2025, Tungee
    :date created: 2025/10/13
    :python version: 3.6

"""
import os
import sys
from copy import deepcopy

from tqdm import tqdm

sys.path.insert(0, os.getcwd())

from pymongo import UpdateOne

from apps.model.news.news import News, InnerNews
from scripts.data_processor.news.utils.docs_process import filter_news, mongo_cut_fields, pre_process_doc

BATCH_SIZE = 200


def import_mongo(docs):
    ops = list()
    for doc in docs:
        d = deepcopy(doc)
        ops.append(UpdateOne(
            {"_id": d.pop("_id")},
            {"$set": d},
            upsert=True
        ))
    News.p_col.bulk_write(ops)
    return


def sync2es(docs):
    News.es_connector.upsert(docs)
    return


def run():
    # query = {News.Field.informationHotTitle: {"$exists": True}}
    query = {}
    total = InnerNews.s_col.count_documents(query)
    processed = 0
    with tqdm(total=total) as pbar:
        cursor = InnerNews.s_col.find(query)
        docs = list()
        for doc in cursor:
            if filter_news(doc):
                docs.append(
                    mongo_cut_fields(
                        pre_process_doc(doc)
                    )
                )
                if len(docs) >= BATCH_SIZE:
                    import_mongo(docs)
                    sync2es(docs)
                    pbar.update(BATCH_SIZE)
                    docs = list()
        if docs:
            import_mongo(docs)
            sync2es(docs)
            pbar.update(len(docs))


if __name__ == '__main__':
    run()
