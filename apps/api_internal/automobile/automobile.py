# -*- coding: utf-8 -*-
"""
    automobile.py
    ~~~~~~~



    :author: YBY
    :copyright: (c) 2025, Tungee
    :date created: 2025-01-23
    :python version: 3.8
"""
from http import HTTPStatus

from flask import Blueprint, request

from apps.extensions.flask import jsonify
from apps.logic.api_limit import limiter
from apps.logic.automobile.automobile import (
    logic_manufacturer_search,
    logic_manufacturer_details,
    logic_manufacturer_business_layout,
    logic_manufacturer_car_model_launch_trend,
    logic_manufacturer_car_type_price_distribution,
    logic_manufacturer_on_sale_car_model_list,
    logic_manufacturer_car_type_list,
    logic_manufacturer_intra_brand_sales_ranking,
    logic_manufacturer_national_sales_ranking,
    logic_manufacturer_dealer_list,
    logic_manufacturer_business_district_traffic_ranking,
    logic_manufacturer_car_trim_list
)

from apps.logic.permission import sign_auth
from apps.utils.common import validate_pagination_params

api = Blueprint('automobile_api', __name__, url_prefix='/automobile_api')


@api.route('/manufacturer/search', methods=['POST'])
@sign_auth
@validate_pagination_params
@limiter.limit("50 per second")
def manufacturer_search():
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
    code, error, result, req_info = logic_manufacturer_search(request.form)

    if code != 1:
        return jsonify(stat=0, **error), HTTPStatus.BAD_REQUEST
    return jsonify(stat=1, data=result), HTTPStatus.OK


@api.route('/manufacturer/details', methods=["GET"])
@sign_auth
@limiter.limit("50 per second")
def manufacturer_details():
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
    manufacturer_id = request.args.get('manufacturerId')
    code, error, result, req_info = logic_manufacturer_details(manufacturer_id)
    if code != 1:
        return jsonify(stat=0, **error), HTTPStatus.BAD_REQUEST
    return jsonify(stat=1, data=result), HTTPStatus.OK


@api.route('/manufacturer/business_layout', methods=["GET"])
@sign_auth
@limiter.limit("50 per second")
def manufacturer_business_layout():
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
    manufacturer_id = request.args.get('manufacturerId')
    province = request.args.get('province', default='')
    code, error, result, req_info = logic_manufacturer_business_layout(manufacturer_id, province)
    if code != 1:
        return jsonify(stat=0, **error), HTTPStatus.BAD_REQUEST
    return jsonify(stat=1, data=result), HTTPStatus.OK


@api.route('/manufacturer/business_district_traffic_ranking', methods=["GET"])
@sign_auth
@limiter.limit("50 per second")
def manufacturer_business_district_traffic_ranking():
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
    manufacturer_id = request.args.get('manufacturerId')

    code, error, result, req_info = logic_manufacturer_business_district_traffic_ranking(manufacturer_id)
    if code != 1:
        return jsonify(stat=0, **error), HTTPStatus.BAD_REQUEST
    return jsonify(stat=1, data=result), HTTPStatus.OK


@api.route('/manufacturer/car_model_launch_trend', methods=["GET"])
@sign_auth
@limiter.limit("50 per second")
def manufacturer_car_model_launch_trend():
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
    manufacturer_id = request.args.get('manufacturerId')

    code, error, result, req_info = logic_manufacturer_car_model_launch_trend(manufacturer_id)
    if code != 1:
        return jsonify(stat=0, **error), HTTPStatus.BAD_REQUEST
    return jsonify(stat=1, data=result), HTTPStatus.OK


@api.route('/manufacturer/car_type_price_distribution', methods=["GET"])
@sign_auth
@limiter.limit("50 per second")
def manufacturer_car_type_price_distribution():
    """品牌厂商车型类别价格分布

    Args:
        manufacturerId (str): 品牌厂商id。
        level (str): 级别。

    Returns:
        carTypePriceDistribution (list of dict): 车型类别价格分布。
            priceRange (str): 价格区间。
            count (int): 数量。

    """
    manufacturer_id = request.args.get('manufacturerId', default='')
    level = request.args.get('level', default='')
    code, error, result, req_info = logic_manufacturer_car_type_price_distribution(manufacturer_id, level)
    if code != 1:
        return jsonify(stat=0, **error), HTTPStatus.BAD_REQUEST
    return jsonify(stat=1, data=result), HTTPStatus.OK


@api.route('/manufacturer/on_sale_car_model_list', methods=["GET"])
@sign_auth
@limiter.limit("50 per second")
def manufacturer_on_sale_car_model_list():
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
        _id:车型id

    """
    manufacturer_id = request.args.get('manufacturerId')
    page_index = request.args.get('pageIndex', type=int, default=1)
    page_size = request.args.get('pageSize', type=int, default=10)

    code, error, result, req_info = logic_manufacturer_on_sale_car_model_list(manufacturer_id, page_index, page_size)
    if code != 1:
        return jsonify(stat=0, **error), HTTPStatus.BAD_REQUEST
    return jsonify(stat=1, data=result), HTTPStatus.OK


@api.route('/manufacturer/intra_brand_sales_ranking', methods=["GET"])
@sign_auth
@limiter.limit("50 per second")
def manufacturer_intra_brand_sales_ranking():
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
    manufacturer_id = request.args.get('manufacturerId')
    carId = request.args.get('carId')

    code, error, result, req_info = logic_manufacturer_intra_brand_sales_ranking(manufacturer_id,
                                                                                 carId)
    if code != 1:
        return jsonify(stat=0, **error), HTTPStatus.BAD_REQUEST
    return jsonify(stat=1, data=result), HTTPStatus.OK


@api.route('/manufacturer/national_sales_ranking', methods=["GET"])
@sign_auth
@limiter.limit("50 per second")
def manufacturer_national_sales_ranking():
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
    manufacturer_id = request.args.get('manufacturerId')
    year = request.args.get('year')
    month = request.args.get('month')
    carId = request.args.get('carId')

    code, error, result, req_info = logic_manufacturer_national_sales_ranking(manufacturer_id,
                                                                              year,
                                                                              month,
                                                                              carId)
    if code != 1:
        return jsonify(stat=0, **error), HTTPStatus.BAD_REQUEST
    return jsonify(stat=1, data=result), HTTPStatus.OK


@api.route('/manufacturer/car_trim_list', methods=["GET"])
@sign_auth
@limiter.limit("50 per second")
def manufacturer_car_trim_list():
    """品牌厂商车款列表

    Args:
        manufacturerId (str): 品牌厂商id。
        launchTimeMin (str): 上市时间起始，格式YYYY-MM-DD。
        launchTimeMax (str): 上市时间截止，格式YYYY-MM-DD。
        powerEnergyType (str): 动力/能源类型。
        carType (list): 一级车型类别。
        secondCarType（list）：二级车型类别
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
    manufacturer_id = request.args.get('manufacturerId')
    launch_time_min = request.args.get('launchTimeMin')
    launch_time_max = request.args.get('launchTimeMax')
    power_energy_type = request.args.get('powerEnergyType')
    car_type = request.args.getlist('carType')
    second_car_type = request.args.getlist('secondCarType')
    car_price_min = request.args.get('carPriceMin', type=int)
    car_price_max = request.args.get('carPriceMax', type=int)
    page_index = request.args.get('pageIndex', type=int, default=1)
    page_size = request.args.get('pageSize', type=int, default=10)

    code, error, result, req_info = logic_manufacturer_car_trim_list(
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
    )
    if code != 1:
        return jsonify(stat=0, **error), HTTPStatus.BAD_REQUEST
    return jsonify(stat=1, data=result), HTTPStatus.OK


@api.route('/manufacturer/dealer_list', methods=["GET"])
@sign_auth
@limiter.limit("50 per second")
def manufacturer_dealer_list():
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
    manufacturer_id = request.args.get('manufacturerId')
    province = request.args.get('province')
    city = request.args.get('city')
    district = request.args.get('district')
    dealer_type = request.args.get('dealerType')
    annual_turnover_range = request.args.get('annual_turnover_range')
    business_district_type = request.args.get('businessDistrictType')
    page_index = request.args.get('pageIndex', type=int, default=1)
    page_size = request.args.get('pageSize', type=int, default=10)

    code, error, result, req_info = logic_manufacturer_dealer_list(
        manufacturer_id,
        province,
        city,
        district,
        dealer_type,
        annual_turnover_range,
        business_district_type,
        page_index,
        page_size
    )
    if code != 1:
        return jsonify(stat=0, **error), HTTPStatus.BAD_REQUEST
    return jsonify(stat=1, data=result), HTTPStatus.OK


@api.route('/manufacturer/car_type_list', methods=["GET"])
@sign_auth
@limiter.limit("50 per second")
def manufacturer_car_type_list():
    """
        Args:
            manufacturerId (str): 品牌厂商id。
        Returns:
            powerEnergyTypeLList (list):能源类型列表
            typeDict (dict): 分类路径
    """
    manufacturer_id = request.args.get('manufacturerId')

    code, error, result, req_info = logic_manufacturer_car_type_list(manufacturer_id)
    if code != 1:
        return jsonify(stat=0, **error), HTTPStatus.BAD_REQUEST
    return jsonify(stat=1, data=result), HTTPStatus.OK

