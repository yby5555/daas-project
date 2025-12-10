# -*- coding: utf-8 -*-
"""
    ecommerce.py
    ~~~~~~~
    
    电商模块处理逻辑
    
    :author: YangYongKeng
    :copyright: (c) 2025, Tungee
    :date created: 2025-06-11
    :python version: 3.8
"""
import logging
from datetime import datetime

from apps.api_internal import Error
from apps.model.industrial_merchants.daas_enterprise import DaasEnterprise
from apps.third_party.langchao import langchao_api
from apps.utils.common import strQ2B
from apps.utils.id_helper import la_id_to_name_id, name_id_to_la_id


logger = logging.getLogger('default')

# 电商平台映射
PLATFORM_MAP = {
    "天猫商城": "1",
    "苏宁易购": "2",
    "京东商城": "3",
    "淘宝网": "4",
    "国美在线": "5",
    "当当网": "6",
    "亚马逊(中国)": "7",
    "拼多多": "8",
    "唯品会": "9",
    "贝贝网": "10",
    "国网商城": "11",
    "环球捕手": "12",
    "卷皮网": "13",
    "融e购": "14",
    "邮乐购": "15",
    "e城e品": "17",
    "供销e家": "18",
    "乐村淘": "19",
    "速卖通": "20",
    "聚美优品": "21",
    "建行善融": "22",
    "寺库网": "23",
    "汽车之家": "24",
    "顺丰优选": "25",
    "云集": "26",
    "值点商城": "27",
    "考拉海购": "28",
    "兴盛优选": "29",
    "必要商城": "30",
    "有赞": "31",
    "微店": "32",
    "京东到家": "33",
    "小米有品": "34",
    "淘菜菜": "35",
    "千乘优品": "36",
    "酒仙网": "37",
    "12306扶贫商城": "42",
    "蘑菇街": "57",
    "快手小店": "58",
    "华为商城": "59"
}


def logic_get_enterprise_store_details(keyword, keyword_type, stats_month):
    """企业店铺明细

    Args:
        keyword (str): 企业名称/企业id/统一社会信用代码/注册号
        keyword_type (str): name/nameId/socialCreditCode/regNumber
        stats_month (str): 统计月份

    Returns:
        dict: 
        字段 类型 中文名 描述
        name String 企业名称
        socialCreditCode String 统一社会信用代码
        regNumber String 注册号
        legalRepresentative String 企业法人
        address String 企业地址   
        foundTime String 成立日期
        companyShopNum String 店铺数量
        shopList list of dict 店铺列表
        score Float 电商企业评分
        level String 电商企业评级
    """
    # 参数校验
    if not keyword:
        return 0, Error.PARAMS_ERROR, None, None
    
    # 验证查询参数
    try:
        assert keyword_type in [
            'name',
            'nameId',
            'socialCreditCode',
            'regNumber',
        ]
    except AssertionError:
        return 0, Error.PARAMS_ERROR, None, None

    try:
        stats_month = datetime.strptime(stats_month, '%Y%m').strftime('%Y-%m-%d')
    except:
        return 0, Error.PARAMS_ERROR, None, None
    
    # nameId转换
    try:
        if keyword_type == 'nameId':
            keyword = la_id_to_name_id(keyword)
            keyword_type = DaasEnterprise.Field._id
    except:
        return 0, Error.PARAMS_ERROR, None, None

    # 名称中文括号转换成英文括号
    if keyword_type == 'name':
        keyword = strQ2B(keyword)

    result = {}

    # 查询企业库
    enterprise_doc = DaasEnterprise.s_col.find_one(
        {keyword_type: keyword},
        [
            DaasEnterprise.Field._id,
            DaasEnterprise.Field.name,
            DaasEnterprise.Field.socialCreditCode,
            DaasEnterprise.Field.regNumber,
            DaasEnterprise.Field.legalRepresentative,
            DaasEnterprise.Field.address,
            DaasEnterprise.Field.foundTime,
        ]
    )
    if not enterprise_doc:
        return 0, Error.GET_DATA_FAIL, None, None
    if not enterprise_doc.get(DaasEnterprise.Field.socialCreditCode) or not enterprise_doc.get(DaasEnterprise.Field.name):
        return 0, Error.GET_DATA_FAIL, None, None
    
    enterprise_doc['nameId'] = name_id_to_la_id(enterprise_doc.pop(DaasEnterprise.Field._id))
    result.update(enterprise_doc)

    # 查询电商库
    enterprise_store_details = langchao_api.get_enterprise_store_details(
        company_name="",
        credit_code=enterprise_doc[DaasEnterprise.Field.socialCreditCode], 
        data_month=stats_month
    )
    logger.info(enterprise_store_details)

    # 结果处理
    if enterprise_store_details.get('data') and enterprise_store_details['data'].get('shopList', []):
        data = enterprise_store_details['data']
        data['shopList'] = [
            {
                'statsMonth': datetime.strptime(item['dataMonth'], '%Y-%m-%d').strftime('%Y%m'),
                'platform': item.get('platform'),
                'shopId': item.get('shopId'),
                'shopName': item.get('shopName')
            } 
            for item in data['shopList']
        ]
            
        result.update(enterprise_store_details['data'])

        # 如果有店铺数据，才请求电商企业评分接口
        ecommerce_enterprise_score = langchao_api.get_ecommerce_enterprise_score(
            company_name=enterprise_doc[DaasEnterprise.Field.name].replace("(", "（").replace(")", "）"),
            credit_code=enterprise_doc[DaasEnterprise.Field.socialCreditCode]
        )
        logger.info(ecommerce_enterprise_score)
        
        if ecommerce_enterprise_score.get('data'):
            result.update(ecommerce_enterprise_score['data'])
    
    else:
        return 0, Error.GET_DATA_FAIL, None, None

    if result:
        req_info = {
            k: enterprise_doc[k] for k in [
                'nameId',
                DaasEnterprise.Field.name,
                DaasEnterprise.Field.socialCreditCode,
                DaasEnterprise.Field.regNumber,
            ]
        }
        return 1, {}, result, req_info
    else:
        return 0, Error.GET_DATA_FAIL, None, None
    

def logic_get_enterprise_monthly_sales(keyword, keyword_type, stats_month):
    """企业月销售情况

    Args:
        keyword (str): 企业名称/企业id/统一社会信用代码/注册号
        keyword_type (str): name/nameId/socialCreditCode/regNumber
        stats_month (str): 统计月份
    """
    # 参数校验
    if not keyword:
        return 0, Error.PARAMS_ERROR, None, None

    # 验证查询参数
    try:
        assert keyword_type in [
            'name',
            'nameId',
            'socialCreditCode',
            'regNumber',
        ]
    except AssertionError:
        return 0, Error.PARAMS_ERROR, None, None

    try:
        stats_month = datetime.strptime(stats_month, '%Y%m').strftime('%Y-%m-%d')
    except:
        return 0, Error.PARAMS_ERROR, None, None
    
    # nameId转换
    try:
        if keyword_type == 'nameId':
            keyword = la_id_to_name_id(keyword)
            keyword_type = DaasEnterprise.Field._id
    except:
        return 0, Error.PARAMS_ERROR, None, None

    # 名称中文括号转换成英文括号
    if keyword_type == 'name':
        keyword = strQ2B(keyword)

    # 查询企业库
    enterprise_doc = DaasEnterprise.s_col.find_one(
        {keyword_type: keyword},
        [
            DaasEnterprise.Field._id,
            DaasEnterprise.Field.name,
            DaasEnterprise.Field.socialCreditCode,
            DaasEnterprise.Field.regNumber,
        ]
    )
    if not enterprise_doc:
        return 0, Error.PARAMS_ERROR, None, None
    if not enterprise_doc.get(DaasEnterprise.Field.socialCreditCode):
        return 0, Error.GET_DATA_FAIL, None, None
    
    enterprise_doc['nameId'] = name_id_to_la_id(enterprise_doc.pop(DaasEnterprise.Field._id))
    
    # 查询电商库
    enterprise_monthly_sales = langchao_api.get_enterprise_monthly_sales(
        company_name="",
        credit_code=enterprise_doc[DaasEnterprise.Field.socialCreditCode], 
        data_month=stats_month
    )
    logger.info(enterprise_monthly_sales)

    if enterprise_monthly_sales.get('data') is None:
        return 0, Error.GET_DATA_FAIL, None, None
    
    # 结果处理
    # 字段转换映射
    field_conversion_mapping = {
        'dataMonth': 'statsMonth',  # "dataMonth":"2025-01-01"，转为："statisticalMonth":"202501"
        'companyName': 'name',
        'creditcode': 'socialCreditCode',
        'companySalesVolume': 'salesVolumeSumMth',
        'companySalesAmount': 'salesAmountSumMth',
        'companySalesVolumeYoy': 'salesVolumeSumMthYoy',
        'companySalesAmountYoy': 'salesAmountSumMthYoy', 
    }
    result = {}
    for key, value in enterprise_monthly_sales['data'].items():
        if key == 'dataMonth':
            value = datetime.strptime(value, '%Y-%m-%d').strftime('%Y%m')
        if key in ['companySalesVolumeYoy', 'companySalesAmountYoy']:
            if value:
                value = value + '%'

        # 字段转换
        field = field_conversion_mapping.get(key) or key
        result[field] = value

    if result:
        req_info = {**enterprise_doc}
        return 1, {}, result, req_info
    else:
        return 0, Error.GET_DATA_FAIL, None, None
    

def logic_get_enterprise_cumulative_sales(keyword, keyword_type, stats_month):
    """企业累计销售情况

    Args:
        keyword (str): 企业名称/企业id/统一社会信用代码/注册号
        keyword_type (str): name/nameId/socialCreditCode/regNumber
        stats_month (str): 统计月份
    """
    # 参数校验
    if not keyword:
        return 0, Error.PARAMS_ERROR, None, None
    
    # 验证查询参数
    try:
        assert keyword_type in [
            'name',
            'nameId',
            'socialCreditCode',
            'regNumber',
        ]
    except AssertionError:
        return 0, Error.PARAMS_ERROR, None, None
    
    try:
        stats_month = datetime.strptime(stats_month, '%Y%m').strftime('%Y-%m-%d')
    except:
        return 0, Error.PARAMS_ERROR, None, None
    
    # nameId转换
    try:
        if keyword_type == 'nameId':
            keyword = la_id_to_name_id(keyword)
            keyword_type = DaasEnterprise.Field._id
    except:
        return 0, Error.PARAMS_ERROR, None, None

    # 名称中文括号转换成英文括号
    if keyword_type == 'name':
        keyword = strQ2B(keyword)

    # 查询企业库
    enterprise_doc = DaasEnterprise.s_col.find_one(
        {keyword_type: keyword},
        [
            DaasEnterprise.Field._id,
            DaasEnterprise.Field.name,
            DaasEnterprise.Field.socialCreditCode,
            DaasEnterprise.Field.regNumber,
        ]
    )
    if not enterprise_doc:
        return 0, Error.GET_DATA_FAIL, None, None
    if not enterprise_doc.get(DaasEnterprise.Field.socialCreditCode):
        return 0, Error.GET_DATA_FAIL, None, None
    
    enterprise_doc['nameId'] = name_id_to_la_id(enterprise_doc.pop(DaasEnterprise.Field._id))
    
    # 查询电商库
    enterprise_cumulative_sales = langchao_api.get_enterprise_cumulative_sales(
        company_name="",
        credit_code=enterprise_doc[DaasEnterprise.Field.socialCreditCode], 
        data_month=stats_month
    )
    logger.info(enterprise_cumulative_sales)
    if enterprise_cumulative_sales.get('data') is None:
        return 0, Error.GET_DATA_FAIL, None, None

    # 结果处理
    # 字段转换映射
    field_conversion_mapping = {
        'dataMonth': 'statsMonth',  # "dataMonth":"2025-01-01"，转为："statisticalMonth":"202501"
        'companyName': 'name',
        'creditcode': 'socialCreditCode',
        'companySalesVolumeSum': 'salesVolumeSumYear',
        'companySalesAmountSum': 'salesAmountSumYear',
        'companySalesVolumeSumYoy': 'salesVolumeSumYearYoy',
        'companySalesAmountSumYoy': 'salesAmountSumYearYoy', 
        'companySalesVolumeSum6': 'salesVolumeSum6',
        'companySalesAmountSum6': 'salesAmountSum6',
        'companySalesVolumeSum12': 'salesVolumeSum12',
        'companySalesAmountSum12': 'salesAmountSum12',
    }
    result = {}
    for key, value in enterprise_cumulative_sales['data'].items():
        if key == 'dataMonth':
            value = datetime.strptime(value, '%Y-%m-%d').strftime('%Y%m')
        if key in ['companySalesVolumeSumYoy', 'companySalesAmountSumYoy']:
            if value:
                value = value + '%'

        # 字段转换
        field = field_conversion_mapping.get(key) or key
        result[field] = value

    if result:
        req_info = {**enterprise_doc}
        return 1, {}, result, req_info
    else:
        return 0, Error.GET_DATA_FAIL, None, None


def logic_get_store_basic_info(platform, shop_id, shop_name, stats_month):
    """店铺基础信息

    Args:
        platform (str): 电商平台
        shop_id (str): 店铺ID
        stats_month (str): 统计月份
    """
    # 参数校验
    # 平台和月份必传（月份实际不用必传）
    if not platform or not stats_month:
        return 0, Error.PARAMS_ERROR, None, None
    
    # 店铺ID和店铺名称二选一必传
    if not shop_id and not shop_name:
        return 0, Error.PARAMS_ERROR, None, None

    try:
        stats_month = datetime.strptime(stats_month, '%Y%m').strftime('%Y-%m-%d')
    except:
        return 0, Error.PARAMS_ERROR, None, None
    
    try:
        platform_id = PLATFORM_MAP[platform]
    except:
        return 0, Error.PARAMS_ERROR, None, None
    
    # 查询电商库
    store_basic_info = langchao_api.get_store_basic_info(platform_id, shop_id, shop_name, stats_month)
    logger.info(store_basic_info)
    if store_basic_info.get('data') is None:
        return 0, Error.GET_DATA_FAIL, None, None

    # 结果处理
    result = {}
    req_info = {}
    for key, value in store_basic_info['data'].items():
        if key in ['platformId']:
            continue

        if key == 'dataMonth':
            result['statsMonth'] = datetime.strptime(value, '%Y-%m-%d').strftime('%Y%m')
            continue

        if key in ['shopId', 'shopName']:
            req_info[key] = value

        result[key] = value

    if result:
        return 1, {}, result, req_info
    else:
        return 0, Error.GET_DATA_FAIL, None, None


def logic_get_store_monthly_sales(platform, shop_id, stats_month):
    """店铺月销售情况

    Args:
        platform (str): 电商平台
        shop_id (str): 店铺ID
        stats_month (str): 统计月份
    """
    # 参数校验
    if not platform or not shop_id or not stats_month:
        return 0, Error.PARAMS_ERROR, None, None

    try:
        stats_month = datetime.strptime(stats_month, '%Y%m').strftime('%Y-%m-%d')
    except:
        return 0, Error.PARAMS_ERROR, None, None
    
    try:
        platform_id = PLATFORM_MAP[platform]
    except:
        return 0, Error.PARAMS_ERROR, None, None
    
    # 查询电商库
    store_monthly_sales = langchao_api.get_store_monthly_sales(platform_id, shop_id, stats_month)
    logger.info(store_monthly_sales)
    if store_monthly_sales.get('data') is None:
        return 0, Error.GET_DATA_FAIL, None, None

    # 字段转换映射
    field_conversion_mapping = {
        'dataMonth': 'statsMonth',  # "dataMonth":"2025-01-01"，转为："statisticalMonth":"202501"
        'shopSalesVolume': 'shopSalesVolumeSumMth',
        'shopSalesAmount': 'shopSalesAmountSumMth',
        'shopSalesVolumeYoy': 'shopSalesVolumeSumMthYoy',
        'shopSalesAmountYoy': 'shopSalesAmountSumMthYoy', 
    }
    result = {}
    req_info = {}
    for key, value in store_monthly_sales['data'].items():
        if key == 'dataMonth':
            value = datetime.strptime(value, '%Y-%m-%d').strftime('%Y%m')
        if key in ['shopSalesVolumeYoy', 'shopSalesAmountYoy']:
            if value:
                value = value + '%'

        # 字段转换
        field = field_conversion_mapping.get(key) or key
        result[field] = value

        if key in ['shopId', 'shopName']:
            req_info[key] = value

    result.pop('platformId', None)

    if result:
        return 1, {}, result, req_info
    else:
        return 0, Error.GET_DATA_FAIL, None, None


def logic_get_store_cumulative_sales(platform, shop_id, stats_month):
    """店铺累计销售情况

    Args:
        platform (str): 电商平台
        shop_id (str): 店铺ID
        stats_month (str): 统计月份
    """
    # 参数校验
    if not platform or not shop_id or not stats_month:
        return 0, Error.PARAMS_ERROR, None, None

    try:
        stats_month = datetime.strptime(stats_month, '%Y%m').strftime('%Y-%m-%d')
    except (AssertionError, TypeError):
        return 0, Error.PARAMS_ERROR, None, None
    
    try:
        platform_id = PLATFORM_MAP[platform]
    except:
        return 0, Error.PARAMS_ERROR, None, None
    
    # 查询电商库
    store_cumulative_sales = langchao_api.get_store_cumulative_sales(platform_id, shop_id, stats_month)
    logger.info(store_cumulative_sales)
    if store_cumulative_sales.get('data') is None:
        return 0, Error.GET_DATA_FAIL, None, None

    # 字段转换映射
    field_conversion_mapping = {
        'dataMonth': 'statsMonth',  # "dataMonth":"2025-01-01"，转为："statisticalMonth":"202501"
        'shopSalesVolumeSum': 'shopSalesVolumeSumYear',
        'shopSalesAmountSum': 'shopSalesAmountSumYear',
        'shopSalesVolumeSumYoy': 'shopSalesVolumeSumYearYoy',
        'shopSalesAmountSumYoy': 'shopSalesAmountSumYearYoy', 
    }
    result = {}
    req_info = {}
    for key, value in store_cumulative_sales['data'].items():
        if key == 'dataMonth':
            value = datetime.strptime(value, '%Y-%m-%d').strftime('%Y%m')
        if key in ['shopSalesVolumeSumYoy', 'shopSalesAmountSumYoy']:
            if value:
                value = value + '%'

        # 字段转换
        field = field_conversion_mapping.get(key) or key
        result[field] = value

        if key in ['shopId', 'shopName']:
            req_info[key] = value

    result.pop('platformId', None)

    if result:
        return 1, {}, result, req_info
    else:
        return 0, Error.GET_DATA_FAIL, None, None


def logic_get_ecommerce_store_reviews(platform, shop_id, stats_month):
    """店铺评价信息

    Args:
        platform (str): 电商平台
        shop_id (str): 店铺ID
        stats_month (str): 统计月份
    """
    # 参数校验
    if not platform or not shop_id or not stats_month:
        return 0, Error.PARAMS_ERROR, None, None

    try:
        stats_month = datetime.strptime(stats_month, '%Y%m').strftime('%Y-%m-%d')
    except (AssertionError, TypeError):
        return 0, Error.PARAMS_ERROR, None, None
    
    try:
        platform_id = PLATFORM_MAP[platform]
    except:
        return 0, Error.PARAMS_ERROR, None, None
    
    # 查询电商库
    ecommerce_store_reviews = langchao_api.get_ecommerce_store_reviews(platform_id, shop_id, stats_month)
    logger.info(ecommerce_store_reviews)
    if ecommerce_store_reviews.get('data') is None:
        return 0, Error.GET_DATA_FAIL, None, None

    # 字段转换映射
    field_conversion_mapping = {
        'dataMonth': 'statsMonth',  # "dataMonth":"2025-01-01"，转为："statisticalMonth":"202501"
        'companyName': 'name',
        'itemdescRank': 'itemdescScoreRank',
        'serviceRank': 'serviceScoreRank',
        'deliveryRank': 'deliveryScoreRank',
    }
    result = {}
    req_info = {}
    for key, value in ecommerce_store_reviews['data'].items():
        # 字段转换
        field = field_conversion_mapping.get(key) or key
        result[field] = value

        if key in ['shopId', 'shopName']:
            req_info[key] = value

    result.pop('platformId', None)

    if result:
        return 1, {}, result, req_info
    else:
        return 0, Error.GET_DATA_FAIL, None, None


def logic_get_store_top50_items(platform, shop_id, stats_month):
    """店铺TOP50热销商品

    Args:
        platform (str): 电商平台
        shop_id (str): 店铺ID
        stats_month (str): 统计月份
    """
    # 参数校验
    if not platform or not shop_id or not stats_month:
        return 0, Error.PARAMS_ERROR, None, None

    try:
        stats_month = datetime.strptime(stats_month, '%Y%m').strftime('%Y-%m-%d')
    except:
        return 0, Error.PARAMS_ERROR, None, None
    
    try:
        platform_id = PLATFORM_MAP[platform]
    except:
        return 0, Error.PARAMS_ERROR, None, None

    # 查询电商库
    store_top50_items = langchao_api.get_store_top50_items(platform_id, shop_id, stats_month)
    logger.info(store_top50_items)
    if store_top50_items.get('data') is None:
        return 0, Error.GET_DATA_FAIL, None, None

    # 字段转换映射
    field_conversion_mapping = {
        'dataMonth': 'statsMonth',  # "dataMonth":"2025-01-01"，转为："statisticalMonth":"202501"
        'companyName': 'name',
        'zmxyCinfoList': 'top50ItemList',
    }
    item_field_conversion_mapping = {
        'statCateNameLv1': 'statCateClass1',
        'statCateNameLv2': 'statCateClass2',
        'statCateNameLv3': 'statCateClass3',
        'rk': 'rank',
    }
    result = {}
    req_info = {}
    for key, value in store_top50_items['data'].items():
        if key == "zmxyCinfoList":
            new_value = []
            for item in value:
                new_item = {}
                for k, v in item.items():
                    # 字段转换
                    field = item_field_conversion_mapping.get(k) or k
                    new_item[field] = v
                new_value.append(new_item)
            value = new_value

        # 字段转换
        field = field_conversion_mapping.get(key) or key
        result[field] = value

        if key in ['shopId', 'shopName']:
            req_info[key] = value

    result.pop('platformId', None)
    result.pop('shopAreaCode', None)

    if result:
        return 1, {}, result, req_info
    else:
        return 0, Error.GET_DATA_FAIL, None, None


def logic_get_store_sales_brand(platform, shop_id, stats_month):
    """店铺品牌信息

    Args:
        platform (str): 电商平台
        shop_id (str): 店铺ID
        stats_month (str): 统计月份
    """
    # 参数校验
    if not platform or not shop_id or not stats_month:
        return 0, Error.PARAMS_ERROR, None, None

    try:
        stats_month = datetime.strptime(stats_month, '%Y%m').strftime('%Y-%m-%d')
    except:
        return 0, Error.PARAMS_ERROR, None, None
    
    try:
        platform_id = PLATFORM_MAP[platform]
    except:
        return 0, Error.PARAMS_ERROR, None, None
    
    # 查询电商库
    store_sales_brand = langchao_api.get_store_sales_brand(platform_id, shop_id, stats_month)
    logger.info(store_sales_brand)
    if store_sales_brand.get('data') is None:
        return 0, Error.GET_DATA_FAIL, None, None

    # 字段转换映射
    field_conversion_mapping = {
        'dataMonth': 'statsMonth',  # "dataMonth":"2025-01-01"，转为："statisticalMonth":"202501"
        'companyName': 'name',
        'brandSalesList': 'brandList',
    }
    item_field_conversion_mapping = {
        'brandNameStd': 'brandName',
        'salesVolume': 'salesVolumeMth',
        'salesAmount': 'salesAmountMth',
    }
    result = {}
    req_info = {}
    for key, value in store_sales_brand['data'].items():
        if key == "brandSalesList":
            new_value = []
            for item in value:
                new_item = {}
                for k, v in item.items():
                    # 字段转换
                    field = item_field_conversion_mapping.get(k) or k
                    new_item[field] = v
                new_value.append(new_item)
            value = new_value

        # 字段转换
        field = field_conversion_mapping.get(key) or key
        result[field] = value

        if key in ['shopId', 'shopName']:
            req_info[key] = value

    result.pop('platformId', None)
    result.pop('shopAreaCode', None)

    if result:
        return 1, {}, result, req_info
    else:
        return 0, Error.GET_DATA_FAIL, None, None
