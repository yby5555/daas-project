# -*- coding: utf-8 -*-
"""
    clear_doD.py
    ~~~~~~~

    # 执行命令
    python -m scripts.data_processor.agricultural.clear_doD

    :author: YBY
    :copyright: (c) 2025, Tungee
    :date created: 2025-11-27
    :python version: 3.8
"""

from pymongo import UpdateOne
from tqdm import tqdm

from apps.model.agricultural.agricultural_production import (
    AgriculturalStatistics,
)
from apps.model.agricultural.agricultural_spider import (
    SpiderAgriculturalStatistics,
)

BATCH_SIZE = 100


def process_doc(doc):
    """处理文档
    增加排序字段，补充额外字段

    Args:
        doc:

    Returns:

    """
    doc.pop('rawData', None)
    doc.pop('update_time', None)
    return doc


def spider_import_mongo(docs, production_col):
    ops = list()
    for doc in docs:
        ops.append(UpdateOne(
            {"_id": doc.get("_id")},
            {"$set": doc},
            upsert=True
        ))
    production_col.p_col.bulk_write(ops)
    return


def import_mongo(docs, production_col):
    ops = list()
    for doc in docs:

        ops.append(UpdateOne(
            {"_id": doc.get("_id")},
            {"$unset":{"doD":""}},
            upsert=True
        ))
    production_col.p_col.bulk_write(ops)
    return


def importer_main():
    col_dict = {
        SpiderAgriculturalStatistics: AgriculturalStatistics
    }
    for spider_col, production_col in col_dict.items():
        query = {}
        #先把全量爬虫库数据导入产品库
        spider_docs = list()
        for doc in spider_col.s_col.find(query):
            spider_docs.append(
                process_doc(doc)
            )
            if len(spider_docs) >= BATCH_SIZE:
                spider_import_mongo(spider_docs, production_col)
                spider_docs = list()
        if spider_docs:
            spider_import_mongo(spider_docs, production_col)

        #清洗产品端数据
        with tqdm(
                production_col.s_col.find(query),
                total=production_col.s_col.count_documents(query),
                ncols=4000
        ) as cursor:
            docs = list()
            for doc in cursor:
                if doc.get('doDSort') != -2:
                    continue
                docs.append(
                    process_doc(doc)
                )
                if len(docs) >= BATCH_SIZE:
                    import_mongo(docs, production_col)
                    docs = list()
            if docs:
                import_mongo(docs, production_col)


if __name__ == '__main__':
    importer_main()
