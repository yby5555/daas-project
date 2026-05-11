#!/usr/bin/env python
# -*- coding:utf-8 -*-
"""
    dele_data.py
    ~~~~~~~~~~~~~~~~~~~~~~~
    删除指定条件的新闻数据


    :author: yatming
    :copyright: (c) 2025, Tungee
    :date created: 2025/10/13
    :python version: 3.6

"""
import os
import sys

from tqdm import tqdm

sys.path.insert(0, os.getcwd())

from apps.model.news.news import News

BATCH_SIZE = 100


def delete_es_by_ids(ids):
    """
    根据给定的ID列表，从Elasticsearch中删除对应的数据
    """
    if not ids:
        return
    query = {
        "query": {
            "terms": {
                "_id": ids
            }
        }
    }
    News.es_connector.delete(query)


def run():
    query = {
        "$or": [
            {"informationSource": {"$in": ["iDaily每日环球视野", "联合早报", "南方周末"]}},
            {"$expr": {"$lt": [{"$strLenCP": {"$ifNull": ["$informationText", ""]}}, 30]}}
        ]
    }

    # 1. 查找目标数据（从News.p_col中获取_id用于删除ES数据）
    print("Finding documents in News.p_col to delete from ES...")
    total = News.p_col.count_documents(query)
    print(f"Found {total} documents to delete in News.p_col and ES")

    if total > 0:
        cursor = News.p_col.find(query, {"_id": 1})
        ids_batch = []
        
        # 分批从ES中删除
        with tqdm(total=total, desc="Deleting from ES") as pbar:
            for doc in cursor:
                ids_batch.append(doc["_id"])
                if len(ids_batch) >= BATCH_SIZE:
                    delete_es_by_ids(ids_batch)
                    pbar.update(len(ids_batch))
                    ids_batch = []
            if ids_batch:
                delete_es_by_ids(ids_batch)
                pbar.update(len(ids_batch))

        # 从目标集合（News.p_col）中删除
        print("Deleting from News.p_col...")
        news_res = News.p_col.delete_many(query)
        print(f"Deleted {news_res.deleted_count} documents from News.p_col")
    
    print("Data deletion completed.")


if __name__ == '__main__':
    run()