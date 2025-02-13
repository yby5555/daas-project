#!/usr/bin/env python
# -*- coding:utf-8 -*-
"""
    estate.py
    ~~~~~~~~~~~~~~~~~~~~~~~
    

    
    :author: MartinFang
    :copyright: (c) 2024, Tungee
    :date created: 2024-12-30, 15:56:49
    :python version: 3.7
"""
from apps.api_internal import Error, MAX_PAGE_SIZE
from apps.utils.id_helper import la_id_to_name_id, name_id_to_la_id
from apps.model.estate.estate import Estate
from apps.model.industrial_merchants.daas_enterprise import DaasEnterprise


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


def logic_estate_search(keyword, address, property_type, page_index, page_size):
    """
    楼盘检索
    Args:
        keyword:
        address:
        property_type:
        page_index:
        page_size:

    Returns:
    """
    # 验证查询参数
    try:
        assert (keyword or address)
    except AssertionError:
        return 0, Error.PARAMS_ERROR, None

    # 验证翻页参数
    try:
        assert page_index > 0 and page_size <= MAX_PAGE_SIZE
    except (AssertionError, TypeError):
        return 0, Error.PARAMS_ERROR, None

    search_query = {}
    # 模糊搜索条件
    if keyword:
        search_query.update({
            "$or": [
                {Estate.Field.estateName: {"$regex": keyword, "$options": "i"}},
                {Estate.Field.estateAliasName: {"$regex": keyword, "$options": "i"}}
            ]
        })

    if address:
        address_parts = address.split(',')
        if len(address_parts) == 1:
            search_query.update(
                {'estateAddress.province': address_parts[0]}
            )
        elif len(address_parts) == 2:
            search_query.update(
                {
                    'estateAddress.province': address_parts[0],
                    'estateAddress.city': address_parts[1],
                }
            )
    if property_type:
        search_query.update(
            {Estate.Field.estatePropertyType: property_type}
        )

    if not search_query:
        return 0, Error.PARAMS_ERROR, None
    # 导出字段
    fields = [
        Estate.Field.estateName,
        Estate.Field.estateAliasName,
        Estate.Field.estateAddress,
        Estate.Field.estatePropertyType,
        Estate.Field.estateEnterpriseCount,
    ]

    total, result_list = common_estate_search(Estate, search_query, page_index, page_size, fields)
    if result_list:
        return 1, None, {
            'dataList': result_list,
            'dataCount': len(result_list),
            'dataTotal': total
        }

    return 0, Error.GET_DATA_FAIL, None


def logic_estate_basic(keyword):
    """
    楼盘基础数据
    Args:
        keyword:

    Returns:
    """
    # 验证查询参数
    try:
        assert keyword
        keyword = la_id_to_name_id(keyword)
    except AssertionError:
        return 0, Error.PARAMS_ERROR, None

    search_query = {Estate.Field._id: keyword}

    # 导出字段
    fields = [
        Estate.Field.estateName,
        Estate.Field.estateAliasName,
        Estate.Field.estateAddress,
        Estate.Field.estatePropertyType,
        Estate.Field.estateEnterpriseCount,
        Estate.Field.estateDeveloper,
        Estate.Field.estatePropertyEnterprise,
        Estate.Field.estateBusinessCircle,
        Estate.Field.estateBuildingArea,
        Estate.Field.estateCompletionTime,
        Estate.Field.estateTotalLayer,
        Estate.Field.estateParkingSpace,
        Estate.Field.estatePropertyCosts,
        Estate.Field.estateLiftQuantity,
        Estate.Field.estateAverageRentPrice,
        Estate.Field.estateRentAreaRange,
    ]

    total, result_list = common_estate_search(Estate, search_query, 1, 1, fields)
    if result_list:
        return 1, None, result_list[0]

    return 0, Error.GET_DATA_FAIL, None


def logic_estate_coords(keyword):
    """
    楼盘电子围栏
    Args:
        keyword:

    Returns:
    """
    # 验证查询参数
    try:
        assert keyword
        keyword = la_id_to_name_id(keyword)
    except AssertionError:
        return 0, Error.PARAMS_ERROR, None

    search_query = {Estate.Field._id: keyword}

    # 导出字段
    fields = [
        Estate.Field.estateCoords,
        Estate.Field.estateLngAndLat,
    ]

    total, result_list = common_estate_search(Estate, search_query, 1, 1, fields)
    if result_list:
        return 1, None, result_list[0]

    return 0, Error.GET_DATA_FAIL, None


def logic_estate_enterprise_distribution(keyword):
    """
    楼盘企业分布
    Args:
        keyword:

    Returns:
    """
    # 验证查询参数
    try:
        assert keyword
        keyword = la_id_to_name_id(keyword)
    except AssertionError:
        return 0, Error.PARAMS_ERROR, None

    search_query = {Estate.Field._id: keyword}

    # 导出字段
    fields = [
        Estate.Field.estateTopIndustriesDistributionStats,
        Estate.Field.estateListEnterpriseStats,
        Estate.Field.estateRegCapitalDistributionStats,
        Estate.Field.estateRegDurationDistributionStats,
    ]

    total, result_list = common_estate_search(Estate, search_query, 1, 1, fields)
    if result_list:
        return 1, None, result_list[0]

    return 0, Error.GET_DATA_FAIL, None


def handle_estate_active_enterprise_stats(doc):
    """
    处理楼盘活跃企业统计
    Args:
        doc:

    Returns:
    """
    estate_active_enterprise_stats = doc.pop(Estate.Field.estateActiveEnterpriseStats, {})
    doc[Estate.Field.estateEnterpriseActiveCount] = estate_active_enterprise_stats.get('enterpriseCount') or 0
    doc[Estate.Field.estateOfficeAddressActiveCount] = estate_active_enterprise_stats.get('officeAddressCount') or 0

    return doc


def logic_estate_enterprise_settle_in_stats(keyword):
    """
    楼盘企业入驻统计
    Args:
        keyword:

    Returns:
    """
    # 验证查询参数
    try:
        assert keyword
        keyword = la_id_to_name_id(keyword)
    except AssertionError:
        return 0, Error.PARAMS_ERROR, None

    search_query = {Estate.Field._id: keyword}

    # 导出字段
    fields = [
        Estate.Field.estateEnterpriseCount,
        Estate.Field.estateEnterpriseSettleInByEnterpriseCount,
        Estate.Field.estateEnterpriseSettleInByOfficeAddressCount,
        Estate.Field.estateAbnormalOperationEnterpriseCount,
        Estate.Field.estateActiveEnterpriseStats,
    ]

    total, result_list = common_estate_search(Estate, search_query, 1, 1, fields)
    if result_list:
        result = result_list[0]
        result = handle_estate_active_enterprise_stats(result)
        return 1, None, result

    return 0, Error.GET_DATA_FAIL, None


def logic_estate_yearbook(keyword):
    """
    楼盘年鉴
    Args:
        keyword:

    Returns:
    """
    # 验证查询参数
    try:
        assert keyword
        keyword = la_id_to_name_id(keyword)
    except AssertionError:
        return 0, Error.PARAMS_ERROR, None

    search_query = {Estate.Field._id: keyword}

    # 导出字段
    fields = [
        Estate.Field.estateChangeStat,
    ]

    total, result_list = common_estate_search(Estate, search_query, 1, 1, fields)
    if result_list:
        return 1, None, result_list[0]

    return 0, Error.GET_DATA_FAIL, None
