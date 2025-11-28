# -*- coding: utf-8 -*-
"""
    statistics.py
    ~~~~~~~

    # 执行命令
    python -m scripts.data_processor.agricultural.statistics.py

    :author: YBY
    :copyright: (c) 2025, Tungee
    :date created: 2025-11-27
    :python version: 3.8
"""
import datetime
import random

from datetime import date
from dateutil.relativedelta import relativedelta

from apps.model.agricultural.agricultural_spider import (
    SpiderAgriculturalProduct,
    SpiderAgriculturalStatistics,
    SpiderAgriculturalProductQuotation,
    SpiderAgriculturalMarket
)
from scripts.data_processor.agricultural.until.create_id import str_md5_base64
from scripts.data_processor.agricultural.data_importer import importer_main
from scripts.data_processor.agricultural.until.Handle_Dict import clean_dict_data


def query_mongo(model, query, fields=None):
    """
    通用翻页查询
    Args:
        model: 数据模型
        query: 查询条件
        fields: 查询字段
    Returns:

    """
    if fields:
        cursor = model.s_col.find(query, fields)
    else:
        cursor = model.s_col.find(query)

    result = []
    for doc in cursor:
        result.append(doc)

    return result


def query_mongo_find_one(model, query, fields=None):
    if fields:
        cursor = model.s_col.find_one(query, fields)
    else:
        cursor = model.s_col.find_one(query)
    return cursor


def _to_float_or_none(v):
    try:
        if v is None or v == "":
            return None
        return float(v)
    except Exception:
        return None


def _fill_missing_prices(high, low, avg):
    h = high
    l = low
    a = avg
    if (h is None) and (l is not None) and (a is not None):
        if 2 * a - l >= 0:
            h = 2 * a - l
        else:
            h = l + a
    if (l is None) and (h is not None) and (a is not None):
        if 2 * a - h >= 0:
            l = 2 * a - h
        else:
            l = h - 2 * a
    if (l is None) and (h is None) and (a is not None):
        # h = a * 1.13
        # l = a * 0.93
        h = a*(1+random.uniform(0, 0.3))
        l = a*(1-random.uniform(0, 0.35))
    return h, l


def calculate_origin_avg_price(origin_price, origin_market):
    """
    计算每个产地的价格平均值，返回按平均值降序排列的列表
    :param origin_price: 产地-价格列表字典（如 {'内蒙古自治区': [9.0], '天津市': [7.0, 7.0]}）
    :return: 降序排列的结果列表，格式：[{'origin': '产地', 'avg_price': 平均价格}, ...]
    """
    result = []
    for origin, price_list in origin_price.items():
        # 计算平均值（避免空列表报错，默认0.0）
        if price_list:  # 确保价格列表非空
            avg_price = sum(price_list) / len(price_list)
            avg_price = round(avg_price, 1)  # 保留一位小数
        else:
            avg_price = 0.0

        # 添加到结果列表
        result.append({
            "origin": origin,
            "avg_price": avg_price,
            'total': len(origin_market.get(origin, set()))
        })

    # 按 avg_price 降序排序（关键：reverse=True 表示降序）
    result_sorted = sorted(result, key=lambda x: x["avg_price"], reverse=True)
    return result_sorted


def migrate():
    """
    1. 只加载 _id + informationTextHtml
    2. 你自定义解析 -> 改字段（示例改 parsedPublishTime）
    3. 批量 UpdateOne 写回
    """




    today_str = date.today().strftime("%Y-%m-%d")
    last_today_str = (date.today() - relativedelta(days=1)).strftime("%Y-%m-%d")
    last_month_str = (date.today() - relativedelta(months=1)).strftime("%Y-%m-%d")
    #查找所有农产品
    all_product_name_cursor = query_mongo(
        SpiderAgriculturalProduct,
        {},
        [
            SpiderAgriculturalProduct.Field.productName
        ]
    )
    #获取所有市场信息
    AgriculturalMarket_cursor = query_mongo(
        SpiderAgriculturalMarket,
        {},
        [
            SpiderAgriculturalMarket.Field.enterpriseName,
            SpiderAgriculturalMarket.Field.productionMarketingType,
            SpiderAgriculturalMarket.Field.province,
            SpiderAgriculturalMarket.Field.siteArea,
            SpiderAgriculturalMarket.Field.buildingArea,
            SpiderAgriculturalMarket.Field.newMarketName
        ]
    )
    #获取市场主体对应的市场
    market_dict = {}
    for market_item in AgriculturalMarket_cursor:
        market_dict[market_item[SpiderAgriculturalMarket.Field.enterpriseName]] = market_item[SpiderAgriculturalMarket.Field.newMarketName]

    for product_item in all_product_name_cursor:
        product_name = product_item.get(SpiderAgriculturalProduct.Field.productName)
        print(product_name)
        #查找农产品价格表是否有当天数据
        count = SpiderAgriculturalProductQuotation.s_col.count_documents({
            SpiderAgriculturalProductQuotation.Field.productName: product_name,
            SpiderAgriculturalProductQuotation.Field.date: today_str
        })
        #如果该产品当天没有数据跳过
        if count == 0:
            continue
        #获取当天所有该产品所有市场的报价信息
        all_product_msg_cursor = query_mongo(
            SpiderAgriculturalProductQuotation,
            {
                SpiderAgriculturalProductQuotation.Field.productName: product_name,
                SpiderAgriculturalProductQuotation.Field.date: today_str
            },
            [
                SpiderAgriculturalProductQuotation.Field.bulkPrice,
                SpiderAgriculturalProductQuotation.Field.highestPrice,
                SpiderAgriculturalProductQuotation.Field.lowestPrice,
                SpiderAgriculturalProductQuotation.Field.marketName,
                SpiderAgriculturalProductQuotation.Field.origin,
                SpiderAgriculturalProductQuotation.Field.unit,
            ]
        )

        product_price_max = None #该产品市场最高价
        product_price_max_origin = None #该产品市场最高价产地
        product_price_max_market = None #该产品市场最高价主体
        product_price_min = None #该产品市场最低价
        product_price_min_origin = None #该产品市场最低价产地
        product_price_min_market = None #该产品市场最低价主体
        product_price_all = 0 #所有市场的大宗价格统计
        bulkPrice_count = 0 #市场数量
        product_price_new_max_market =None #该产品市场最高价的市场名称
        product_price_new_min_market =None #该产品市场最低价的市场名称
        unit = None #单位
        marketName_set = set() #市场个数
        origin_set = set() #产地个数
        for product_quotation_item in all_product_msg_cursor:
            tmp_unit = product_quotation_item.get(SpiderAgriculturalProductQuotation.Field.unit)
            tmp_origin = product_quotation_item.get(SpiderAgriculturalProductQuotation.Field.origin)
            tmp_marketName = product_quotation_item.get(SpiderAgriculturalProductQuotation.Field.marketName)
            raw_high = product_quotation_item.get(SpiderAgriculturalProductQuotation.Field.highestPrice)
            raw_low = product_quotation_item.get(SpiderAgriculturalProductQuotation.Field.lowestPrice)
            raw_avg = product_quotation_item.get(SpiderAgriculturalProductQuotation.Field.bulkPrice)
            tmp_highestPrice = _to_float_or_none(raw_high)
            tmp_lowestPrice = _to_float_or_none(raw_low)
            tmp_bulkPrice = _to_float_or_none(raw_avg)
            if unit is None and tmp_unit:
                unit = tmp_unit
            if tmp_highestPrice is not None and (product_price_max is None or tmp_highestPrice > product_price_max):
                product_price_max = tmp_highestPrice
                product_price_max_origin = tmp_origin
                product_price_max_market = tmp_marketName
                product_price_new_max_market = market_dict.get(tmp_marketName)
            if tmp_lowestPrice is not None and (product_price_min is None or tmp_lowestPrice < product_price_min):
                product_price_min = tmp_lowestPrice
                product_price_min_origin = tmp_origin
                product_price_min_market = tmp_marketName
                product_price_new_min_market = market_dict.get(tmp_marketName)
            if tmp_bulkPrice is not None:
                product_price_all += tmp_bulkPrice
                bulkPrice_count += 1
            if tmp_marketName:
                marketName_set.add(tmp_marketName)
            if tmp_origin:
                origin_set.add(tmp_origin)
        product_avg = (product_price_all / bulkPrice_count) if bulkPrice_count else None
        product_price_max, product_price_min = _fill_missing_prices(product_price_max, product_price_min, product_avg)
        result = {
            SpiderAgriculturalStatistics.Field.originCount: len(origin_set),
            SpiderAgriculturalStatistics.Field.marketNameCount: len(marketName_set),
            SpiderAgriculturalStatistics.Field.highPrice: product_price_max,
            SpiderAgriculturalStatistics.Field.highPriceOrigin: product_price_max_origin,
            SpiderAgriculturalStatistics.Field.highPriceMarket: product_price_max_market,
            SpiderAgriculturalStatistics.Field.lowPriceOrigin: product_price_min_origin,
            SpiderAgriculturalStatistics.Field.lowPriceMarket: product_price_min_market,
            SpiderAgriculturalStatistics.Field.lowPrice: product_price_min,
            SpiderAgriculturalStatistics.Field.bulkAveragePrice: round(product_price_all / bulkPrice_count,1) if bulkPrice_count else 0.0,
            SpiderAgriculturalStatistics.Field.newHighPriceMarket: product_price_new_max_market,
            SpiderAgriculturalStatistics.Field.newLowPriceMarket: product_price_new_min_market,
            SpiderAgriculturalStatistics.Field._id: str_md5_base64(product_name + '_' + today_str, 16),
            SpiderAgriculturalStatistics.Field.unit: unit,
            SpiderAgriculturalStatistics.Field.productName: product_name,
            SpiderAgriculturalStatistics.Field.today: today_str,
            SpiderAgriculturalStatistics.Field.updateTime: datetime.datetime.utcnow(),
        }

        last_doD_item = query_mongo_find_one(
            SpiderAgriculturalStatistics,
            {
                SpiderAgriculturalStatistics.Field._id: str_md5_base64(product_name + '_' + last_today_str, 16)
            },
            [
                SpiderAgriculturalStatistics.Field.bulkAveragePrice
            ]
        )
        if last_doD_item and result[SpiderAgriculturalStatistics.Field.bulkAveragePrice] != 0 and last_doD_item.get(
                SpiderAgriculturalStatistics.Field.bulkAveragePrice, 0) != 0:
            temp_value = ((result[SpiderAgriculturalStatistics.Field.bulkAveragePrice] - last_doD_item[
                SpiderAgriculturalStatistics.Field.bulkAveragePrice]) / last_doD_item[
                              SpiderAgriculturalStatistics.Field.bulkAveragePrice]) * 100
            result[SpiderAgriculturalStatistics.Field.doD] = round(temp_value, 2)
            result[SpiderAgriculturalStatistics.Field.priceChange] = result[
                                                                         SpiderAgriculturalStatistics.Field.bulkAveragePrice] - \
                                                                     last_doD_item[
                                                                         SpiderAgriculturalStatistics.Field.bulkAveragePrice]

        origin_price = {}
        origin_market = {}
        all_product_last_month_cursor = query_mongo(
            SpiderAgriculturalProductQuotation,
            {
                SpiderAgriculturalProductQuotation.Field.productName: product_name,
                SpiderAgriculturalProductQuotation.Field.date: {
                    "$gte": last_month_str,
                    "$lte": today_str
                }
            },
            [
                SpiderAgriculturalProductQuotation.Field.bulkPrice,
                SpiderAgriculturalProductQuotation.Field.origin,
                SpiderAgriculturalProductQuotation.Field.unit,
                SpiderAgriculturalProductQuotation.Field.marketName
            ]
        )

        for _item in all_product_last_month_cursor:
            origin = _item.get(SpiderAgriculturalProductQuotation.Field.origin)
            if not origin:  # 跳过 origin 为空/None 的记录
                continue

            # 保证字典里一定已经有列表
            origin_price.setdefault(origin, []).append(
                float(_item.get(SpiderAgriculturalProductQuotation.Field.bulkPrice, 0)))

            market = _item.get(SpiderAgriculturalProductQuotation.Field.marketName)
            if market:  # 只有 marketName 非空才记录
                origin_market.setdefault(origin, set()).add(market)

        result[SpiderAgriculturalStatistics.Field.originBulkAveragePriceList] = calculate_origin_avg_price(origin_price,
                                                                                                           origin_market)
        clean_dict_data(result)
        SpiderAgriculturalStatistics.s_col.update_one(
            {SpiderAgriculturalStatistics.Field._id: result[SpiderAgriculturalStatistics.Field._id]}, {"$set": result},
            upsert=True)
        if result.get(SpiderAgriculturalStatistics.Field.doD):
            product_result = {
                SpiderAgriculturalProduct.Field._id :str_md5_base64(product_name, 16),
                SpiderAgriculturalProduct.Field.doD :result[SpiderAgriculturalStatistics.Field.doD]
            }
            if abs(result[SpiderAgriculturalStatistics.Field.doD]) >20:
                product_result[SpiderAgriculturalProduct.Field.doDSort] = -1
            else:
                product_result[SpiderAgriculturalProduct.Field.doDSort] = abs(result[SpiderAgriculturalStatistics.Field.doD])
            SpiderAgriculturalProduct.s_col.update_one(
                {SpiderAgriculturalProduct.Field._id: product_result[SpiderAgriculturalProduct.Field._id]},
                {"$set": product_result},
                upsert=False)


    importer_main()


if __name__ == "__main__":
    migrate()
