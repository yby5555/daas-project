# -*- coding: utf-8 -*-
"""
    ecommerce.py
    ~~~~~~~
    
    商品模块处理逻辑
    
    :author: YangYongKeng
    :copyright: (c) 2025, Tungee
    :date created: 2025-07-09
    :python version: 3.8
"""
import logging
from datetime import datetime
import re

from apps.api_internal import ES_MAX_PAGE_SIZE, MAX_PAGE, MAX_PAGE_SIZE, Error
from apps.utils.common import query_mongo_paginate
from apps.model.new_retail.commodity import Commodity
from apps.utils.id_helper import la_id_to_name_id, name_id_to_la_id


logger = logging.getLogger('default')

TUNGEE_STATIC_URL = "https://tungee-static.oss-cn-shenzhen.aliyuncs.com/"


def logic_commodity_search(search_keyword, keyword_type, query_field, page_index, page_size):
    """商品列表搜索

    Args:
        query_field (dict): 查询字段
        page_index (int): _description_
        page_size (int): _description_
    """
    # 验证查询参数
    try:
        assert page_index > 0 and page_size <= ES_MAX_PAGE_SIZE
        assert keyword_type in [
            'unified',
            'commodityName',
            'commodityCode'
        ]
    except AssertionError:
        return 0, Error.PARAMS_ERROR, None

    must_list = []
    should_list = []

    # 综合搜索
    if search_keyword:
        if keyword_type == 'commodityName':
            # 商品名称
            must_list.append({
                'match_phrase': {
                    Commodity.Field.commodityName: {
                        "query": search_keyword,
                        "slop": 5
                    }
                }
            })
        elif keyword_type == 'commodityCode':
            # 商品条码
            must_list.append({
                'match_phrase': {
                    Commodity.Field.commodityCode: search_keyword
                }
            })
        else:
            # 综合搜索
            should_list.extend([
                {
                    'match_phrase': {
                        Commodity.Field.commodityName: {
                            "query": search_keyword,
                            "slop": 5
                        }
                    }
                },
                {
                    'match_phrase': {
                        Commodity.Field.commodityCode: search_keyword
                    }
                }
            ])
    
    # 商品名称
    if query_field.get(Commodity.Field.commodityName):
        must_list.append({
            'match_phrase': {
                Commodity.Field.commodityName: {
                    "query": query_field[Commodity.Field.commodityName],
                    "slop": 5
                }
            }
        })

    
    # 商品条码
    if query_field.get(Commodity.Field.commodityCode):
        must_list.append({
            'match_phrase': {
                Commodity.Field.commodityCode: query_field[Commodity.Field.commodityCode]
            }
        })

    # 商品分类多级查询
    nested_must_list = []
    if query_field.get(Commodity.Field.commodityGPCPathList):
        for key, value in zip(
            [
                'GPCFirstClassName',
                'GPCSecondClassName',
                'GPCThirdClassName',
                'GPCFourthClassName',
            ],
            query_field[Commodity.Field.commodityGPCPathList]
        ):
            nested_must_list.append({
                'term': {F'commodityGPCPathList.{key}': value}
            })

    for code_field in [
        'GPCFirstClassCode',
        'GPCSecondClassCode',
        'GPCThirdClassCode',
        'GPCFourthClassCode'
    ]:
        if query_field.get(code_field):
            nested_must_list.append({
                'term': {F'commodityGPCPathList.{code_field}': query_field[code_field]}
            })
    
    if nested_must_list:
        must_list.append({
            'nested': {
                'path': 'commodityGPCPathList',
                'query': {
                    'bool': {
                        'must': nested_must_list
                    }
                }
            }
        })
    
    # 企业名称
    if query_field.get(Commodity.Field.commodityManufacturer):
        must_list.append({
            'match_phrase': {
                Commodity.Field.commodityManufacturer + '.short': query_field[Commodity.Field.commodityManufacturer]
            }
        })

    # 品牌名称
    if query_field.get(Commodity.Field.commodityBrand):
        must_list.append({
            'match_phrase': {
                Commodity.Field.commodityBrand: query_field[Commodity.Field.commodityBrand]
            }
        })

    # 原产国
    if query_field.get(Commodity.Field.commodityOriginCountry):
        must_list.append({
            'term': {
                Commodity.Field.commodityOriginCountry: query_field[Commodity.Field.commodityOriginCountry]
            }
        })
    
    # 上架日期
    if query_field.get(Commodity.Field.commodityCompanyListedDate):
        date_start, date_end = query_field[Commodity.Field.commodityCompanyListedDate]
        try:
            if date_start:
                assert re.match(r'^\d{4}-\d{2}-\d{2}$', date_start) and datetime.strptime(date_start, '%Y-%m-%d')
            if date_end:
                assert re.match(r'^\d{4}-\d{2}-\d{2}$', date_end) and datetime.strptime(date_end, '%Y-%m-%d')
        except:
            return 0, Error.PARAMS_ERROR, None
        date_range = {}
        if date_start:
            date_range['gte'] = date_start
        if date_end:
            date_range['lte'] = date_end
        if date_range:
            must_list.append({
                'range': {
                    Commodity.Field.commodityCompanyListedDate: date_range
                }
            })

    # 额外条件
    must_list.append({
        'range': {
            Commodity.Field.commodityCompanyListedDate: {
                'lte': datetime.now().strftime('%Y-%m-%d')
            }
        }
    })

    # 查询条件
    query = {
        "bool": {
            "must": must_list,
            "should": should_list
        }
    }
    logger.info(query)

    # 导出字段
    fields = [
        Commodity.Field.commodityName,
        Commodity.Field.commodityGPCPathList,
        Commodity.Field.commodityManufacturer,
        Commodity.Field.nameId,
        Commodity.Field.commodityBrand,
        Commodity.Field.commodityCode,
        Commodity.Field.commodityCompanyListedDate,
        Commodity.Field.commodityOriginCountry,
        Commodity.Field.commodityImage,
        Commodity.Field.commodityImageLink,
        Commodity.Field.commodityProductClassification,
    ]

    # 排序条件
    sort = [
        {Commodity.Field.hasImage: {"order": "desc"}},
        {Commodity.Field.hasGPC: {"order": "desc"}},
        {Commodity.Field.import_update_time: {"order": "desc"}},
        {Commodity.Field.commodityCompanyListedDate: {"order": "desc"}}
    ]

    search_params = {
        "from": (page_index - 1) * page_size,
        "size": page_size,
        "query": query,  # 查询条件
        "_source": fields,
        "sort": sort,  # 排序规则
        "aggs": dict(),  # 目前搜索没有聚合条件
        "track_total_hits": True,  # 返回的total使用真实total，否则超过1w时，结果返回的total是 大于等于(gte)10000
        "track_scores": True,  # 是否无论如何也进行评分(有排序条件的时候，是不会计算评分的，_score为空)
    }


    es_data = Commodity.es_connector.search(search_params)

    total = es_data["hits"]["total"]["value"]
    hits = es_data["hits"]["hits"]
    result_list = list()
    for hit in hits:
        result = hit['_source']
        result['commodityId'] = name_id_to_la_id(hit['_id'])
        if result.get(Commodity.Field.nameId):
            result[Commodity.Field.nameId] = name_id_to_la_id(result[Commodity.Field.nameId])
        if result.get(Commodity.Field.commodityGPCPathList) and result.get(Commodity.Field.commodityProductClassification) is None:
            prod_class = ''
            for i in result[Commodity.Field.commodityGPCPathList]:
                if prod_class:
                    break
                if i.get('GPCFourthClassName') and i.get('GPCFourthClassCode'):
                    prod_class = f"{i['GPCFourthClassName']}({i['GPCFourthClassCode']})"
            if prod_class:
                result[Commodity.Field.commodityProductClassification] = prod_class
        if result.get(Commodity.Field.commodityImage):
            result[Commodity.Field.commodityImage] = TUNGEE_STATIC_URL + result[Commodity.Field.commodityImage]
        if result.get(Commodity.Field.commodityBrand) == 'N/A':
            result[Commodity.Field.commodityBrand] = '--'
        
        result_list.append(result)
    
    if result_list:
        return 1, {}, {
            'dataList': result_list,
            'dataCount': len(result_list),
            'dataPage': page_index,
            'dataTotal': total
        }

    return 0, Error.GET_DATA_FAIL, None



def logic_commodity_details(commodity_id):
    """商品详情

    Args:
        commodity_id (str): 商品id
    """
    try:
        commodity_id = la_id_to_name_id(commodity_id)
    except:
        return 0, Error.GET_DATA_FAIL, None, None

    fields = [
        Commodity.Field.commodityName,  # 商品名称
        Commodity.Field.commodityCode,  # 商品条码
        Commodity.Field.commodityStatus,  # 商品状态
        Commodity.Field.commodityManufacturer,  # 发布厂家（企业名，用于定时映射）
        Commodity.Field.nameId,
        Commodity.Field.commodityBrand,  # 商品品牌名称
        Commodity.Field.commodityGPCPathList,  # GPC分类路径
        Commodity.Field.commodityGBT7635PathList,  # GB/T7635分类路径
        Commodity.Field.commodityIndustrialPathList,  # 重点工业品分类路径
        Commodity.Field.commodityProductClassification,  # 重点工业品分类路径
        Commodity.Field.commodityImage,  # 商品图片oss链接
        Commodity.Field.commodityCompanyListedDate,  # 上架日期
        Commodity.Field.commodityOriginCountry,  # 原产地
        Commodity.Field.commodityModelSpecification,  # 规格型号
        Commodity.Field.commodityNetQuantity,  # 商品净含量
        Commodity.Field.commodityHeight,  # 商品高度
        Commodity.Field.commodityDepth,  # 商品深度
        Commodity.Field.commodityWidth,  # 商品宽度
        Commodity.Field.commodityList,  # 商品信息列表
    ]
    
    result = Commodity.s_col.find_one(commodity_id, fields)
    if result:
        result['commodityId'] = name_id_to_la_id(result.pop(Commodity.Field._id))

        req_info = {}
        if result.get(Commodity.Field.nameId):
            result['nameId'] = name_id_to_la_id(result.pop(Commodity.Field.nameId))
            req_info['nameId'] = result['nameId']

        if result.get(Commodity.Field.commodityGPCPathList) and result.get(Commodity.Field.commodityProductClassification) is None:
            prod_class = ''
            for i in result[Commodity.Field.commodityGPCPathList]:
                if prod_class:
                    break
                if i.get('GPCFourthClassName') and i.get('GPCFourthClassCode'):
                    prod_class = f"{i['GPCFourthClassName']}({i['GPCFourthClassCode']})"
            if prod_class:
                result[Commodity.Field.commodityProductClassification] = prod_class

        if result.get(Commodity.Field.commodityImage):
            result[Commodity.Field.commodityImage] = TUNGEE_STATIC_URL + result[Commodity.Field.commodityImage]
        if result.get(Commodity.Field.commodityBrand) == 'N/A':
            result[Commodity.Field.commodityBrand] = '--'

        return 1, {}, result, req_info
    else:
        return 0, Error.GET_DATA_FAIL, None, None


def logic_manufacturer_commodities(name_id, page_index, page_size):
    """制造商商品

    Args:
        name_id (str): 制造商企业id
    """
    try:
        name_id = la_id_to_name_id(name_id)
    except:
        return 0, Error.GET_DATA_FAIL, None, None
    
    # 验证翻页参数
    try:
        assert 0 < page_index <= MAX_PAGE
        assert 0 < page_size <= MAX_PAGE_SIZE
    except (AssertionError, TypeError):
        return 0, Error.PARAMS_ERROR, None, None

    query = {
        Commodity.Field.nameId: name_id
    }

    fields = [
        Commodity.Field._id,
        Commodity.Field.commodityName,
        Commodity.Field.commodityGPCPathList,
        Commodity.Field.commodityProductClassification,
        Commodity.Field.commodityBrand,
        Commodity.Field.commodityCode,
        Commodity.Field.commodityCompanyListedDate,
        Commodity.Field.commodityImage,
        Commodity.Field.commodityStatus,
        Commodity.Field.nameId,
        Commodity.Field.commodityManufacturer,
    ]

    sort = [
        (Commodity.Field.hasImage, -1),
        (Commodity.Field.commodityCompanyListedDate, -1),
        ('_id', 1)
    ]
    
    result, total = query_mongo_paginate(Commodity, query, fields, sort, page=page_index, size=page_size, pop_id=False)
    for doc in result:
        doc['commodityId'] = name_id_to_la_id(doc.pop(Commodity.Field._id))
        if doc.get(Commodity.Field.nameId):
            doc['nameId'] = name_id_to_la_id(doc.pop(Commodity.Field.nameId))

        if doc.get(Commodity.Field.commodityGPCPathList) and doc.get(Commodity.Field.commodityProductClassification) is None:
            prod_class = ''
            for i in doc[Commodity.Field.commodityGPCPathList]:
                if prod_class:
                    break
                if i.get('GPCFourthClassName') and i.get('GPCFourthClassCode'):
                    prod_class = f"{i['GPCFourthClassName']}({i['GPCFourthClassCode']})"
            if prod_class:
                doc[Commodity.Field.commodityProductClassification] = prod_class

        if doc.get(Commodity.Field.commodityImage):
            doc[Commodity.Field.commodityImage] = TUNGEE_STATIC_URL + doc[Commodity.Field.commodityImage]

        if doc.get(Commodity.Field.commodityCompanyListedDate, '') > datetime.now().strftime('%Y-%m-%d'):
            doc[Commodity.Field.commodityCompanyListedDate] = '--'

        if doc.get(Commodity.Field.commodityBrand) == 'N/A':
            doc[Commodity.Field.commodityBrand] = '--'
        

    if result:
        req_info = {'nameId': name_id_to_la_id(name_id)}
        return 1, {}, {
            'dataList': result,
            'dataCount': len(result),
            'dataPage': page_index,
            'dataTotal': total
        }, req_info
    else:
        return 0, Error.GET_DATA_FAIL, None, {}

