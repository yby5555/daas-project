# -*- coding: utf-8 -*-
"""
    data_importer.py
    ~~~~~~~

    # 执行命令
    python -m scripts.data_processor.agricultural.data_importer

    :author: YBY
    :copyright: (c) 2025, Tungee
    :date created: 2025-11-27
    :python version: 3.8
"""
from datetime import date,timedelta

from pymongo import UpdateOne
from tqdm import tqdm

from apps.model.agricultural.agricultural_production import (
    AgriculturalIndex,
    AgriculturalProduct,
    AgriculturalStatistics,
    AgriculturalProductQuotation,
    AgriculturalAnalysisReport,
    AgriculturalMarket
)
from apps.model.agricultural.agricultural_spider import (
    SpiderAgriculturalIndex,
    SpiderAgriculturalProduct,
    SpiderAgriculturalStatistics,
    SpiderAgriculturalProductQuotation,
    SpiderAgriculturalAnalysisReport,
    SpiderAgriculturalMarket
)
from scripts.data_processor.agricultural.until.price_utils import _fill_missing_prices, _to_float_or_none

BATCH_SIZE = 100


def process_doc(doc,spider_col):
    """处理文档
    增加排序字段，补充额外字段

    Args:
        doc:

    Returns:

    """
    doc.pop('rawData', None)
    doc.pop('update_time', None)
    return doc


def import_mongo(docs, production_col):
    ops = list()
    for doc in docs:

        ops.append(UpdateOne(
            {"_id": doc.get("_id")},
            {"$set": doc,"$unset":{"doD":""}},
            upsert=True
        ))
    production_col.p_col.bulk_write(ops)
    return


def importer_main():
    col_dict = {
        SpiderAgriculturalStatistics: AgriculturalStatistics
    }
    for spider_col, production_col in col_dict.items():
        # 全量导入类型
        query = {}

        with tqdm(
                production_col.s_col.find(query),
                total=production_col.s_col.count_documents(query),
                ncols=4000
        ) as cursor:
            docs = list()
            for doc in cursor:
                if doc.get('doDSort') and doc.get('doDSort') != -2:
                    continue
                docs.append(
                    process_doc(doc,spider_col)
                )

                if len(docs) >= BATCH_SIZE:
                    import_mongo(docs, production_col)
                    docs = list()
            if docs:
                import_mongo(docs, production_col)


if __name__ == '__main__':
    importer_main()
