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


def process_market_history_statistics(market_dict, today_str):
    """
    处理市场历史统计聚合 (增量更新模式)
    1. 获取当天报价数据进行聚合
    2. 读取产品现有的历史统计
    3. 合并当天数据与历史数据
    """

    # 1. 获取当天的所有报价数据
    daily_quotations = query_mongo(
        SpiderAgriculturalProductQuotation,
        {SpiderAgriculturalProductQuotation.Field.date: today_str},
        [
            SpiderAgriculturalProductQuotation.Field.bulkPrice,
            SpiderAgriculturalProductQuotation.Field.highestPrice,
            SpiderAgriculturalProductQuotation.Field.lowestPrice,
            SpiderAgriculturalProductQuotation.Field.unit,
            SpiderAgriculturalProductQuotation.Field.marketName,
            SpiderAgriculturalProductQuotation.Field.productName
        ]
    )

    if not daily_quotations:
        return

    # 内存聚合当天数据: {product_name: {market_name: {stats...}}}
    daily_agg = {}
    #统计当天的最高价，最低价，平均价，个数
    for doc in daily_quotations:
        pn = doc.get(SpiderAgriculturalProductQuotation.Field.productName)
        mn = doc.get(SpiderAgriculturalProductQuotation.Field.marketName)

        if pn is None or mn is None:
            continue

        if pn not in daily_agg:
            daily_agg[pn] = {}

        if mn not in daily_agg[pn]:
            daily_agg[pn][mn] = {
                'max': None, 'min': None, 'sum': 0.0, 'cnt': 0, 'unit': None
            }

        entry = daily_agg[pn][mn]

        u = doc.get(SpiderAgriculturalProductQuotation.Field.unit)
        h = _to_float_or_none(doc.get(SpiderAgriculturalProductQuotation.Field.highestPrice))
        l = _to_float_or_none(doc.get(SpiderAgriculturalProductQuotation.Field.lowestPrice))
        a = _to_float_or_none(doc.get(SpiderAgriculturalProductQuotation.Field.bulkPrice))

        if entry['unit'] is None and u:
            entry['unit'] = u

        if h is not None and (entry['max'] is None or h > entry['max']):
            entry['max'] = h
        if l is not None and (entry['min'] is None or l < entry['min']):
            entry['min'] = l
        if a is not None:
            entry['sum'] += a
            entry['cnt'] += 1

    # 2 & 3. 遍历有更新的产品，合并历史数据
    for product_name, daily_markets in daily_agg.items():
        # 获取该产品当前的历史统计列表
        product_id = str_md5_base64(product_name, 16)
        product_doc = query_mongo_find_one(
            SpiderAgriculturalProduct,
            {SpiderAgriculturalProduct.Field._id: product_id},
            [SpiderAgriculturalProduct.Field.marketStatisticsList]
        )

        old_stats_list = product_doc.get(SpiderAgriculturalProduct.Field.marketStatisticsList,
                                         []) if product_doc else []

        # 补充历史数据中缺失的高低价
        for item in old_stats_list:
            h = item.get('maxPrice')
            l = item.get('minPrice')
            a = item.get('avg')

            # 如果 avg 不存在，尝试用 sum/count 计算
            if a is None:
                s = item.get('priceSum', 0)
                c = item.get('priceCount', 0)
                if c > 0:
                    a = s / c

            if h is None or l is None:
                nh, nl = _fill_missing_prices(h, l, a)
                if nh is not None:
                    item['maxPrice'] = nh
                if nl is not None:
                    item['minPrice'] = nl

        # 构建旧数据索引 Map
        # 结构: {market_name: item}
        old_stats_map = {item['marketName']: item for item in old_stats_list if 'marketName' in item}

        # 合并后的列表
        new_stats_map = old_stats_map.copy()

        for market_name, daily_entry in daily_markets.items():
            daily_sum = daily_entry['sum']
            daily_cnt = daily_entry['cnt']
            daily_unit = daily_entry['unit']

            # Calculate average for filling missing prices
            daily_avg = (daily_sum / daily_cnt) if daily_cnt else None

            daily_max, daily_min = _fill_missing_prices(
                daily_entry['max'],
                daily_entry['min'],
                daily_avg
            )

            market_info = market_dict.get(market_name, {})

            if market_name in new_stats_map:
                # 合并逻辑
                old_item = new_stats_map[market_name]

                # 更新 Max
                old_max = old_item.get('maxPrice')
                new_max = daily_max
                if old_max is not None and daily_max is not None:
                    new_max = max(old_max, daily_max)
                elif daily_max is None:
                    new_max = old_max

                # 更新 Min
                old_min = old_item.get('minPrice')
                new_min = daily_min
                if old_min is not None and daily_min is not None:
                    new_min = min(old_min, daily_min)
                elif daily_min is None:
                    new_min = old_min

                # 更新 Avg (使用 sum 和 count)
                old_sum = old_item.get('priceSum', 0)
                old_cnt = old_item.get('priceCount', 0)

                new_cnt = old_cnt + daily_cnt
                new_sum = old_sum + daily_sum
                new_avg = round(new_sum / new_cnt, 2) if new_cnt else 0.0

                # 更新条目
                old_item['maxPrice'] = new_max
                old_item['minPrice'] = new_min
                old_item['avg'] = new_avg
                old_item['priceSum'] = new_sum
                old_item['priceCount'] = new_cnt
                # 更新其他可能变化的字段 (如单位、市场信息)
                if daily_unit:
                    old_item['unit'] = daily_unit

                # 确保市场基础信息是最新的
                old_item['province'] = market_info.get('province')
                old_item['marketType'] = market_info.get('productionMarketingType')
                old_item['siteArea'] = market_info.get('siteArea')
                old_item['newMarketName'] = market_info.get('newMarketName')
                old_item['buildingArea'] = market_info.get('buildingArea')

                new_stats_map[market_name] = old_item

            else:
                # 新市场，直接添加
                avg = round(daily_sum / daily_cnt, 2) if daily_cnt else 0.0
                market_tmp = {
                    'marketName': market_name,
                    'maxPrice': daily_max,
                    'minPrice': daily_min,
                    'avg': avg,
                    'priceSum': daily_sum,  # 新增字段，支持增量
                    'priceCount': daily_cnt,  # 新增字段，支持增量
                    'unit': daily_unit,
                    'province': market_info.get('province'),
                    'marketType': market_info.get('productionMarketingType'),
                    'siteArea': market_info.get('siteArea'),
                    'newMarketName': market_info.get('newMarketName'),
                    'buildingArea': market_info.get('buildingArea'),
                }
                clean_dict_data(market_tmp)
                new_stats_map[market_name] = market_tmp

        # 将 Map 转回 List 并排序
        market_stats_list = list(new_stats_map.values())

        if market_stats_list:
            new_result = {
                SpiderAgriculturalProduct.Field._id: product_id,
                SpiderAgriculturalProduct.Field.updateStatisticsTime: datetime.datetime.utcnow(),
                SpiderAgriculturalProduct.Field.marketStatisticsList: sorted(market_stats_list, key=lambda x: x['avg'],
                                                                             reverse=False)
            }
            SpiderAgriculturalProduct.s_col.update_one(
                {SpiderAgriculturalProduct.Field._id: new_result[SpiderAgriculturalProduct.Field._id]},
                {"$set": new_result},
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

    for day_offset in range(14, 0,-1):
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

                # today_str = '2025-12-03'
                # last_today_str = '2025-12-02'
                # last_month_str = '2025-11-03'
                market_dict = get_market_dict()
                print('开始统计每天数据')
                # 2. 处理每日统计
                # process_daily_statistics(market_dict, today_str, last_today_str, last_month_str)
                # d += timedelta(days=1)
                print('开始统计历史数据')

                # 3. 处理市场历史统计聚合 (增量)
                process_market_history_statistics(market_dict, today_str)

                # 4. 调用数据导入
                break
            except:
                traceback.print_exc()
                continue
    # importer_main()


if __name__ == "__main__":
    migrate()
