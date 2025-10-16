#!/usr/bin/env python
# -*- coding:utf-8 -*-
"""
    cron_sync_news.py
    ~~~~~~~~~~~~~~~~~~~~~~~
    Description of this file
    
    :author: yatming
    :copyright: (c) 2025, Tungee
    :date created: 2025/10/16
    :python version: 3.6

"""
import os
import sys
from copy import deepcopy
from datetime import datetime

from tqdm import tqdm

sys.path.insert(0, os.getcwd())

from pymongo import UpdateOne

from apps.model.news.news import News, InnerNews, NewsIncrementSyncTime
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
    now = datetime.utcnow()
    if not NewsIncrementSyncTime.increment_is_runnable():
        print('increment is running: %s' % str(now))
        return

    NewsIncrementSyncTime.update_document(NewsIncrementSyncTime.StatusField.running)

    sync_time = NewsIncrementSyncTime.get_sync_time()
    # 兼容首次运行
    if not sync_time:
        latest_news_cursor = News.s_col.find({}).sort([(News.Field.update_time, -1)]).limit(1)
        latest_news = {}
        for latest_news in latest_news_cursor:
            break
        if not latest_news:
            print('collection inner news is empty')
            return
        sync_time = latest_news[News.Field.update_time]

    query = {InnerNews.Field.update_time: {"$gt": sync_time}}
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
    NewsIncrementSyncTime.update_document(NewsIncrementSyncTime.StatusField.finished, now)


if __name__ == '__main__':
    run()
