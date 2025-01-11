#!/usr/bin/env python
# -*- coding:utf-8 -*-
"""
    estate.py
    ~~~~~~~~~~~~~~~~~~~~~~~
    

    
    :author: MartinFang
    :copyright: (c) 2024, Tungee
    :date created: 2024-09-26, 16:04:45
    :python version: 3.7
"""
from apps.api_internal import Error, MAX_PAGE_SIZE
from apps.utils.id_helper import la_id_to_name_id, name_id_to_la_id
from apps.model.estate.estate import Estate
from apps.model.estate.estate_analysis import EstateAnalysis
from apps.model.industrial_merchants.daas_enterprise import DaasEnterprise


estate_basic_fields = [
    Estate.Field.estateName,
    Estate.Field.estateAliasName,
    Estate.Field.estateAddress,
    Estate.Field.estateDeveloper,
    Estate.Field.estatePropertyEnterprise,
    Estate.Field.estatePropertyType,
    Estate.Field.estateBusinessCircle,
    Estate.Field.estateBuildingArea,
    Estate.Field.estateCompletionTime,
    Estate.Field.estateTotalLayer,
    Estate.Field.estateParkingSpace,
    Estate.Field.estatePropertyCosts,
    Estate.Field.estateLiftQuantity,
    Estate.Field.estateAverageRentPrice,
    Estate.Field.estateRentAreaRange,
    Estate.Field.estateEnterpriseCount,
    Estate.Field.estateLngAndLat,
    Estate.Field.estateCoords,
    Estate.Field.estateEnterpriseIds,
]


estate_analysis_fields = [
    EstateAnalysis.Field.estateName,
    EstateAnalysis.Field.estateAliasName,
    EstateAnalysis.Field.estateAddress,
    EstateAnalysis.Field.estateEnterpriseCount,
    EstateAnalysis.Field.estateEnterpriseSettleInByEnterpriseCount,
    EstateAnalysis.Field.estateEnterpriseSettleInByOfficeAddressCount,
    EstateAnalysis.Field.estateEnterpriseStaffGrowthGrade,
    EstateAnalysis.Field.estateEnterpriseLocationMotivationGrade,
    EstateAnalysis.Field.estateAbnormalOperationEnterpriseCount,
    EstateAnalysis.Field.estateActiveEnterpriseStats,
    EstateAnalysis.Field.estateOpenEnterpriseStats,
    EstateAnalysis.Field.estateTopIndustriesDistributionStats,
    EstateAnalysis.Field.estateListEnterpriseStats,
    EstateAnalysis.Field.estateRegCapitalDistributionStats,
    EstateAnalysis.Field.estateRegDurationDistributionStats,
    EstateAnalysis.Field.estateChangeStat,
    EstateAnalysis.Field.estateEnterpriseMoveOutDestinationStats,
    EstateAnalysis.Field.estateEnterpriseSettleInSourceStats,
]


def common_estate_handle(docs):
    """
    通用楼盘处理逻辑
    Args:
        docs:

    Returns:
    """
    if not docs:
        return None
    new_docs = []
    for doc in docs:
        doc[Estate.Field._id] = name_id_to_la_id(doc[Estate.Field._id])
        estate_enterprise_ids = doc.pop(Estate.Field.estateEnterpriseIds, [])
        if estate_enterprise_ids:
            doc[Estate.Field.estateEnterpriseIds] = []
            for name_id in estate_enterprise_ids:
                try:
                    doc[Estate.Field.estateEnterpriseIds].append(name_id_to_la_id(name_id))
                except:
                    pass

        new_docs.append(doc)

    return new_docs


def common_estate_search(model, search_query, page_index, page_size, fields):
    """
    楼盘通用搜索
    Args:
        model:
        search_query:
        page_index:
        page_size:
        fields:

    Returns:
    """

    skip = (page_index - 1) * page_size
    cursor = model.s_col.find(search_query, fields)
    total = model.s_col.count_documents(search_query)
    result_list = list(cursor.skip(skip).limit(page_size))
    result_list = common_estate_handle(result_list)
    return total, result_list


def enterprise_id_search(search_query):
    """
    企业id搜索
    Args:
        search_query:
        page_index:
        page_size:
        fields:

    Returns:
    """
    ent_id = (DaasEnterprise.s_col.find_one(search_query, []) or {}).get(DaasEnterprise.Field._id)
    return ent_id


def logic_estate_basic_name_search(keyword, keyword_type, page_index, page_size):
    """
    楼盘基础信息——楼盘名搜索逻辑
    Args:
        keyword:
        keyword_type:
        page_index:
        page_size:

    Returns:
    """
    # 验证查询参数
    try:
        assert keyword
        assert keyword_type in [
            Estate.Field.estateName,
            Estate.Field.estateAliasName,
        ]
    except AssertionError:
        return 0, Error.PARAMS_ERROR, None

    # 验证翻页参数
    try:
        assert page_index > 0 and page_size <= MAX_PAGE_SIZE
    except (AssertionError, TypeError):
        return 0, Error.PARAMS_ERROR, None

    # 模糊搜索条件
    search_query = {
        keyword_type: {
            "$regex": keyword,
            "$options": "i"
        }
    }
    total, result_list = common_estate_search(Estate, search_query, page_index, page_size, estate_basic_fields)
    if result_list:
        return 1, None, {
            'dataList': result_list,
            'dataCount': len(result_list),
            'dataTotal': total
        }

    return 0, Error.GET_DATA_FAIL, None


def logic_estate_basic_address_search(keyword, keyword_type, page_index, page_size):
    """
    楼盘基础信息——楼盘地址搜索逻辑
    Args:
        keyword:
        keyword_type:
        page_index:
        page_size:

    Returns:
    """
    # 验证查询参数
    try:
        assert keyword
        assert keyword_type in [
            'province',
            'city',
            'estateAddress.province',
            'estateAddress.city',
        ]
    except AssertionError:
        return 0, Error.PARAMS_ERROR, None

    keyword_type = {
        'province': 'estateAddress.province',
        'city': 'estateAddress.city',
    }.get(keyword_type) or keyword_type
    # 验证翻页参数
    try:
        assert page_index > 0 and page_size <= MAX_PAGE_SIZE
    except (AssertionError, TypeError):
        return 0, Error.PARAMS_ERROR, None

    # 模糊搜索条件
    search_query = {
        keyword_type: keyword
    }

    total, result_list = common_estate_search(Estate, search_query, page_index, page_size, estate_basic_fields)
    if result_list:
        return 1, None, {
            'dataList': result_list,
            'dataCount': len(result_list),
            'dataTotal': total
        }
    return 0, Error.GET_DATA_FAIL, None


def logic_estate_basic_enterprise_search(keyword, keyword_type, page_index, page_size):
    """
    楼盘基础信息——企业名搜索逻辑
    Args:
        keyword:
        keyword_type:
        page_index:
        page_size:

    Returns:
    """
    # 验证查询参数
    try:
        assert keyword
        assert keyword_type in [
            'nameId',
            DaasEnterprise.Field.name,
            DaasEnterprise.Field.socialCreditCode,
            DaasEnterprise.Field.regNumber,
        ]
    except AssertionError:
        return 0, Error.PARAMS_ERROR, None

    # 验证翻页参数
    try:
        assert page_index > 0 and page_size <= MAX_PAGE_SIZE
    except (AssertionError, TypeError):
        return 0, Error.PARAMS_ERROR, None

    # nameId转换
    try:
        if keyword_type == 'nameId':
            keyword = la_id_to_name_id(keyword)
    except:
        return 0, Error.PARAMS_ERROR, None

    # 获取企业nameId
    if keyword_type == 'nameId':
        name_id = keyword
    else:
        name_id = enterprise_id_search({keyword_type: keyword})

    if not name_id:
        return 0, Error.GET_DATA_FAIL, None

    # 搜索条件
    search_query = {
        Estate.Field.estateEnterpriseIds: name_id
    }

    total, result_list = common_estate_search(Estate, search_query, page_index, page_size, estate_basic_fields)
    if result_list:
        return 1, None, {
            'dataList': result_list,
            'dataCount': len(result_list),
            'dataTotal': total
        }
    return 0, Error.GET_DATA_FAIL, None


def logic_estate_analysis_name_search(keyword, keyword_type, page_index, page_size):
    """
    楼盘分析——楼盘名搜索逻辑
    Args:
        keyword:
        keyword_type:
        page_index:
        page_size:

    Returns:
    """
    # 验证查询参数
    try:
        assert keyword
        assert keyword_type in [
            Estate.Field.estateName,
            Estate.Field.estateAliasName,
        ]
    except AssertionError:
        return 0, Error.PARAMS_ERROR, None

    # 验证翻页参数
    try:
        assert page_index > 0 and page_size <= MAX_PAGE_SIZE
    except (AssertionError, TypeError):
        return 0, Error.PARAMS_ERROR, None

    # 模糊搜索条件
    search_query = {
        keyword_type: {
            "$regex": keyword,
            "$options": "i"
        },
        EstateAnalysis.Field.estateEnterpriseCount: {"$gt": 0}
    }
    total, result_list = common_estate_search(Estate, search_query, page_index, page_size, estate_analysis_fields)
    if result_list:
        return 1, None, {
            'dataList': result_list,
            'dataCount': len(result_list),
            'dataTotal': total
        }
    return 0, Error.GET_DATA_FAIL, None


def logic_estate_analysis_address_search(keyword, keyword_type, page_index, page_size):
    """
    楼盘分析——楼盘地址搜索逻辑
    Args:
        keyword:
        keyword_type:
        page_index:
        page_size:

    Returns:
    """
    # 验证查询参数
    try:
        assert keyword
        assert keyword_type in [
            'province',
            'city',
            'estateAddress.province',
            'estateAddress.city',
        ]
    except AssertionError:
        return 0, Error.PARAMS_ERROR, None

    keyword_type = {
       'province': 'estateAddress.province',
       'city': 'estateAddress.city',
   }.get(keyword_type) or keyword_type

    # 验证翻页参数
    try:
        assert page_index > 0 and page_size <= MAX_PAGE_SIZE
    except (AssertionError, TypeError):
        return 0, Error.PARAMS_ERROR, None

    # 模糊搜索条件
    search_query = {
        keyword_type: keyword,
        EstateAnalysis.Field.estateEnterpriseCount: {"$gt": 0}
    }

    total, result_list = common_estate_search(Estate, search_query, page_index, page_size, estate_analysis_fields)
    if result_list:
        return 1, None, {
            'dataList': result_list,
            'dataCount': len(result_list),
            'dataTotal': total
        }
    return 0, Error.GET_DATA_FAIL, None
