# -*- coding: utf-8 -*-
"""
    automobile.py
    ~~~~~~~
    
    
    
    :author: YBY
    :copyright: (c) 2025, Tungee
    :date created: 2025-12-17
    :python version: 3.8
"""
from datetime import date

from apps.model.automobile.business_district import BusinessDistrict
from apps.model.automobile.car_model import CarModel
from apps.model.automobile.car_statistics import CarStatistics
from apps.model.automobile.car_trim import CarTrim
from apps.model.automobile.dealer import Dealer
from apps.model.automobile.manufacturer import Manufacturer
from apps.utils.common import Error, query_mongo_paginate
from apps.utils.id_helper import name_id_to_la_id, la_id_to_name_id



def aggregate_statistics_by_region(num_list, province=None):
    """
    根据省份或城市聚合统计数据

    Args:
        num_list: MongoDB 查询返回的游标
        province: 指定的省份（如果为 None 则按省份聚合，否则按该省份下的城市聚合）

    Returns:
        dict: 聚合结果
    """
    if province:
        # 根据指定省份下的城市进行聚合
        result = {}
        for item in num_list:
            if item.get(CarStatistics.Field.province) == province:
                city = item.get(CarStatistics.Field.city)
                num = item.get(CarStatistics.Field.num, 0)

                if city:
                    result[city] = result.get(city, 0) + num
        return result
    else:
        # 根据省份进行聚合
        province_data = {}
        for item in num_list:
            prov = item.get(CarStatistics.Field.province).replace('省', '')
            num = item.get(CarStatistics.Field.num, 0)

            if prov:
                province_data[prov] = province_data.get(prov, 0) + num

        return province_data


def query_mongo_find_one(model, query, fields=None):
    if fields:
        cursor = model.s_col.find_one(query, fields)
    else:
        cursor = model.s_col.find_one(query)

    return cursor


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


def get_monthly_reg_rank_compact(data, target_id, months=12):
    """
    获取指定车型最近每个月的REG排名

    Args:
        data: 所有车型数据列表
        target_id: 目标车型ID
        months: 统计最近几个月（默认12个月）

    Returns:
        [
            {
                'month': '2025-01',
                'rank': 排名,
                'reg_value': REG值,
            },
            ...
        ]
    """
    # 1. 预处理数据，构建 month -> sales_list 的索引，降低时间复杂度
    sales_by_month = {}
    all_dates = set()

    for car in data:
        car_id = car.get('_id')
        if not car_id: continue  # 跳过无效数据

        for sale in car.get(CarModel.Field.nationalHistoricalSalesList, []):
            date = sale.get('date')
            reg = sale.get('REG')

            if date and reg is not None:  # 只有当日期和REG都存在时才记录
                reg = int(reg)
                all_dates.add(date)
                if date not in sales_by_month:
                    sales_by_month[date] = []
                sales_by_month[date].append((car_id, reg))

    # 2. 获取最近的月份
    sorted_months = sorted(
        all_dates,
        key=lambda x: tuple(map(int, x.replace('/', '-').split('-'))),  # 兼容简单格式错误
        reverse=True
    )[:months]

    result = []

    # 3. 直接查表计算排名
    for month in sorted(sorted_months, key=lambda x: tuple(map(int, x.split('-')))):
        month_data = sales_by_month.get(month, [])
        # 排序
        month_data.sort(key=lambda x: x[1], reverse=True)

        rank = 0
        target_reg = 0

        # 查找目标
        for i, (cid, reg) in enumerate(month_data, 1):
            if cid == target_id:
                rank = i
                target_reg = reg
                break

        result.append({
            'month': month,
            'rank': rank,  # 如果是0，表示未上榜或无数据
            'reg_value': target_reg
        })

    return result


def query_six_month_to_num(model, query, fields=None):
    """
        只适合车辆的统计
    """
    today = date.today()
    month_list = []
    for i in range(3):
        # 计算当前月份往前推 i 个月
        year = today.year
        month = today.month - i
        while month <= 0:
            month += 12
            year -= 1
        month_str = f"{year}{month:02d}"
        month_list.append(month_str)
    num = None
    for month_str in month_list:
        query.update({model.Field.year: month_str})
        num = model.s_col.find_one(query, fields)
        if num:
            break
    return num


def aggregate_and_sort_by_province(data):
    """
    根据省份聚合num并排序

    Args:
        data: 数据列表，每个元素包含province和num字段

    Returns:
        按num降序排序的聚合结果列表
        [{'province': '广东', 'total_num': 100}, ...]
    """
    # 方法1：使用字典统计
    province_totals = {}

    for item in data:
        province = item.get(CarStatistics.Field.province)
        num = item.get(CarStatistics.Field.num, 0)

        if province:
            province_totals[province] = province_totals.get(province, 0) + num

    # 转换为列表并排序
    result = [
        {CarStatistics.Field.province: province, CarStatistics.Field.num: total}
        for province, total in sorted(
            province_totals.items(),
            key=lambda x: x[1],
            reverse=True
        )
    ]

    return result


def logic_manufacturer_search(form_data):
    """品牌厂商列表查询

    Args:
        keyword (str): 搜索关键词（品牌名）。
        manufacturerCompany (str): 品牌厂商总公司。
        brandCountry (str): 品牌所属国。
        annualSalesVolumeMin (int): 年销量下限（万辆）。
        annualSalesVolumeMax (int): 年销量上限（万辆）。
        newModelLaunchTimeMin (str): 新款上市时间起始，格式YYYY-MM-DD。
        newModelLaunchTimeMax (str): 新款上市时间截止，格式YYYY-MM-DD。
        pageIndex (int): 页码，从1开始。
        pageSize (int): 每页数量，最大10。

    Returns:
        _id (str): 品牌厂商id。
        manufacturerName (str): 品牌厂商名称。
        manufacturerLogo (str): 品牌厂商logo。
        manufacturerCompany (str): 品牌厂商总公司。
        manufacturerCompanyId (str): 品牌厂商总公司id。
        brandHomepage (str): 品牌官网。
        brandCountry (str): 品牌所属国。
        priceRage (str): 价格区间。
        hotSellingCarModelName (str): 热销车型名称
        annualSalesVolume (int): 年销量（辆）。
        onSaleCarModelNum (int): 在售车型数量
        onSaleCarTrimNum (int): 在售车款数量
        newModelLaunchTime (str): 新款上市时间，格式YYYY-MM-DD。
        newModelNumThisYear (int): 今年新款数量

    """

    # 翻页参数
    page_index = form_data.get('pageIndex', default=1, type=int)
    page_size = form_data.get('pageSize', default=10, type=int)

    query = {}

    # 关键词（车辆品牌）
    if form_data.get("keyword"):
        query.update({
            Manufacturer.Field.manufacturerName: {
                '$regex': form_data['keyword']
            }
        })

    # 总公司
    if form_data.get("manufacturerCompany"):
        query.update({
            Manufacturer.Field.manufacturerCompany: {
                '$regex': form_data['manufacturerCompany']
            }
        })

    # 品牌所属国
    if form_data.get("brandCountry"):
        query.update({
            Manufacturer.Field.brandCountry: form_data['brandCountry']
        })

    # 年销售量
    annual_sales_volume = {}
    if form_data.get("annualSalesVolumeMin"):
        annual_sales_volume_min = form_data.get("annualSalesVolumeMin", type=int)
        annual_sales_volume['$gte'] = annual_sales_volume_min
    if form_data.get("annualSalesVolumeMax"):
        annual_sales_volume_max = form_data.get("annualSalesVolumeMax", type=int)
        annual_sales_volume['$lte'] = annual_sales_volume_max
    if annual_sales_volume:
        query.update({
            Manufacturer.Field.annualSalesVolume: annual_sales_volume
        })

    # 新款上市时间
    new_model_launch_time = {}
    if form_data.get("newModelLaunchTimeMin"):
        new_model_launch_time_min = form_data.get("newModelLaunchTimeMin")
        new_model_launch_time['$gte'] = new_model_launch_time_min
    if form_data.get("newModelLaunchTimeMax"):
        new_model_launch_time_max = form_data.get("newModelLaunchTimeMax")
        new_model_launch_time['$lte'] = new_model_launch_time_max
    if new_model_launch_time:
        query.update({
            Manufacturer.Field.newModelLaunchTime: new_model_launch_time
        })

    # 查询数据
    fields = [
        Manufacturer.Field._id,
        Manufacturer.Field.manufacturerName,
        Manufacturer.Field.manufacturerLogo,
        Manufacturer.Field.manufacturerCompany,
        Manufacturer.Field.manufacturerCompanyId,
        Manufacturer.Field.brandHomepage,
        Manufacturer.Field.brandCountry,
        Manufacturer.Field.priceRange,
        Manufacturer.Field.hotSellingCarModelName,
        Manufacturer.Field.annualSalesVolume,
        Manufacturer.Field.onSaleCarModelNum,
        Manufacturer.Field.onSaleCarTrimNum,
        Manufacturer.Field.newModelLaunchTime,
        Manufacturer.Field.newModelNumThisYear,
    ]

    sort = [
        (Manufacturer.Field.annualSalesVolume, -1),
        (Manufacturer.Field._id, 1)
    ]

    manufacturer_list, total = query_mongo_paginate(Manufacturer, query, fields, sort=sort, page=page_index,
                                                    size=page_size, pop_id=False)
    if manufacturer_list:
        new_manufacturer_list = []
        for item in manufacturer_list:
            item[Manufacturer.Field._id] = name_id_to_la_id(item[Manufacturer.Field._id])
            new_manufacturer_list.append(item)

        result = {
            'dataList': new_manufacturer_list,
            'dataCount': len(new_manufacturer_list),
            'dataPage': page_index,
            'dataTotal': total
        }
        return 1, {}, result, None

    return 0, Error.GET_DATA_FAIL, None, None


def logic_manufacturer_details(manufacturer_id):
    """品牌厂商详情

    Args:
        manufacturerId (str): 品牌厂商id。

    Returns:
        _id (str): 品牌厂商id。
        manufacturerName (str): 品牌厂商名称。
        manufacturerLogo (str): 品牌厂商logo。
        manufacturerCompany (str): 品牌厂商总公司。
        manufacturerCompanyId (str): 品牌厂商总公司id。
        brandHomepage (str): 品牌官网。
        brandCountry (str): 品牌所属国。
        priceRage (str): 价格区间。
        hotSellingCarModelName(str):热销车型.
        hotSellingCarModelList (list): 热销车型列表
        annualSalesVolume (int): 年销量（辆）。
        onSaleCarModelNum (int): 在售车型数量
        onSaleCarTrimNum (int): 在售车款数量
        newModelLaunchTime (str): 新款上市时间，格式YYYY-MM-DD。
        newModelNumThisYear (int): 今年新款数量。
        manufacturerIntroduction (str): 品牌厂商简介。
        brandStoreList(List): 门店id列表
        nationalHistoricalSalesList (list): 全国历史销量列表
        businessDistrictNum(int)：商圈数量
        monthAvgFootTraffic(int): 月均客流
        brandStoreNum (int): 门店数量
        brandMonthSales (int): 月销量


    """
    # 验证参数
    try:
        manufacturer_id = la_id_to_name_id(manufacturer_id)
    except AssertionError:
        return 0, Error.PARAMS_ERROR, None, None

    query = {}
    # 构造查询条件
    query.update({
        Manufacturer.Field._id: manufacturer_id
    })

    # 查询数据
    fields = [
        # Manufacturer.Field._id,
        Manufacturer.Field.manufacturerName,
        Manufacturer.Field.manufacturerLogo,
        Manufacturer.Field.manufacturerCompany,
        Manufacturer.Field.manufacturerCompanyId,
        Manufacturer.Field.brandHomepage,
        Manufacturer.Field.brandCountry,
        Manufacturer.Field.priceRange,
        Manufacturer.Field.hotSellingCarModelName,
        Manufacturer.Field.hotSellingCarModelList,
        Manufacturer.Field.annualSalesVolume,
        Manufacturer.Field.onSaleCarModelNum,
        Manufacturer.Field.onSaleCarTrimNum,
        Manufacturer.Field.newModelLaunchTime,
        Manufacturer.Field.newModelNumThisYear,
        Manufacturer.Field.manufacturerIntroduction,
        Manufacturer.Field.brandStoreList,
        Manufacturer.Field.nationalHistoricalSalesList,
        Manufacturer.Field.businessDistrictNum,
        Manufacturer.Field.monthAvgFootTraffic,

    ]

    manufacturer_item = query_mongo_find_one(Manufacturer, query, fields=fields)

    all_car_model = CarModel.s_col.find(
        {
            CarModel.Field.manufacturerId: manufacturer_id,
            CarModel.Field.status: '0',
        }, {
            CarModel.Field.carModelName,
            CarModel.Field._id
        }
    )
    all_car_model = list(all_car_model)
    all_car_model_dict = {}
    for item in all_car_model:
        all_car_model_dict[item[CarModel.Field.carModelName]] = name_id_to_la_id(item[CarModel.Field._id])

    if manufacturer_item:
        new_manufacturer_item = {}
        if manufacturer_item.get(Manufacturer.Field.brandStoreList, []):
            new_manufacturer_item[Manufacturer.Field.brandStoreNum] = len(
                manufacturer_item.get(Manufacturer.Field.brandStoreList, []))
            manufacturer_item.pop(Manufacturer.Field.brandStoreList)
            month_list = manufacturer_item.get(Manufacturer.Field.nationalHistoricalSalesList, [])
            for item_month in month_list:
                if item_month.get('REG'):
                    new_manufacturer_item[Manufacturer.Field.brandMonthSales] = item_month.get('REG')
                    break
            # num = query_six_month_to_num(CarStatistics,
            #                              {
            #                                  CarStatistics.Field.nameId: manufacturer_id,
            #                                  CarStatistics.Field.nameIdSource: Manufacturer.COL_NAME,
            #                                  CarStatistics.Field.city: '全国',
            #                              }, {
            #                                  CarStatistics.Field.num
            #                              })
            # if num:
            #     new_manufacturer_item[Manufacturer.Field.brandMonthSales] = num.get(CarStatistics.Field.num, 0)
        manufacturer_item.pop(Manufacturer.Field._id)
        new_manufacturer_item.update(manufacturer_item)
        new_manufacturer_item['all_car_model_dict'] = all_car_model_dict
        return 1, {}, new_manufacturer_item, None

    return 0, Error.GET_DATA_FAIL, None, None


def parse_foot_traffic(traffic):
    """解析客流字段，返回月均客流（人次）"""
    if not traffic:
        return 0
    if isinstance(traffic, (int, float)):
        return float(traffic)
    return 0


def logic_manufacturer_business_layout(manufacturer_id, province):
    """经营布局

    Args:
        manufacturerId (str): 品牌厂商id。
        province (str): 省份。

    Returns:
        storeLayout
            storeLocation (str): 门店位置。
            storeNum (int): 门店数量。
            monthlySalesVolume (int): 月销量（辆）。
            percentage(float): 占比
            businessDistrictNum (int): 入驻商圈数量。
            storeSurroundMonthlyTraffic (int): 门店周边月均客流量。

    """
    try:
        manufacturer_id = la_id_to_name_id(manufacturer_id)
    except AssertionError:
        return 0, Error.PARAMS_ERROR, None, None

    query = {}
    # 构造查询条件
    query.update({
        Manufacturer.Field._id: manufacturer_id
    })

    # 查询数据
    fields = [
        Manufacturer.Field.brandStoreList,
    ]

    manufacturer_item = query_mongo_find_one(Manufacturer, query, fields=fields)

    if manufacturer_item:
        if not manufacturer_item.get(Manufacturer.Field.brandStoreList):
            return 1, {}, {"storeLayout": []}, None

        Dealer_cursor = Dealer.s_col.find(
            {
                Dealer.Field._id: {'$in': manufacturer_item.get(Manufacturer.Field.brandStoreList)},
            }, {
                Dealer.Field.province,
                Dealer.Field.city,
                Dealer.Field.district,
                Dealer.Field.businessDistrictId,
                Dealer.Field.businessMonthFootTraffic
            })
        Dealer_cursor = list(Dealer_cursor)

        city_counts = {}  # ok
        city_dict = {}
        city_districts = {}  # 存储各城市/省份的商圈流量数据 {city: {district_id: traffic}}

        if province:
            for item in Dealer_cursor:
                if item.get(Dealer.Field.province).replace('省', '') == province and item.get(
                        Dealer.Field.city) is not None:
                    city = item.get(Dealer.Field.city)
                    city_counts[city] = city_counts.get(city, 0) + 1

                    # 统计商圈流量
                    bid = item.get(Dealer.Field.businessDistrictId)
                    traffic_raw = item.get(Dealer.Field.businessMonthFootTraffic)
                    if bid:
                        if city not in city_districts:
                            city_districts[city] = {}
                        traffic = parse_foot_traffic(traffic_raw)
                        if bid not in city_districts[city]:
                            city_districts[city][bid] = traffic

            city_list = list(city_counts.keys())
            if city_list:
                city_dict = {
                    CarStatistics.Field.city: {
                        "$in": city_list
                    }
                }

        else:
            for item in Dealer_cursor:
                if item.get(Dealer.Field.province) is not None:
                    prov = item.get(Dealer.Field.province).replace('省', '')
                    city_counts[prov] = city_counts.get(prov, 0) + 1

                    # 统计商圈流量
                    bid = item.get(Dealer.Field.businessDistrictId)
                    traffic_raw = item.get(Dealer.Field.businessMonthFootTraffic)
                    if bid:
                        if prov not in city_districts:
                            city_districts[prov] = {}
                        traffic = parse_foot_traffic(traffic_raw)
                        if bid not in city_districts[prov]:
                            city_districts[prov][bid] = traffic

            city_list = list(city_counts.keys())
            if city_list:
                city_dict = {
                    CarStatistics.Field.province: {
                        "$in": city_list
                    }
                }
        if not city_dict:
            return 1, {}, {"storeLayout": []}, None

        today = date.today()
        month_list = []
        for i in range(3):
            # 计算当前月份往前推 i 个月
            year = today.year
            month = today.month - i
            while month <= 0:
                month += 12
                year -= 1
            month_str = f"{year}{month:02d}"
            month_list.append(month_str)
        num_list = None
        for month_str in month_list:
            query = {
                CarStatistics.Field.nameId: manufacturer_id,
                CarStatistics.Field.nameIdSource: Manufacturer.COL_NAME,
                CarStatistics.Field.year: month_str
            }
            query.update(city_dict)
            cursor = CarStatistics.s_col.find(query, {
                CarStatistics.Field.province,
                CarStatistics.Field.city,
                CarStatistics.Field.num
            })
            num_list = list(cursor)

            if num_list:
                break
        result_addr_list = []
        city_item_dict = aggregate_statistics_by_region(num_list, province)
        for item_key, item_value in city_counts.items():
            tmp = {}
            tmp['storeLocation'] = item_key
            tmp['storeNum'] = item_value
            tmp['monthlySalesVolume'] = city_item_dict.get(item_key, 0)
            tmp['percentage'] = round(city_counts[item_key] / sum(city_counts.values()) * 100, 2)
            # 计算入驻商圈数量和平均客流量
            districts = city_districts.get(item_key, {})
            occupied_num = len(districts)

            # total_traffic = sum(districts.values())
            # avg_traffic = total_traffic / occupied_num if occupied_num > 0 else 0
            # 过滤掉流量为0的数据
            valid_traffic_values = [v for v in districts.values() if v > 0]
            valid_count = len(valid_traffic_values)
            total_traffic = sum(valid_traffic_values)

            avg_traffic = total_traffic / valid_count if valid_count > 0 else 0

            tmp['businessDistrictNum'] = occupied_num
            tmp['storeSurroundMonthlyTraffic'] = int(avg_traffic)

            result_addr_list.append(tmp)

        return 1, {}, {"storeLayout": result_addr_list}, None

        # if num_list:
        #     city_item_dict = aggregate_statistics_by_region(num_list,province)
        #     for item_key,item_value in city_item_dict.items():
        #         tmp = {}
        #         tmp['storeLocation'] = item_key
        #         tmp['storeNum'] = city_counts[item_key]
        #         tmp['monthlySalesVolume'] = item_value
        #         tmp['percentage'] = round(city_counts[item_key]/sum(city_counts.values()) * 100, 2)
        #
        #         # 计算入驻商圈数量和平均客流量
        #         districts = city_districts.get(item_key, {})
        #         occupied_num = len(districts)
        #
        #
        #         # total_traffic = sum(districts.values())
        #         # avg_traffic = total_traffic / occupied_num if occupied_num > 0 else 0
        #         # 过滤掉流量为0的数据
        #         valid_traffic_values = [v for v in districts.values() if v > 0]
        #         valid_count = len(valid_traffic_values)
        #         total_traffic = sum(valid_traffic_values)
        #
        #         avg_traffic = total_traffic / valid_count if valid_count > 0 else 0
        #
        #         tmp['businessDistrictNum'] = occupied_num
        #         tmp['storeSurroundMonthlyTraffic'] = int(avg_traffic)
        #
        #         result_addr_list.append(tmp)
        #
        # if result_addr_list:
        #     # 补充入驻商圈数量和平均客流量

        # return 1, {}, {"storeLayout": result_addr_list,"Dealer_cursor":Dealer_cursor}, None

    return 0, Error.GET_DATA_FAIL, None, None


def logic_manufacturer_car_model_launch_trend(manufacturer_id):
    """品牌厂商车型车款上市趋势

    Args:
        manufacturerId (str): 品牌厂商id。

    Returns:
        carModelStatusList(list of dict):车型
            year (str): 年份，格式YYYY。
            onSalesVolume (int): 在售数量（款）。
            offSalesVolume (int): 停售数量（款）。
        carTrimStatusList(list of dict):车型
            year (str): 年份，格式YYYY。
            onSalesVolume (int): 在售数量（款）。
            offSalesVolume (int): 停售数量（款）。

    """
    try:
        manufacturer_id = la_id_to_name_id(manufacturer_id)
    except AssertionError:
        return 0, Error.PARAMS_ERROR, None, None

    CarModel_cursor = CarModel.s_col.find(
        {
            CarModel.Field.manufacturerId: manufacturer_id,
        }, {
            CarModel.Field.status,
            CarModel.Field.launchTime,
            CarModel.Field.carTrimList
        })

    carModel_year_stats = {}
    carTrim_year_stats = {}
    for item in CarModel_cursor:
        if item.get(CarModel.Field.launchTime):
            year = item.get(CarModel.Field.launchTime).split('-')[0]
            if year not in carModel_year_stats:
                carModel_year_stats[year] = [0, 0]  # [on, off]
                carTrim_year_stats[year] = [0, 0]
            status = item.get(CarModel.Field.status)
            if status == '0':
                carModel_year_stats[year][0] += 1
                carTrim_year_stats[year][0] += len(item.get(CarModel.Field.carTrimList, []))
            elif status == '1':
                carModel_year_stats[year][1] += 1
                carTrim_year_stats[year][1] += len(item.get(CarModel.Field.carTrimList, []))
    carModelStatusList = [
        {'year': y, 'onSalesVolume': s[0], 'offSalesVolume': s[1]}
        for y, s in sorted(carModel_year_stats.items())
    ]
    carTrimStatusList = [
        {'year': y, 'onSalesVolume': s[0], 'offSalesVolume': s[1]}
        for y, s in sorted(carTrim_year_stats.items())
    ]
    if carModelStatusList:
        return 1, {}, {"carModelStatusList": carModelStatusList, "carTrimStatusList": carTrimStatusList}, None

    return 0, Error.GET_DATA_FAIL, None, None


def logic_manufacturer_car_trim_launch_trend(manufacturer_id):
    """品牌厂商车款上市趋势

    Args:
        manufacturerId (str): 品牌厂商id。

    Returns:
        year (str): 年份，格式YYYY。
        onSalesVolume (int): 在售数量（款）。
        offSalesVolume (int): 停售数量（款）。

    """
    try:
        manufacturer_id = la_id_to_name_id(manufacturer_id)
    except AssertionError:
        return 0, Error.PARAMS_ERROR, None, None

    CarModel_cursor = CarModel.s_col.find(
        {
            CarModel.Field.manufacturerId: manufacturer_id,
        }, {
            CarModel.Field.status,
            CarModel.Field.launchTime,
            CarModel.Field._id

        })

    newCarModelList = []
    car_model_ids = []

    # 1. 收集所有车型ID
    for carModel_item in CarModel_cursor:
        car_model_ids.append(carModel_item.get(CarModel.Field._id))
        newCarModelList.append(carModel_item)

    # 2. 批量查询所有相关车款，并在内存中统计
    # 避免在循环中使用 count_documents
    trim_counts = {}
    if car_model_ids:
        # 查询所有相关车款，只取 carModelId 字段以减少传输量
        trim_cursor = CarTrim.s_col.find(
            {CarTrim.Field.carModelId: {"$in": car_model_ids}},
            {CarTrim.Field.carModelId}
        )

        # 在内存中进行分组统计
        for trim in trim_cursor:
            mid = trim.get(CarTrim.Field.carModelId)
            trim_counts[mid] = trim_counts.get(mid, 0) + 1

    # 3. 将统计结果回填
    for carModel_item in newCarModelList:
        carModel_id = carModel_item.get(CarModel.Field._id)
        carModel_item['num'] = trim_counts.get(carModel_id, 0)

    year_stats = {}
    for item in newCarModelList:
        if item.get(CarModel.Field.launchTime):
            year = item.get(CarModel.Field.launchTime).split('-')[0]
            if year not in year_stats:
                year_stats[year] = [0, 0]  # [on, off]
            status = item.get(CarModel.Field.status)
            if status == '0':
                year_stats[year][0] += item.get('num', 0)
            elif status == '1':
                year_stats[year][1] += item.get('num', 0)
    carStatusList = [
        {'year': y, 'onSalesVolume': s[0], 'offSalesVolume': s[1]}
        for y, s in sorted(year_stats.items())
    ]
    if carStatusList:
        return 1, {}, {"carTrimLaunchTrend": carStatusList}, None

    return 0, Error.GET_DATA_FAIL, None, None


def logic_manufacturer_car_type_price_distribution(manufacturer_id, level=None):
    """品牌厂商车型类别价格分布

    Args:
        manufacturerId (str): 品牌厂商id。
        level (str): 级别。

    Returns:
        carTypePriceDistribution (list of dict): 车型类别价格分布。
            priceRange (str): 价格区间。
            count (int): 数量。

    """
    try:
        manufacturer_id = la_id_to_name_id(manufacturer_id)
    except AssertionError:
        return 0, Error.PARAMS_ERROR, None, None
    query = {
        CarModel.Field.manufacturerId: manufacturer_id,

    }
    if level:
        query[CarModel.Field.level] = level

    CarModel_cursor = CarModel.s_col.find(
        query, {
            CarModel.Field.price

        })

    ranges = [
        ("10万以下", 0, 10),
        ("10-20万", 10, 20),
        ("20-30万", 20, 30),
        ("30-50万", 30, 50),
        ("50-100万", 50, 100),
        ("100万以上", 100, float('inf'))
    ]
    counts = {label: 0 for label, _, _ in ranges}
    total = 0

    for Car_Model in CarModel_cursor:
        item = Car_Model.get(CarModel.Field.price)
        if item and 'min' in item and 'max' in item:

            avg = (item.get('min', 0) + item.get('max', 0)) / 2
            total += 1
            for label, min_val, max_val in ranges:
                if min_val <= avg < max_val:
                    counts[label] += 1
                    break
    if total != 0:
        carStatusList = [{"priceRange": label, "percentage": f"{round(count / total * 100, 2)}%", "num": count} for
                         label, count in counts.items()]
        return 1, {}, {"carTypePriceDistribution": carStatusList}, None

    return 0, Error.GET_DATA_FAIL, None, None


def logic_manufacturer_on_sale_car_model_list(manufacturer_id, page_index, page_size):
    """品牌厂商在售车型列表

    Args:
        manufacturerId (str): 品牌厂商id。
        pageIndex (int): 页码，从1开始。
        pageSize (int): 每页数量，最大10。

    Returns:
        carModelName (str): 车型名称。
        level (str): 车型类别。
        price (str): 价格。
        mainImageOss (str): 车型主图oss。
        carTrimNum (list of str): 车款数量。

    """
    try:
        manufacturer_id = la_id_to_name_id(manufacturer_id)
    except AssertionError:
        return 0, Error.PARAMS_ERROR, None, None

    try:
        (page_index or page_size)
    except AssertionError:
        return 0, Error.PARAMS_ERROR, None, None

    query = {
        CarModel.Field.manufacturerId: manufacturer_id,
        CarModel.Field.status: '0',
    }

    fields = {
        CarModel.Field.carModelName,
        CarModel.Field.level,
        CarModel.Field.price,
        CarModel.Field.imageOss,
        CarModel.Field.carTrimList
    }

    sort = [
        (CarModel.Field.imageOss, -1),
        (CarModel.Field.launchTime, -1),
        (CarModel.Field._id, 1)

    ]

    car_model_list, total = query_mongo(CarModel, query, fields=fields, sort=sort, page=page_index, size=page_size)

    new_car_model_list = []

    for item in car_model_list:
        item['carTrimNum'] = len(item.get(CarModel.Field.carTrimList,[]))
        item.pop(CarModel.Field.carTrimList, None)
        item[CarModel.Field._id] = name_id_to_la_id(item[CarModel.Field._id])
        new_car_model_list.append(item)

    if new_car_model_list:
        result = {
            'dataList': new_car_model_list,
            'dataCount': len(new_car_model_list),
            'dataPage': page_index,
            'dataTotal': total
        }
        return 1, {}, result, None

    return 0, Error.GET_DATA_FAIL, None, None


def logic_manufacturer_intra_brand_sales_ranking(manufacturer_id, carId):
    """品牌内车型销量排名

    Args:
        manufacturerId (str): 品牌厂商id。
        carId (str): 车型级别

    Returns:
        carModelName(str): 车型名称
        salesList (list of dict): 销量列表。
            month (str): 月份。
            rank (int): 排名。
            reg_value (int): REG值（辆）。

    """
    try:
        manufacturer_id = la_id_to_name_id(manufacturer_id)
    except AssertionError:
        return 0, Error.PARAMS_ERROR, None, None
    if carId:
        try:
            carId = la_id_to_name_id(carId)
        except AssertionError:
            return 0, Error.PARAMS_ERROR, None, None

    query = {
        CarModel.Field.manufacturerId: manufacturer_id,
    }

    CarModel_cursor = CarModel.s_col.find(
        query, {
            CarModel.Field._id,
            CarModel.Field.carModelName,
            CarModel.Field.nationalHistoricalSalesList
        })
    CarModel_cursor = list(CarModel_cursor)

    if not CarModel_cursor:
        return 0, Error.GET_DATA_FAIL, None, None

    car_model_Id_dict = {item[CarModel.Field._id]: item[CarModel.Field.carModelName] for item in CarModel_cursor}
    car_model_Id_list = list(car_model_Id_dict.keys())

    if carId:
        item_id = carId
    else:
        current_year = date.today().year
        item_max = None
        for i in range(6):
            check_year = str(current_year - i)
            item_max = CarStatistics.s_col.find({
                CarStatistics.Field.nameId: {'$in': car_model_Id_list},
                CarStatistics.Field.nameIdSource: CarModel.COL_NAME,
                CarStatistics.Field.city: '全国',
                CarStatistics.Field.year: check_year
            }, {
                CarStatistics.Field.nameId,
            }).sort([(CarStatistics.Field.num, -1)])
            item_max = list(item_max)

            if item_max:
                break
        if not item_max:
            return 0, Error.GET_DATA_FAIL, None, None
        item_id = item_max[0].get(CarStatistics.Field.nameId)
    salesList = get_monthly_reg_rank_compact(CarModel_cursor, item_id)
    result = {
        CarModel.Field.carModelName: car_model_Id_dict[item_id],
        "salesList": salesList
    }
    return 1, {}, result, None


def logic_manufacturer_national_sales_ranking(manufacturer_id, year, month, carId):
    """车型全国区域销量排名

    Args:
        manufacturerId (str): 品牌厂商id。
        year (str): 年份。
        month (str): 月份。

    Returns:
        carModelName(str): 车型名称
        salesList (list of dict): 全国销量排名。
            province (str): 省份。
            num (int): 销量（辆）。

    """
    try:
        manufacturer_id = la_id_to_name_id(manufacturer_id)
    except AssertionError:
        return 0, Error.PARAMS_ERROR, None, None
    if carId:
        try:
            carId = la_id_to_name_id(carId)
        except AssertionError:
            return 0, Error.PARAMS_ERROR, None, None

    query = {
        CarModel.Field.manufacturerId: manufacturer_id,
    }

    CarModel_cursor = CarModel.s_col.find(
        query, {
            CarModel.Field._id,
            CarModel.Field.carModelName,
        })

    car_model_Id_dict = {item[CarModel.Field._id]: item[CarModel.Field.carModelName] for item in CarModel_cursor}
    car_model_Id_list = list(car_model_Id_dict.keys())

    if not car_model_Id_list:
        return 0, Error.GET_DATA_FAIL, None, None

    if carId:
        item_id = carId
    else:
        current_year = date.today().year
        item_max = None
        for i in range(6):
            check_year = str(current_year - i)
            item_max = CarStatistics.s_col.find({
                CarStatistics.Field.nameId: {'$in': car_model_Id_list},
                CarStatistics.Field.nameIdSource: CarModel.COL_NAME,
                CarStatistics.Field.city: '全国',
                CarStatistics.Field.year: check_year
            }, {
                CarStatistics.Field.nameId,
            }).sort([(CarStatistics.Field.num, -1)])
            item_max = list(item_max)
            if item_max:
                break
        if not item_max:
            return 0, Error.GET_DATA_FAIL, None, None
        item_id = item_max[0].get(CarStatistics.Field.nameId)
    item_list = None
    m = None
    y = None
    if not year and not month:
        current_date = date.today()
        current_year = current_date.year
        current_month = current_date.month

        for i in range(6):
            m = current_month - i
            y = current_year
            if m <= 0:
                y -= 1
                m += 12
            
            check_time = f"{y}{m:02d}"

            item_list = CarStatistics.s_col.find({
                CarStatistics.Field.nameId: item_id,
                CarStatistics.Field.nameIdSource: CarModel.COL_NAME,
                CarStatistics.Field.year: check_time
            }, {
                CarStatistics.Field.num,
                CarStatistics.Field.province,
            })
            item_list = list(item_list)
            if item_list:
                break

    elif year and not month:
        item_list = CarStatistics.s_col.find({
            CarStatistics.Field.nameId: item_id,
            CarStatistics.Field.nameIdSource: CarModel.COL_NAME,
            CarStatistics.Field.year: year
        }, {
            CarStatistics.Field.num,
            CarStatistics.Field.province,
        })
        item_list = list(item_list)

    elif year and month:
        pub_time = year + month
        item_list = CarStatistics.s_col.find({
            CarStatistics.Field.nameId: item_id,
            CarStatistics.Field.nameIdSource: CarModel.COL_NAME,
            CarStatistics.Field.year: pub_time
        }, {
            CarStatistics.Field.num,
            CarStatistics.Field.province,
        })
        item_list = list(item_list)
    if item_list:
        nationalSalesRanking = aggregate_and_sort_by_province(item_list)
        result = {
            CarModel.Field.carModelName: car_model_Id_dict[item_id],
            "salesList": nationalSalesRanking,
            "month":m,
            "year":y,
        }
        return 1, {}, result, None

    return 0, Error.GET_DATA_FAIL, None, None


def logic_manufacturer_car_trim_list(
        manufacturer_id,
        launch_time_min,
        launch_time_max,
        power_energy_type,
        car_type,
        second_car_type,
        car_price_min,
        car_price_max,
        page_index,
        page_size
):
    """品牌厂商车款列表

    Args:
        manufacturerId (str): 品牌厂商id。
        launchTimeMin (str): 上市时间起始，格式YYYY-MM-DD。
        launchTimeMax (str): 上市时间截止，格式YYYY-MM-DD。
        powerEnergyType (str): 动力/能源类型。
        carType (str): 一级车型类别。
        secondCarType（str）：二级车型类别
        carPriceMin (int): 车型价格下限（元）。
        carPriceMax (int): 车型价格上限（元）。
        pageIndex (int): 页码，从1开始。
        pageSize (int): 每页数量，最大10。

    Returns:
        carModelName (str): 车型名称。
        carTrimId (str): 车款id。
        carTrimName (str): 车款名称。
        launchTime (str): 上市时间。
        carType (str): 车型类别。
        powerEnergyType (str): 动力/能源类型。
        manufacturerGuidePrice (str): 厂商指导价。
        lastMonthSalesVolume (int): 上月销量（辆）。
        carSpecs (dict): 配置参数。

    """
    try:
        manufacturer_id = la_id_to_name_id(manufacturer_id)
    except AssertionError:
        return 0, Error.PARAMS_ERROR, None, None
    # 翻页参数
    page_index = page_index
    page_size = page_size

    query = {
        CarTrim.Field.manufacturerId: manufacturer_id
    }
    if launch_time_min and launch_time_max:
        query.update({
            CarTrim.Field.launchTime: {
                "$gte": launch_time_min,
                "$lte": launch_time_max
            }
        })
    elif launch_time_min:
        query.update({
            CarTrim.Field.launchTime: {"$gte": launch_time_min},
        })
    elif launch_time_max:
        query.update({
            CarTrim.Field.launchTime: {"$lte": launch_time_max},
        })

    if power_energy_type:
        query.update({
            CarTrim.Field.powerEnergyType: power_energy_type,
        })
    if second_car_type:
        second_car_type_list = second_car_type.split(',')
        query.update({
            CarTrim.Field.secondCarType: {"$in": second_car_type_list},
        })
    elif car_type:
        car_type_list = car_type.split(',')

        query.update({
            CarTrim.Field.carType: {"$in": car_type_list},
        })

    if car_price_min and car_price_max:
        query.update({
            'manufacturerGuidePrice.value': {
                '$gte': car_price_min,
                '$lte': car_price_max
            }
        })
    elif car_price_min:
        query.update({
            'manufacturerGuidePrice.value': {"$gte": car_price_min},
        })
    elif car_price_max:
        query.update({
            'manufacturerGuidePrice.value': {"$lte": car_price_max},
        })

    fields = {
        CarTrim.Field.carModelName,
        CarTrim.Field.carTrimName,
        CarTrim.Field.launchTime,
        CarTrim.Field.carType,
        CarTrim.Field.powerEnergyType,
        CarTrim.Field.manufacturerGuidePrice,
        CarTrim.Field.carModelId,
        CarTrim.Field.carSpecs

    }

    sort = [
        (CarTrim.Field.launchTime, -1)
    ]

    car_Trim_list, total = query_mongo(CarTrim, query, fields=fields, sort=sort, page=page_index, size=page_size)

    result_list = []

    # 收集 carModelId
    car_model_ids = set()
    for item in car_Trim_list:
        mid = item.get(CarTrim.Field.carModelId)
        if mid:
            car_model_ids.add(mid)

    # 批量查询 CarModel 数据
    car_model_data_map = {}
    if car_model_ids:
        car_models = CarModel.s_col.find(
            {CarModel.Field._id: {"$in": list(car_model_ids)}},
            {CarModel.Field.nationalHistoricalSalesList}
        )
        for cm in car_models:
            car_model_data_map[cm.get(CarModel.Field._id)] = cm

    for item in car_Trim_list:
        item.pop(CarModel.Field._id, None)

        # 从内存 Map 中获取数据
        car_model_item = car_model_data_map.get(item[CarTrim.Field.carModelId])

        if car_model_item and CarModel.Field.nationalHistoricalSalesList in car_model_item:
            item['MonthSales'] = next(
                (_.get('REG') for _ in car_model_item[CarModel.Field.nationalHistoricalSalesList]
                 if _.get('REG') is not None),  # 包括 REG=0 的情况
                0  # 默认值
            )
        result_list.append(item)

    if result_list:
        result = {
            'dataList': result_list,
            'dataCount': len(result_list),
            'dataPage': page_index,
            'dataTotal': total
        }
        return 1, {}, result, None

    return 0, Error.GET_DATA_FAIL, None, None


def logic_manufacturer_dealer_list(
        manufacturer_id,
        province,
        city,
        district,
        dealer_type,
        annual_turnover_range,
        business_district_type,
        page_index,
        page_size
):
    """品牌厂商经销商列表

    Args:
        manufacturerId (str): 品牌厂商id。
        province (str): 省份。
        city (str): 城市。
        district (str): 区域。
        dealerType (str): 经销类型。
        annualTurnoverMin (int): 年营业额下限（万元）。
        annualTurnoverMax (int): 年营业额上限（万元）。
        businessDistrictType (str): 商圈类型。
        pageIndex (int): 页码，从1开始。
        pageSize (int): 每页数量，最大10。

    Returns:
        storeName (str): 门店名称。
        EnterpriseEntity(str): 企业主体
        EnterpriseEntityId(str): 企业主体ID
        dealerType(str): 经销类型
        Revenue(str): 年营业额
        address(str): 地址
        businessDistrict(str): 所属商圈
        businessType(str): 商圈类型
        monthFootTraffic(int): 商圈客流量
        businessDistrictSurroundingHousePrice():商圈周边房价

    """
    try:
        manufacturer_id = la_id_to_name_id(manufacturer_id)
    except AssertionError:
        return 0, Error.PARAMS_ERROR, None, None

    query = {
        Dealer.Field.manufacturerIdList: {
            "$in": [manufacturer_id]
        }
    }

    if province:
        query.update({
            Dealer.Field.province: province
        })

    if city:
        query.update({
            Dealer.Field.city: city
        })

    if district:
        query.update({
            Dealer.Field.district: district
        })

    if dealer_type:
        query.update({
            Dealer.Field.dealerType: dealer_type
        })

    if annual_turnover_range:
        min_price, max_price = annual_turnover_range
        min_field = f'{Dealer.Field.Revenue}.min'
        max_field = f'{Dealer.Field.Revenue}.max'
        if not min_price:
            new_query = {max_field: {'$lte': max_price}}
        elif not max_price:
            new_query = {min_field: {'$gte': min_price}}
        else:
            new_query = {
                '$or': [
                    # 情况1：价格完全在筛选范围内
                    {
                        min_field: {'$gte': min_price},
                        max_field: {'$lte': max_price}
                    },
                    # 情况2：价格部分在筛选范围内（起始在范围内）
                    {
                        min_field: {'$gte': min_price, '$lte': max_price}
                    },
                    # 情况3：价格部分在筛选范围内（结束在范围内）
                    {
                        max_field: {'$gte': min_price, '$lte': max_price}
                    },
                    # 情况4：价格范围完全包含筛选范围
                    {
                        min_field: {'$lte': min_price},
                        max_field: {'$gte': max_price}
                    }
                ]
            }
        query.update(new_query)

    if business_district_type:
        query.update({
            Dealer.Field.businessType: business_district_type
        })

    fields = {
        Dealer.Field.storeName,
        Dealer.Field.EnterpriseEntity,
        Dealer.Field.EnterpriseEntityId,
        Dealer.Field.dealerType,
        Dealer.Field.Revenue,
        Dealer.Field.address,
        Dealer.Field.businessDistrict,
        Dealer.Field.businessType,
    }
    sort = [
        (CarModel.Field._id, 1)
    ]

    Dealerv_list, total = query_mongo(Dealer, query, fields=fields, sort=sort, page=page_index, size=page_size)

    result_list = []

    # 收集 businessDistrictId
    district_ids = set()
    for item in Dealerv_list:
        did = item.get(Dealer.Field.businessDistrictId)
        if did:
            district_ids.add(did)

    # 批量查询 BusinessDistrict
    district_map = {}
    if district_ids:
        districts = BusinessDistrict.s_col.find(
            {BusinessDistrict.Field._id: {"$in": list(district_ids)}},
            {
                BusinessDistrict.Field.monthFootTraffic,
                BusinessDistrict.Field.businessDistrictSurroundingHousePrice
            }
        )
        for d in districts:
            district_map[d.get(BusinessDistrict.Field._id)] = d

    for item in Dealerv_list:
        did = item.get(Dealer.Field.businessDistrictId)
        if did:
            businessDistrictItem = district_map.get(did)

            if businessDistrictItem and businessDistrictItem.get(BusinessDistrict.Field.monthFootTraffic):
                item[BusinessDistrict.Field.monthFootTraffic] = businessDistrictItem.get(
                    BusinessDistrict.Field.monthFootTraffic)
            if businessDistrictItem and businessDistrictItem.get(
                    BusinessDistrict.Field.businessDistrictSurroundingHousePrice):
                item[BusinessDistrict.Field.businessDistrictSurroundingHousePrice] = businessDistrictItem.get(
                    BusinessDistrict.Field.businessDistrictSurroundingHousePrice)
        result_list.append(item)

    if result_list:
        result = {
            'dataList': result_list,
            'dataCount': len(result_list),
            'dataPage': page_index,
            'dataTotal': total
        }
        return 1, {}, result, None

    return 0, Error.GET_DATA_FAIL, None, None


def logic_manufacturer_business_district_traffic_ranking(manufacturer_id):
    """商圈客流排名

    Args:
        manufacturerId (str): 品牌厂商id。

    Returns:
        dict: 包含商圈排名和类型分布的数据字典。
            rankingList (list of dict): 商圈客流排名列表，按客流量降序排列。
                businessDistrict (str): 商圈名称。
                businessMonthFootTraffic (float): 商圈客流量（月均人次）。
            businessTypeDistribution (list of dict): 商圈类型分布列表。
                type (str): 商圈类型（如汽车城、商场等）。
                count (int): 该类型的门店数量。
                percentage (float): 该类型占总门店数的百分比。
    """
    try:
        manufacturer_id = la_id_to_name_id(manufacturer_id)
    except AssertionError:
        return 0, Error.PARAMS_ERROR, None, None

    query = {}
    # 构造查询条件
    query.update({
        Manufacturer.Field._id: manufacturer_id
    })

    # 查询数据
    fields = [
        Manufacturer.Field.brandStoreList,
    ]

    manufacturer_item = query_mongo_find_one(Manufacturer, query, fields=fields)

    if manufacturer_item:
        Dealer_cursor = Dealer.s_col.find(
            {
                Dealer.Field._id: {'$in': manufacturer_item.get(Manufacturer.Field.brandStoreList)},
            }, {
                Dealer.Field.businessDistrict,
                Dealer.Field.businessDistrictId,
                Dealer.Field.businessType,
                Dealer.Field.businessMonthFootTraffic,
            }).sort(Dealer.Field.businessMonthFootTraffic, -1)

        # 使用字典去重，key为商圈ID或商圈名称（如果ID不可用）
        # 考虑到之前逻辑中商圈信息可能存在重复，这里进行聚合
        district_traffic_map = {}
        result_list = []

        # 统计商圈类型分布
        type_counts = {}
        total_stores = 0

        for item in Dealer_cursor:
            # 必须要有商圈名称
            district_name = item.get(Dealer.Field.businessDistrict)
            if not district_name:
                continue

            if not item.get(Dealer.Field.businessMonthFootTraffic):
                continue

            total_stores += 1

            # 统计类型
            b_type = item.get(Dealer.Field.businessType)
            type_counts[b_type] = type_counts.get(b_type, 0) + 1

            # 使用商圈ID作为唯一标识，如果不存在则使用商圈名称
            unique_key = item.get(Dealer.Field.businessDistrictId)

            if unique_key not in district_traffic_map:
                # 解析客流量
                traffic_raw = item.get(Dealer.Field.businessMonthFootTraffic)

                district_traffic_map[unique_key] = True

                item_data = {
                    "businessDistrict": district_name,
                }

                if traffic_raw:
                    traffic_val = parse_foot_traffic(traffic_raw)
                    item_data["businessMonthFootTraffic"] = int(traffic_val)

                result_list.append(item_data)

        # 计算分布占比
        distribution_list = []
        for type_name, count in type_counts.items():
            distribution_list.append({
                "type": type_name,
                "count": count,
                "percentage": round(count / total_stores * 100, 2) if total_stores > 0 else 0
            })
        # 按数量降序排序
        distribution_list.sort(key=lambda x: x["count"], reverse=True)

        return 1, {}, {"rankingList": result_list, "businessTypeDistribution": distribution_list}, None

    return 0, Error.GET_DATA_FAIL, None, None


def logic_manufacturer_car_type_list(manufacturer_id):
    """
        Args:
            manufacturerId (str): 品牌厂商id。
        Returns:
            powerEnergyTypeLList (list):能源类型列表
            typeDict (dict): 分类路径
    """
    try:
        manufacturer_id = la_id_to_name_id(manufacturer_id)
    except AssertionError:
        return 0, Error.PARAMS_ERROR, None, None

    car_model_id_list = query_mongo_find_one(Manufacturer,{
        Manufacturer.Field._id: manufacturer_id,},{
        Manufacturer.Field.onSaleCarModelIdList
    })

    if car_model_id_list:
        car_model_id_list = car_model_id_list.get(Manufacturer.Field.onSaleCarModelIdList, [])
        
        all_car_trim = CarTrim.s_col.find({
            CarTrim.Field.carModelId: {'$in': car_model_id_list},
        },{
            CarTrim.Field.powerEnergyType,
            CarTrim.Field.carType,
            CarTrim.Field.secondCarType,
        })
        
        power_energy_types = set()
        type_dict = {}

        for trim in all_car_trim:
            # 1. 收集能源类型
            pet = trim.get(CarTrim.Field.powerEnergyType)
            if pet:
                power_energy_types.add(pet)

            # 2. 构建分类路径 {一级分类: [二级分类...]}
            first_type = trim.get(CarTrim.Field.carType)
            second_type = trim.get(CarTrim.Field.secondCarType)

            if first_type:
                if first_type not in type_dict:
                    type_dict[first_type] = set()
                
                if second_type:
                    type_dict[first_type].add(second_type)

        # 转换 set 为 list
        result = {
            "powerEnergyTypeLList": list(power_energy_types),
            "typeDict": {k: list(v) for k, v in type_dict.items()}
        }
        
        return 1, {}, result, None

    return 0, Error.GET_DATA_FAIL, None, None


