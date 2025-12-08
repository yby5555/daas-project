# -*- coding: utf-8 -*-
"""
    agricultural_statistics.py
    ~~~~~~~



    :author: YBY
    :copyright: (c) 2025, Tungee
    :date created: 2025-11-24
    :python version: 3.8
"""
from datetime import datetime, timedelta, date
from dateutil.relativedelta import relativedelta

from apps.api_internal import Error
from apps.utils.common import query_mongo_paginate
from apps.utils.id_helper import name_id_to_la_id, la_id_to_name_id

from apps.model.agricultural.agricultural_production import (
    AgriculturalIndex,
    AgriculturalAnalysisReport,
    AgriculturalProduct,
    AgriculturalProductQuotation,
    AgriculturalStatistics,
    AgriculturalMarket
)


def query_mongo(model, query, fields=None, sort=None, page=1, size=None, is_count=True):
    """
    通用翻页查询
    Args:
        model: 数据模型
        query: 查询条件
        fields: 查询字段
        sort: 排序条件
        page: 页码
        size: 页数
        is_count: 是否统计
    Returns:

    """
    if fields:
        cursor = model.s_col.find(query, fields)
    else:
        cursor = model.s_col.find(query)
    # 排序
    if sort:
        cursor = cursor.sort(sort)
    if size:
        offset = (page - 1) * size
        cursor = cursor.skip(offset).limit(size)

    result = []
    for doc in cursor:
        result.append(doc)
    if is_count:
        total = model.s_col.count_documents(query)
        return result, total
    return result


def query_mongo_find_one(model, query, fields=None):
    if fields:
        cursor = model.s_col.find_one(query, fields)
    else:
        cursor = model.s_col.find_one(query)
    return cursor


def agricultural_index_mongo_search(model, fields, publish_time):
    """
    农业指数查询
    Args:
        model: 数据模型
        fields: 查询字段
        publish_time: 发布时间
    Returns:

    """
    result = []
    total = 0
    publish_date_time = datetime.strptime(publish_time, "%Y-%m-%d")
    for _day in range(0, 15):
        search_time = (publish_date_time - timedelta(days=_day)).strftime('%Y-%m-%d')
        query = {
            AgriculturalIndex.Field.publishTime: search_time,
        }
        cursor = model.s_col.find(query, fields)
        total = model.s_col.count_documents(query)
        for doc in cursor:
            result.append(doc)
        if total:
            break

    return total, result


def logic_agricultural_index_search(publish_time):
    """
    农业大数据-农业指数查询


    Args:
        publish_time: 发布日期

    Returns:

    """
    try:
        assert publish_time
    except AssertionError:
        return 0, Error.PARAMS_ERROR, None

    # 返回字段
    fields = [
        AgriculturalIndex.Field.publishTime,
        AgriculturalIndex.Field.currentIndexValue,
        AgriculturalIndex.Field.previousIndexValue,
        AgriculturalIndex.Field.indexName,
        AgriculturalIndex.Field.indexType,
        AgriculturalIndex.Field.chainRatio,
    ]

    total, agricultural_index_list = agricultural_index_mongo_search(
        AgriculturalIndex, fields, publish_time
    )

    # 如果没有环比则当前减去前一天
    for index_item in agricultural_index_list:
        if AgriculturalIndex.Field.chainRatio not in index_item:
            index_item[AgriculturalIndex.Field.chainRatio] = index_item[AgriculturalIndex.Field.currentIndexValue] - \
                                                             index_item[AgriculturalIndex.Field.previousIndexValue]

    if agricultural_index_list:
        result = {
            'dataList': agricultural_index_list,
            'dataCount': len(agricultural_index_list),
        }
        return 1, {}, result

    return 0, Error.GET_DATA_FAIL, None


def logic_agricultural_report_index(report_type, size):
    """
    农业大数据-农业报告查询

    Args:
        report_type: 报告类型
        size: 获取数据长度 (1-10)
    Returns:

    """
    if not report_type or report_type not in ["week", "month", "day"]:
        return 0, Error.PARAMS_ERROR, None

    if not (0 < size < 10):
        return 0, Error.PARAMS_ERROR, None

    # 构造查询条件
    query = {}
    # 报告类型
    if report_type:
        query.update({
            AgriculturalAnalysisReport.Field.reportType: report_type
        })

    # 返回字段
    fields = [
        AgriculturalAnalysisReport.Field.publishTime,
        AgriculturalAnalysisReport.Field.reportTitle,
        AgriculturalAnalysisReport.Field.reportContent,
        AgriculturalAnalysisReport.Field.reportType,
        AgriculturalAnalysisReport.Field.reportSource,
        AgriculturalAnalysisReport.Field._id
    ]

    sort = [
        (AgriculturalAnalysisReport.Field.publishTime, -1)
    ]

    agricultural_analysis_report_list, total = query_mongo(
        AgriculturalAnalysisReport, query, fields, sort=sort, size=size
    )
    if agricultural_analysis_report_list:
        for item in agricultural_analysis_report_list:
            item[AgriculturalAnalysisReport.Field._id] = name_id_to_la_id(item[AgriculturalAnalysisReport.Field._id])
        result = {
            'dataList': agricultural_analysis_report_list,
            'dataCount': len(agricultural_analysis_report_list),
            'report_type': report_type,
            'dataTotal': total
        }
        return 1, {}, result

    return 0, Error.GET_DATA_FAIL, None


def logic_agricultural_product_search(page_index, page_size, product_name):
    """
    农业大数据-农业产品查询

    Args:
        page_index: 页码
        page_size: 页数
        product_name: 产品名称

    Returns:

    """

    try:
        assert (product_name or page_index or page_size)
    except AssertionError:
        return 0, Error.PARAMS_ERROR, None

    # 构造查询条件
    query = {
        AgriculturalProduct.Field.marketStatisticsList: {"$exists": True, "$ne": []}
    }
    # 返回字段
    fields = [
        AgriculturalProduct.Field.Classification,
        AgriculturalProduct.Field.productName,
        AgriculturalProduct.Field.productImage,
        AgriculturalProduct.Field.date,
    ]
    sort = [
        (AgriculturalProduct.Field.date, -1),
        (AgriculturalProduct.Field.doDSort, -1),
        (AgriculturalProduct.Field._id, 1)
    ]
    # 产品名称
    if product_name:
        query.update({
            AgriculturalProduct.Field.productName: {
                "$regex": product_name
            }
        })
    agricultural_product_list, total = query_mongo_paginate(
        AgriculturalProduct, query, fields, sort=sort,
        page=page_index,
        size=page_size,
        pop_id=True
    )

    # 查询效率
    new_agricultural_product_list = []
    for _item in agricultural_product_list:
        _tmp = {}
        _item_search = query_mongo_find_one(
            AgriculturalStatistics,
            {
                AgriculturalStatistics.Field.productName: _item['productName'],
                AgriculturalStatistics.Field.today: _item[AgriculturalProduct.Field.date],
            },
            [
                AgriculturalStatistics.Field.doD,
                AgriculturalStatistics.Field.bulkAveragePrice,
                AgriculturalStatistics.Field.highPrice,
                AgriculturalStatistics.Field.lowPrice,
                AgriculturalStatistics.Field.marketNameCount,
                AgriculturalStatistics.Field.originCount,
                AgriculturalStatistics.Field.unit,
                AgriculturalStatistics.Field.originBulkAveragePriceList,
                AgriculturalStatistics.Field.highPriceMarket,
                AgriculturalStatistics.Field.highPriceOrigin,
                AgriculturalStatistics.Field.lowPriceMarket,
                AgriculturalStatistics.Field.lowPriceOrigin,
                AgriculturalStatistics.Field.priceChange,
                AgriculturalStatistics.Field.newHighPriceMarket,
                AgriculturalStatistics.Field.newLowPriceMarket

            ]
        )
        _tmp.update(_item)
        if _item_search:
            if AgriculturalStatistics.Field.doD in _item_search:
                _tmp[AgriculturalStatistics.Field.doD] = _item_search.get(AgriculturalStatistics.Field.doD, None)
            _tmp[AgriculturalStatistics.Field.bulkAveragePrice] = _item_search.get(
                AgriculturalStatistics.Field.bulkAveragePrice, None)
            _tmp[AgriculturalStatistics.Field.highPrice] = _item_search.get(AgriculturalStatistics.Field.highPrice,
                                                                            None)
            _tmp[AgriculturalStatistics.Field.lowPrice] = _item_search.get(AgriculturalStatistics.Field.lowPrice, None)
            _tmp[AgriculturalStatistics.Field.marketNameCount] = _item_search.get(
                AgriculturalStatistics.Field.marketNameCount, None)
            _tmp[AgriculturalStatistics.Field.originCount] = _item_search.get(AgriculturalStatistics.Field.originCount,
                                                                              None)
            _tmp[AgriculturalStatistics.Field.unit] = _item_search.get(AgriculturalStatistics.Field.unit, None)
            _tmp[AgriculturalStatistics.Field.originBulkAveragePriceList] = _item_search.get(
                AgriculturalStatistics.Field.originBulkAveragePriceList, [])
            _tmp[AgriculturalStatistics.Field.highPriceMarket] = _item_search.get(
                AgriculturalStatistics.Field.highPriceMarket, None)
            _tmp[AgriculturalStatistics.Field.highPriceOrigin] = _item_search.get(
                AgriculturalStatistics.Field.highPriceOrigin, None)
            _tmp[AgriculturalStatistics.Field.lowPriceMarket] = _item_search.get(
                AgriculturalStatistics.Field.lowPriceMarket, None)
            _tmp[AgriculturalStatistics.Field.lowPriceOrigin] = _item_search.get(
                AgriculturalStatistics.Field.lowPriceOrigin, None)
            _tmp[AgriculturalStatistics.Field.priceChange] = _item_search.get(AgriculturalStatistics.Field.priceChange,
                                                                              None)
            _tmp[AgriculturalStatistics.Field.newHighPriceMarket] = _item_search.get(
                AgriculturalStatistics.Field.newHighPriceMarket, None)
            _tmp[AgriculturalStatistics.Field.newLowPriceMarket] = _item_search.get(
                AgriculturalStatistics.Field.newLowPriceMarket, None)
            _tmp[AgriculturalStatistics.Field._id] = _item_search.get(AgriculturalStatistics.Field._id, None)

        new_agricultural_product_list.append(_tmp)

    if new_agricultural_product_list:
        for item in new_agricultural_product_list:
            item[AgriculturalStatistics.Field._id] = name_id_to_la_id(item[AgriculturalStatistics.Field._id])
        result = {
            'dataList': new_agricultural_product_list,
            'dataCount': len(new_agricultural_product_list),
            'dataPage': page_index,
            'dataTotal': total
        }
        if product_name:
            result['productName'] = product_name
        return 1, {}, result

    return 0, Error.GET_DATA_FAIL, None


def logic_agricultural_report_detail(report_id):
    """
    农业大数据-农业报告详情查询

    Args:
        report_id: 报告id

    Returns:

    """
    # 验证参数
    try:
        report_id = la_id_to_name_id(report_id)
    except AssertionError:
        return 0, Error.PARAMS_ERROR, None

    query = {}
    # 构造查询条件
    query.update({
        AgriculturalAnalysisReport.Field._id: report_id
    })
    # 返回字段
    fields = [
        AgriculturalAnalysisReport.Field.publishTime,
        AgriculturalAnalysisReport.Field.reportTitle,
        AgriculturalAnalysisReport.Field.reportContent,
        AgriculturalAnalysisReport.Field.reportType,
        AgriculturalAnalysisReport.Field.reportSource,
        AgriculturalAnalysisReport.Field.reportUrl,
        AgriculturalAnalysisReport.Field.animalConclusion,
        AgriculturalAnalysisReport.Field.aquaticConclusion,
        AgriculturalAnalysisReport.Field.fruitsConclusion,
        AgriculturalAnalysisReport.Field.vegetablesConclusion,
        AgriculturalAnalysisReport.Field.rangeOfElevation,
        AgriculturalAnalysisReport.Field.indexConclusion,
        AgriculturalAnalysisReport.Field.upVegetablesConclusion,
        AgriculturalAnalysisReport.Field.downVegetablesConclusion,
        AgriculturalAnalysisReport.Field.title,
        AgriculturalAnalysisReport.Field.conclusion,
        AgriculturalAnalysisReport.Field.reportHtml,
        AgriculturalAnalysisReport.Field.reportPdf,
    ]

    report_detail = query_mongo_find_one(
        AgriculturalAnalysisReport, query, fields
    )

    if report_detail:
        result = {
            'reportData': report_detail,
        }
        return 1, {}, result

    return 0, Error.GET_DATA_FAIL, None


def logic_agricultural_last_month_price(product_name, publish_time):
    """
    农业大数据-农业产品近一个月价格查询

    Args:
        product_name: 产品名称
        publish_time: 发布时间

    Returns:

    """
    # 验证参数
    try:
        assert (product_name or publish_time)
    except AssertionError:
        return 0, Error.PARAMS_ERROR, None

    last_month = date.fromisoformat(publish_time) - relativedelta(months=1)  # 2025-10-26
    # 构造查询条件
    query = {
        AgriculturalStatistics.Field.productName: product_name,
        AgriculturalStatistics.Field.today: {
            "$gte": last_month.isoformat(),
            "$lte": publish_time
        }
    }
    # 返回字段
    fields = [
        AgriculturalStatistics.Field.bulkAveragePrice,
        AgriculturalStatistics.Field.today,
    ]

    sort = [
        (AgriculturalStatistics.Field.today, -1)
    ]

    agricultural_statistics_list = query_mongo(
        AgriculturalStatistics, query, fields, sort=sort, is_count=False
    )

    if agricultural_statistics_list:
        for item in agricultural_statistics_list:
            item.pop("_id")
        result = {
            'dataList': agricultural_statistics_list,
            'dataCount': len(agricultural_statistics_list),
            'productName': product_name,
            'publishTime': publish_time,
        }
        return 1, {}, result

    return 0, Error.GET_DATA_FAIL, None


def logic_agricultural_detail_market_list(product_name, origin, start_date, end_date, page_index, page_size):
    """
    农业大数据-农业产品查询

    Args:
        product_name: 产品名称
        origin: 原产地
        start_date: 开始时间
        end_date: 结束时间
        page_index: 页码
        page_size: 页数

    Returns:

    """
    # 验证参数
    try:
        assert (product_name or page_index or page_size)
    except AssertionError:
        return 0, Error.PARAMS_ERROR, None
    if end_date and not start_date:
        return 0, Error.PARAMS_ERROR, None

    AgriculturalMarket_cursor = query_mongo(
        AgriculturalMarket,
        {},
        [
            AgriculturalMarket.Field.enterpriseName,
            AgriculturalMarket.Field.newMarketName
        ],
        is_count=False,
    )
    # 获取市场主体对应的市场
    market_dict = {}
    for market_item in AgriculturalMarket_cursor:
        market_dict[market_item.get(AgriculturalMarket.Field.enterpriseName)] = market_item.get(
            AgriculturalMarket.Field.newMarketName)

    # 构造查询条件
    query = {
        AgriculturalProductQuotation.Field.productName: product_name
    }
    if origin:
        query.update({
            AgriculturalProductQuotation.Field.origin: origin
        })
    if start_date:
        query.update({
            AgriculturalProductQuotation.Field.date: {
                "$gte": start_date,
            }
        })

    if start_date and end_date:
        query.update({
            AgriculturalProductQuotation.Field.date: {
                "$gte": start_date,
                "$lte": end_date
            }
        })
    # 返回字段
    fields = [
        AgriculturalProductQuotation.Field.highestPrice,
        AgriculturalProductQuotation.Field.lowestPrice,
        AgriculturalProductQuotation.Field.marketName,
        AgriculturalProductQuotation.Field.origin,
        AgriculturalProductQuotation.Field.unit,
        AgriculturalProductQuotation.Field.bulkPrice,
        AgriculturalProductQuotation.Field.date,

    ]

    sort = [
        (AgriculturalProductQuotation.Field.date, -1)
    ]

    agricultural_product_quotation_list, total = query_mongo(
        AgriculturalProductQuotation, query, fields, sort=sort,
        page=page_index, size=page_size, is_count=True
    )

    if agricultural_product_quotation_list:
        for new_item in agricultural_product_quotation_list:
            new_item[AgriculturalProductQuotation.Field.newMarketName] = market_dict.get(
                new_item[AgriculturalProductQuotation.Field.marketName])
            new_item[AgriculturalProductQuotation.Field._id] = name_id_to_la_id(
                new_item[AgriculturalProductQuotation.Field._id])
        result = {
            'dataList': agricultural_product_quotation_list,
            'dataCount': len(agricultural_product_quotation_list),
            'productName': product_name,
            'dataTotal': total
        }
        return 1, {}, result

    return 0, Error.GET_DATA_FAIL, None


def logic_agricultural_detail_market_history(product_name, page_index, page_size):
    """
    农业大数据-农业产品市场历史数据查询

    Args:
        product_name: 产品名称
        page_index: 页码
        page_size: 页数
    Returns:

    """

    try:
        assert (product_name or page_index or page_size)
    except AssertionError:
        return 0, Error.PARAMS_ERROR, None

    AgriculturalMarket_cursor = query_mongo(
        AgriculturalMarket,
        {},
        [
            AgriculturalMarket.Field.enterpriseName,
            AgriculturalMarket.Field.newMarketName
        ],
        is_count=False,

    )
    # 获取市场主体对应的市场
    market_dict = {}
    for market_item in AgriculturalMarket_cursor:
        market_dict[market_item.get(AgriculturalMarket.Field.enterpriseName)] = market_item.get(
            AgriculturalMarket.Field.newMarketName)

    query = {}
    query.update({
        AgriculturalProduct.Field.productName: product_name
    })
    # 返回字段
    fields = [
        AgriculturalProduct.Field.marketStatisticsList
    ]

    product_detail = query_mongo_find_one(
        AgriculturalProduct, query, fields
    )

    if product_detail:
        start = (page_index - 1) * page_size
        end = start + page_size
        total = len(product_detail.get(AgriculturalProduct.Field.marketStatisticsList))
        result_list = product_detail.get(AgriculturalProduct.Field.marketStatisticsList)[start:end]
        for item in result_list:
            item['newMarketName'] = market_dict.get(item['marketName'])

        result = {
            'dataList': result_list,
            'dataCount': len(result_list),
            'productName': product_name,
            'dataTotal': total
        }
        return 1, {}, result
    return 0, Error.GET_DATA_FAIL, None


def logic_agricultural_product_path(page_index, page_size):
    """
        #获取列表页数据
    """

    try:
        assert (page_index or page_size)
    except AssertionError:
        return 0, Error.PARAMS_ERROR, None

    result = []
    search_time = None
    total = 0
    publish_time = date.today().strftime("%Y-%m-%d")
    publish_date_time = datetime.strptime(publish_time, "%Y-%m-%d")
    for _day in range(0, 15):
        search_time = (publish_date_time - timedelta(days=_day)).strftime('%Y-%m-%d')
        query = {
            AgriculturalStatistics.Field.today: search_time,
        }
        total = AgriculturalStatistics.s_col.count_documents(query)
        if total < 150:
            continue
        fields = [
            AgriculturalStatistics.Field.doD,
            AgriculturalStatistics.Field.bulkAveragePrice,
            AgriculturalStatistics.Field.highPrice,
            AgriculturalStatistics.Field.lowPrice,
            AgriculturalStatistics.Field.marketNameCount,
            AgriculturalStatistics.Field.originCount,
            AgriculturalStatistics.Field.unit,
            AgriculturalStatistics.Field.originBulkAveragePriceList,
            AgriculturalStatistics.Field.highPriceMarket,
            AgriculturalStatistics.Field.highPriceOrigin,
            AgriculturalStatistics.Field.lowPriceMarket,
            AgriculturalStatistics.Field.lowPriceOrigin,
            AgriculturalStatistics.Field.priceChange,
            AgriculturalStatistics.Field.newHighPriceMarket,
            AgriculturalStatistics.Field.newLowPriceMarket,
            AgriculturalStatistics.Field.today,
            AgriculturalStatistics.Field.productName,
            AgriculturalStatistics.Field._id

        ]
        sort = [
            (AgriculturalStatistics.Field.doDSort, -1),
            (AgriculturalStatistics.Field._id, 1)
        ]
        cursor = query_mongo(
            AgriculturalStatistics,
            query,
            fields=fields,
            sort=sort,
            page=page_index,
            size=page_size,
            is_count=False
        )
        for doc in cursor:
            product_cur = query_mongo_find_one(
                AgriculturalProduct,
                {
                    AgriculturalProduct.Field.productName: doc[AgriculturalStatistics.Field.productName],
                },
                [
                    AgriculturalProduct.Field.Classification,
                    AgriculturalProduct.Field.productImage,
                    AgriculturalProduct.Field.productName
                ]
            )
            if product_cur:
                doc[AgriculturalProduct.Field.Classification] = product_cur[AgriculturalProduct.Field.Classification]
                doc[AgriculturalProduct.Field.productImage] = product_cur[AgriculturalProduct.Field.productImage]
                doc[AgriculturalProduct.Field.productName] = product_cur[AgriculturalProduct.Field.productName]
            doc.pop(AgriculturalStatistics.Field.productName)
            doc[AgriculturalStatistics.Field._id] = name_id_to_la_id(doc[AgriculturalStatistics.Field._id])
            result.append(doc)
        break

    if result:
        product_result = {
            'dataList': result,
            'dataCount': len(result),
            'dataPage': page_index,
            'dataTotal': total,
            'day': search_time
        }

        return 1, {}, product_result

    return 0, Error.GET_DATA_FAIL, None


def logic_agricultural_product_detail(product_id):
    """
    农业大数据-农业产品详情

    Args:
        product_id:  产品


    Returns:

    """

    try:
        product_id = la_id_to_name_id(product_id)
    except AssertionError:
        return 0, Error.PARAMS_ERROR, None

    _item_search = query_mongo_find_one(
        AgriculturalStatistics,
        {
            AgriculturalStatistics.Field._id: product_id
        },
        [
            AgriculturalStatistics.Field.doD,
            AgriculturalStatistics.Field.bulkAveragePrice,
            AgriculturalStatistics.Field.highPrice,
            AgriculturalStatistics.Field.lowPrice,
            AgriculturalStatistics.Field.marketNameCount,
            AgriculturalStatistics.Field.originCount,
            AgriculturalStatistics.Field.unit,
            AgriculturalStatistics.Field.originBulkAveragePriceList,
            AgriculturalStatistics.Field.highPriceMarket,
            AgriculturalStatistics.Field.highPriceOrigin,
            AgriculturalStatistics.Field.lowPriceMarket,
            AgriculturalStatistics.Field.lowPriceOrigin,
            AgriculturalStatistics.Field.priceChange,
            AgriculturalStatistics.Field.newHighPriceMarket,
            AgriculturalStatistics.Field.newLowPriceMarket,
            AgriculturalStatistics.Field.productName,

        ]
    )
    if _item_search:
        fields = [
            AgriculturalProduct.Field.Classification,
            AgriculturalProduct.Field.productImage,
        ]
        _product_search = query_mongo_find_one(
            AgriculturalProduct,
            {
                AgriculturalProduct.Field.productName: _item_search[AgriculturalStatistics.Field.productName],
            },
            fields
        )
        if _product_search:
            _item_search[AgriculturalProduct.Field.Classification] = _product_search[
                AgriculturalProduct.Field.Classification]
            _item_search[AgriculturalProduct.Field.productImage] = _product_search[
                AgriculturalProduct.Field.productImage]
            result = {
                'product_detail': _item_search,
            }
            return 1, {}, result
        else:
            return 0, Error.GET_DATA_FAIL, None
    else:
        return 0, Error.GET_DATA_FAIL, None





