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
from apps.model.estate.estate import Estate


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
    return total, result_list


def logic_estate_name_search(keyword, keyword_type, page_index, page_size):
    """
    楼盘名搜索逻辑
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
    fields = [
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
    ]
    # 模糊搜索条件
    search_query = {
        keyword_type: {
            "$regex": keyword,
            "$options": "i"
        }
    }
    total, result_list = common_estate_search(Estate, search_query, page_index, page_size, fields)
    if result_list:
        return 1, None, {
            'dataList': result_list,
            'dataCount': len(result_list),
            'dataTotal': total
        }


def logic_estate_address_search(keyword, keyword_type, page_index, page_size):
    """
        楼盘名搜索逻辑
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
            'estateAddress.province',
            'estateAddress.city',
        ]
    except AssertionError:
        return 0, Error.PARAMS_ERROR, None

    # 验证翻页参数
    try:
        assert page_index > 0 and page_size <= MAX_PAGE_SIZE
    except (AssertionError, TypeError):
        return 0, Error.PARAMS_ERROR, None
    fields = [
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
    ]
    # 模糊搜索条件
    search_query = {
        keyword_type: keyword
    }

    total, result_list = common_estate_search(Estate, search_query, page_index, page_size, fields)
    if result_list:
        return 1, None, {
            'dataList': result_list,
            'dataCount': len(result_list),
            'dataTotal': total
        }
