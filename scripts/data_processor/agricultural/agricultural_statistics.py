# -*- coding: utf-8 -*-
"""
    agricultural_statistics.py
    ~~~~~~~~~~~~~~~~~~~~~

    负责计算农产品每日统计数据（价格、产地、涨跌幅）以及市场历史统计聚合。

    # 执行命令
    python -m scripts.data_processor.agricultural.agricultural_statistics

    :author: YBY
    :copyright: (c) 2025, Tungee
    :date created: 2025-12-01
    :python version: 3.8
"""
import datetime
import random
import traceback
from datetime import date, timedelta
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
from scripts.data_processor.agricultural.until.price_utils import _fill_missing_prices, _to_float_or_none


def query_mongo(model, query, fields=None):
    """通用查询，返回列表"""
    if fields:
        cursor = model.s_col.find(query, fields)
    else:
        cursor = model.s_col.find(query)
    return list(cursor)


def query_mongo_find_one(model, query, fields=None):
    """通用单条查询"""
    if fields:
        return model.s_col.find_one(query, fields)
    return model.s_col.find_one(query)


def calculate_origin_avg_price(origin_price, origin_market):
    """
    计算每个产地的价格平均值，返回按平均值降序排列的列表
    """
    result = []
    for origin, price_list in origin_price.items():
        if price_list:
            avg_price = sum(price_list) / len(price_list)
            avg_price = round(avg_price, 2)
        else:
            avg_price = 0.0

        result.append({
            "origin": origin,
            "avg_price": avg_price,
            'total': len(origin_market.get(origin, set()))
        })

    # 按 avg_price 降序排序
    result_sorted = sorted(result, key=lambda x: x["avg_price"], reverse=True)
    return result_sorted


def get_market_dict():
    """获取并处理市场信息"""
    fields = [
        SpiderAgriculturalMarket.Field.enterpriseName,
        SpiderAgriculturalMarket.Field.productionMarketingType,
        SpiderAgriculturalMarket.Field.province,
        SpiderAgriculturalMarket.Field.siteArea,
        SpiderAgriculturalMarket.Field.buildingArea,
        SpiderAgriculturalMarket.Field.newMarketName
    ]
    cursor = query_mongo(SpiderAgriculturalMarket, {}, fields)

    market_dict = {}
    for market_item in cursor:
        enterprise_name = market_item.get(SpiderAgriculturalMarket.Field.enterpriseName)
        if not enterprise_name:
            continue

        market_dict[enterprise_name] = {
            'newMarketName': market_item.get(SpiderAgriculturalMarket.Field.newMarketName),
            'buildingArea': market_item.get(SpiderAgriculturalMarket.Field.buildingArea),
            'productionMarketingType': market_item.get(SpiderAgriculturalMarket.Field.productionMarketingType),
            'province': market_item.get(SpiderAgriculturalMarket.Field.province),
            'siteArea': market_item.get(SpiderAgriculturalMarket.Field.siteArea)
        }
    return market_dict


def process_daily_statistics(market_dict, today_str, last_today_str, last_month_str):
    """
    处理每日农产品统计
    """

    # 获取所有农产品名称
    all_product_cursor = query_mongo(
        SpiderAgriculturalProduct,
        {},
        [SpiderAgriculturalProduct.Field.productName]
    )

    for product_item in all_product_cursor:
        product_name = product_item.get(SpiderAgriculturalProduct.Field.productName)
        if not product_name:
            continue
        # 检查当天是否有报价数据
        count = SpiderAgriculturalProductQuotation.s_col.count_documents({
            SpiderAgriculturalProductQuotation.Field.productName: product_name,
            SpiderAgriculturalProductQuotation.Field.date: today_str
        })

        if count == 0:
            # 处理无数据情况
            # fail_result = {
            #     SpiderAgriculturalProduct.Field._id: str_md5_base64(product_name, 16),
            #     # SpiderAgriculturalProduct.Field.doD: -100,
            #     # SpiderAgriculturalProduct.Field.doDSort: 0
            # }
            # SpiderAgriculturalProduct.s_col.update_one(
            #     {SpiderAgriculturalProduct.Field._id: fail_result[SpiderAgriculturalProduct.Field._id]},
            #     {"$set": fail_result},
            #     upsert=False
            # )
            continue

        # 获取当天该产品所有报价
        quotations = query_mongo(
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

        stats = {
            'max_price': None, 'max_price_origin': None, 'max_price_market': None,
            'min_price': None, 'min_price_origin': None, 'min_price_market': None,
            'sum_price': 0, 'count': 0,
            'new_max_market': None, 'new_min_market': None,
            'unit': None,
            'market_set': set(),
            'origin_set': set()
        }

        for item in quotations:
            unit = item.get(SpiderAgriculturalProductQuotation.Field.unit)
            origin = item.get(SpiderAgriculturalProductQuotation.Field.origin)
            market_name = item.get(SpiderAgriculturalProductQuotation.Field.marketName)

            high = _to_float_or_none(item.get(SpiderAgriculturalProductQuotation.Field.highestPrice))
            low = _to_float_or_none(item.get(SpiderAgriculturalProductQuotation.Field.lowestPrice))
            bulk = _to_float_or_none(item.get(SpiderAgriculturalProductQuotation.Field.bulkPrice))

            if stats['unit'] is None and unit:
                stats['unit'] = unit

            market_info = market_dict.get(market_name, {})
            new_market_name = market_info.get('newMarketName')

            # 计算最高价
            if high is not None and (stats['max_price'] is None or high > stats['max_price']):
                stats['max_price'] = high
                stats['max_price_origin'] = origin
                stats['max_price_market'] = market_name
                stats['new_max_market'] = new_market_name

            if low is not None and (stats['min_price'] is None or low < stats['min_price']):
                stats['min_price'] = low
                stats['min_price_origin'] = origin
                stats['min_price_market'] = market_name
                stats['new_min_market'] = new_market_name

            if bulk is not None:
                stats['sum_price'] += bulk
                stats['count'] += 1

            if market_name:
                stats['market_set'].add(market_name)
            if origin:
                stats['origin_set'].add(origin)

        # 计算均价和填充
        avg_price = (stats['sum_price'] / stats['count']) if stats['count'] else None
        stats['max_price'], stats['min_price'] = _fill_missing_prices(
            stats['max_price'], stats['min_price'], avg_price
        )

        result = {
            SpiderAgriculturalStatistics.Field.originCount: len(stats['origin_set']),
            SpiderAgriculturalStatistics.Field.marketNameCount: len(stats['market_set']),
            SpiderAgriculturalStatistics.Field.highPrice: stats['max_price'],
            SpiderAgriculturalStatistics.Field.highPriceOrigin: stats['max_price_origin'],
            SpiderAgriculturalStatistics.Field.highPriceMarket: stats['max_price_market'],
            SpiderAgriculturalStatistics.Field.lowPriceOrigin: stats['min_price_origin'],
            SpiderAgriculturalStatistics.Field.lowPriceMarket: stats['min_price_market'],
            SpiderAgriculturalStatistics.Field.lowPrice: stats['min_price'],
            SpiderAgriculturalStatistics.Field.bulkAveragePrice: round(avg_price, 1) if avg_price else 0.0,
            SpiderAgriculturalStatistics.Field.newHighPriceMarket: stats['new_max_market'],
            SpiderAgriculturalStatistics.Field.newLowPriceMarket: stats['new_min_market'],
            SpiderAgriculturalStatistics.Field._id: str_md5_base64(product_name + '_' + today_str, 16),
            SpiderAgriculturalStatistics.Field.unit: stats['unit'],
            SpiderAgriculturalStatistics.Field.productName: product_name,
            SpiderAgriculturalStatistics.Field.today: today_str,
            SpiderAgriculturalStatistics.Field.updateTime: datetime.datetime.utcnow(),
        }

        # 计算日环比
        last_dod_item = query_mongo_find_one(
            SpiderAgriculturalStatistics,
            {SpiderAgriculturalStatistics.Field._id: str_md5_base64(product_name + '_' + last_today_str, 16)},
            [SpiderAgriculturalStatistics.Field.bulkAveragePrice]
        )

        current_price = result[SpiderAgriculturalStatistics.Field.bulkAveragePrice]
        last_price = last_dod_item.get(SpiderAgriculturalStatistics.Field.bulkAveragePrice, 0) if last_dod_item else 0

        if last_dod_item and current_price != 0 and last_price != 0:
            change_pct = ((current_price - last_price) / last_price) * 100
            result[SpiderAgriculturalStatistics.Field.doD] = round(change_pct, 2)
            result[SpiderAgriculturalStatistics.Field.priceChange] = current_price - last_price
            if abs(result[SpiderAgriculturalStatistics.Field.doD]) > 20:
                result[SpiderAgriculturalStatistics.Field.doDSort] = -1
            else:
                result[SpiderAgriculturalStatistics.Field.doDSort] = abs(result[SpiderAgriculturalStatistics.Field.doD])
        elif current_price == 0:
            result[SpiderAgriculturalStatistics.Field.doD] = 0
            result[SpiderAgriculturalStatistics.Field.priceChange] = 0
            result[SpiderAgriculturalStatistics.Field.doDSort] = 0
        elif last_price == 0:
            result[SpiderAgriculturalStatistics.Field.doDSort] = -2



        # 计算近一月产地均价
        origin_price = {}
        origin_market = {}
        month_quotations = query_mongo(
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
                SpiderAgriculturalProductQuotation.Field.marketName
            ]
        )

        for item in month_quotations:
            origin = item.get(SpiderAgriculturalProductQuotation.Field.origin)
            if not origin:
                continue
            bulk = _to_float_or_none(item.get(SpiderAgriculturalProductQuotation.Field.bulkPrice))
            if bulk is not None:
                origin_price.setdefault(origin, []).append(bulk)
            market = item.get(SpiderAgriculturalProductQuotation.Field.marketName)
            if market:
                origin_market.setdefault(origin, set()).add(market)

        result[SpiderAgriculturalStatistics.Field.originBulkAveragePriceList] = calculate_origin_avg_price(origin_price,origin_market)


        if result.get(SpiderAgriculturalStatistics.Field.doDSort) == -2:
        # 保存统计结果
            SpiderAgriculturalStatistics.s_col.update_one(
                {SpiderAgriculturalStatistics.Field._id: result[SpiderAgriculturalStatistics.Field._id]},
                {"$set": result,"$unset":{"doD":""}},
                upsert=True
            )

        else:
            SpiderAgriculturalStatistics.s_col.update_one(
                {SpiderAgriculturalStatistics.Field._id: result[SpiderAgriculturalStatistics.Field._id]},
                {"$set": result},
                upsert=True
            )


        # 更新产品主表
        product_result = {
            SpiderAgriculturalProduct.Field._id: str_md5_base64(product_name, 16),
        }
        if result.get(SpiderAgriculturalStatistics.Field.doD):
            product_result[SpiderAgriculturalProduct.Field.doD] = result[SpiderAgriculturalStatistics.Field.doD]

        dod_val = result.get(SpiderAgriculturalStatistics.Field.doD,None)
        if dod_val and abs(dod_val) > 20:
            product_result[SpiderAgriculturalProduct.Field.doDSort] = -1
        elif dod_val or dod_val == 0:
            product_result[SpiderAgriculturalProduct.Field.doDSort] = abs(dod_val)
        elif not dod_val:
            product_result[SpiderAgriculturalProduct.Field.doDSort] = -2

        if product_result[SpiderAgriculturalProduct.Field.doDSort] == -2:
            SpiderAgriculturalProduct.s_col.update_one(
                {SpiderAgriculturalProduct.Field._id: product_result[SpiderAgriculturalProduct.Field._id]},
                {"$set": product_result,"$unset":{"doD":""}},
                upsert=False
            )
        else:
            SpiderAgriculturalProduct.s_col.update_one(
                {SpiderAgriculturalProduct.Field._id: product_result[SpiderAgriculturalProduct.Field._id]},
                {"$set": product_result},
                upsert=False
            )


def migrate():
    """
    主执行函数
    """
    # 获取今天日期
    today = date.today()
    # 将字符串转为datetime对象（方便计算）
    publish_date_time = datetime.datetime.strptime(today.strftime("%Y-%m-%d"), "%Y-%m-%d")

    for day_offset in range(2, -1,-1):
        for _ in range(5):
            try:
                # 计算目标日期
                target_date = publish_date_time - timedelta(days=day_offset)
                today_str = target_date.strftime('%Y-%m-%d')

                # 计算前一天
                previous_date = target_date - timedelta(days=1)
                last_today_str = previous_date.strftime('%Y-%m-%d')

                # 计算上个月同一天
                last_month_date = target_date - relativedelta(months=1)
                last_month_str = last_month_date.strftime('%Y-%m-%d')

                market_dict = get_market_dict()
                print('开始统计每天数据')
                # 2. 处理每日统计
                process_daily_statistics(market_dict, today_str, last_today_str, last_month_str)
                break
            except:
                traceback.print_exc()
                continue
    # importer_main()


if __name__ == "__main__":
    migrate()
