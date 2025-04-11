#!/usr/bin/env python
# -*- coding:utf-8 -*-
"""
    strategic_emerging_industry.py
    ~~~~~~~~~~~~~~~~~~~~~~~
    

    
    :author: MartinFang
    :copyright: (c) 2025, Tungee
    :date created: 2025-04-10, 01:46:28
    :python version: 3.7
"""

from apps.configs import cluster_configs
from apps.api_internal import Error, MAX_PAGE_SIZE
from apps.utils.id_helper import la_id_to_name_id, name_id_to_la_id
from apps.model.industrial_merchants.strategic_emerging_industry import StrategicEmergingIndustry


def common_strategic_emerging_industry_handle(docs):
    """
    通用战新产业链处理逻辑
    Args:
        docs:

    Returns:
    """
    if not docs:
        return None
    new_docs = []
    for doc in docs:
        doc.pop(StrategicEmergingIndustry.Field._id)
        doc[StrategicEmergingIndustry.Field.nameId] = name_id_to_la_id(doc[StrategicEmergingIndustry.Field.nameId])
        new_docs.append(doc)

    return new_docs


def common_strategic_emerging_industry_search(model, search_query, page_index, page_size, fields):
    """
    战略新兴通用搜索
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
    result_list = common_strategic_emerging_industry_handle(result_list)
    return total, result_list


def logic_strategic_emerging_industry_basic_info(industry_id, region):
    """
    战新产业链基础数据检索
    Args:
        industry_id:
        region:

    Returns:
    """
    # 验证查询参数
    try:
        assert industry_id
    except AssertionError:
        return 0, Error.PARAMS_ERROR, None

    search_query = {}
    if region:
        search_query.update({
            StrategicEmergingIndustry.Field.industryId: industry_id,
            StrategicEmergingIndustry.Field.province: {"$in": region.split(',')},
        })
    else:
        search_query.update({StrategicEmergingIndustry.Field.industryId: industry_id})

    if not search_query:
        return 0, Error.PARAMS_ERROR, None

    document_count = StrategicEmergingIndustry.s_col.count_documents(search_query)
    if document_count:
        return 1, None, {
            'version': cluster_configs['strategic_emerging_industry_version'],
            'dataCount': document_count
        }

    return 0, Error.GET_DATA_FAIL, None


def logic_strategic_emerging_industry_search(industry_id, region, page_index, page_size):
    """
    战新产业链检索
    Args:
        industry_id:
        region:
        page_index:
        page_size:

    Returns:
    """
    # 验证查询参数
    try:
        assert industry_id
    except AssertionError:
        return 0, Error.PARAMS_ERROR, None

    # 验证翻页参数
    try:
        assert page_index > 0 and page_size <= 1000
    except (AssertionError, TypeError):
        return 0, Error.PARAMS_ERROR, None

    search_query = {}
    if region:
        search_query.update({
            StrategicEmergingIndustry.Field.industryId: industry_id,
            StrategicEmergingIndustry.Field.province: {"$in": region.split(',')},
        })
    else:
        search_query.update({StrategicEmergingIndustry.Field.industryId: industry_id})

    if not search_query:
        return 0, Error.PARAMS_ERROR, None

    # 导出字段
    fields = [
        StrategicEmergingIndustry.Field.nameId,
        StrategicEmergingIndustry.Field.name,
        StrategicEmergingIndustry.Field.socialCreditCode,
        StrategicEmergingIndustry.Field.regNumber,
        StrategicEmergingIndustry.Field.regCapitalCoinType,
        StrategicEmergingIndustry.Field.regCapitalValue,
        StrategicEmergingIndustry.Field.province,
        StrategicEmergingIndustry.Field.city,
        StrategicEmergingIndustry.Field.district,
        StrategicEmergingIndustry.Field.addressValue,
        StrategicEmergingIndustry.Field.foundTime,
        StrategicEmergingIndustry.Field.industryClassification,
        StrategicEmergingIndustry.Field.industryName,
        StrategicEmergingIndustry.Field.industryFirstLevel,
        StrategicEmergingIndustry.Field.industrySecondLevel,
        StrategicEmergingIndustry.Field.industryThirdLevel,
    ]
    total, result_list = common_strategic_emerging_industry_search(
        StrategicEmergingIndustry, search_query, page_index, page_size, fields
    )
    if result_list:
        return 1, None, {
            'dataList': result_list,
            'dataCount': len(result_list),
            'dataTotal': total
        }

    return 0, Error.GET_DATA_FAIL, None
