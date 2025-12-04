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
from datetime import date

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
    if spider_col == SpiderAgriculturalProductQuotation and (not doc.get('highestPrice') or not doc.get('lowestPrice')):
        h  = _to_float_or_none(doc.get('highestPrice'))
        l = _to_float_or_none(doc.get('lowestPrice'))
        b = _to_float_or_none(doc.get('bulkPrice'))
        daily_max, daily_min = _fill_missing_prices(
            h,
            l,
            b
        )
        doc['highestPrice'] = daily_max
        doc['lowestPrice'] = daily_min

    return doc


def import_mongo(docs, production_col):
    ops = list()
    for doc in docs:
        ops.append(UpdateOne(
            {"_id": doc.get("_id")},
            {"$set": doc},
            upsert=True
        ))
    production_col.p_col.bulk_write(ops)
    return


def importer_main():
    col_dict = {
        SpiderAgriculturalIndex: AgriculturalIndex,
        SpiderAgriculturalStatistics: AgriculturalStatistics,
        SpiderAgriculturalProductQuotation: AgriculturalProductQuotation,
        SpiderAgriculturalAnalysisReport: AgriculturalAnalysisReport,
        SpiderAgriculturalProduct: AgriculturalProduct,
        SpiderAgriculturalMarket:AgriculturalMarket



    }
    for spider_col, production_col in col_dict.items():
        # 全量导入类型
        query = {}
        if spider_col == SpiderAgriculturalIndex:
            # query = {
            #     SpiderAgriculturalIndex.Field.publishTime: date.today().strftime("%Y-%m-%d")
            # }

            query = {
                SpiderAgriculturalIndex.Field.publishTime:{
                "$gte": '2025-12-03',
                "$lte": '2025-12-04'
            }
            }
        elif spider_col == SpiderAgriculturalStatistics:
            # query = {
            #     SpiderAgriculturalStatistics.Field.today: date.today().strftime("%Y-%m-%d")
            # }
            query = {
                SpiderAgriculturalStatistics.Field.today:{
                "$gte": '2025-12-03',
                "$lte": '2025-12-04'
            }
            }
        elif spider_col == SpiderAgriculturalProductQuotation:
            # query = {
            #     SpiderAgriculturalProductQuotation.Field.date: date.today().strftime("%Y-%m-%d")
            # }
            query = {
                SpiderAgriculturalProductQuotation.Field.date:{
                "$gte": '2025-12-03',
                "$lte": '2025-12-04'
            }
            }
        elif spider_col == SpiderAgriculturalAnalysisReport:
            query = {}
        with tqdm(
                spider_col.s_col.find(query),
                total=spider_col.s_col.count_documents(query),
                ncols=2000
        ) as cursor:
            docs = list()
            for doc in cursor:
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
