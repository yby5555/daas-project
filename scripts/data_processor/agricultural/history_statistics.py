# -*- coding: utf-8 -*-
"""
    history_statistics.py
    ~~~~~~~~~~~~~~~~~~~~~

    市场历史统计聚合。

    # 执行命令
    python -m scripts.data_processor.agricultural.history_statistics

    :author: YBY
    :copyright: (c) 2025, Tungee
    :date created: 2025-12-08
    :python version: 3.8
"""
import datetime
import traceback
from datetime import date, timedelta
from pymongo import UpdateOne

from apps.model.agricultural.agricultural_production import AgriculturalProduct
from apps.model.agricultural.agricultural_spider import (
    SpiderAgriculturalProduct,
    SpiderAgriculturalProductQuotation,
    SpiderAgriculturalMarket
)
from scripts.data_processor.agricultural.until.create_id import str_md5_base64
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

    for day_offset in range(1, 0,-1):
        for _ in range(5):
            try:
                # 计算目标日期
                target_date = publish_date_time - timedelta(days=day_offset)
                today_str = target_date.strftime('%Y-%m-%d')

                market_dict = get_market_dict()

                print('开始统计历史数据')

                process_market_history_statistics(market_dict, today_str)

                break
            except:
                traceback.print_exc()
                continue

    cursor = SpiderAgriculturalProduct.s_col.find({})
    ops = list()
    for doc in cursor:
        if doc.get("marketStatisticsList"):
            ops.append(UpdateOne(
                {"_id": doc.get("_id")},
                {"$set": {"marketStatisticsList": doc.get("marketStatisticsList")}},
                upsert=False
            ))
        if len(ops) >= 100:
            AgriculturalProduct.p_col.bulk_write(ops)
            ops = list()
    if ops:
        AgriculturalProduct.p_col.bulk_write(ops)





if __name__ == "__main__":
    migrate()
