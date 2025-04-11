#!/usr/bin/env python
# -*- coding:utf-8 -*-
"""
    industry_chain.py
    ~~~~~~~~~~~~~~~~~~~~~~~
    

    
    :author: MartinFang
    :copyright: (c) 2025, Tungee
    :date created: 2025-04-10, 15:58:29
    :python version: 3.7
"""
from apps.configs import cluster_configs
from apps.api_internal import Error, MAX_PAGE_SIZE
from apps.utils.id_helper import la_id_to_name_id, name_id_to_la_id
from apps.model.industrial_merchants.industry_chain import IndustryChain


def common_industry_chain_handle(docs):
    """
    通用产业链处理逻辑
    Args:
        docs:

    Returns:
    """
    if not docs:
        return None
    new_docs = []
    for doc in docs:
        doc.pop(IndustryChain.Field._id)
        doc[IndustryChain.Field.nameId] = name_id_to_la_id(doc[IndustryChain.Field.nameId])
        new_docs.append(doc)

    return new_docs


def common_industry_chain_search(model, search_query, page_index, page_size, fields):
    """
    产业链通用搜索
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
    result_list = common_industry_chain_handle(result_list)
    return total, result_list


def logic_industry_chain_basic_info(industry_id, region):
    """
    产业链基础数据检索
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
            IndustryChain.Field.industryId: industry_id,
            IndustryChain.Field.province: {"$in": region.split(',')},
        })
    else:
        search_query.update({IndustryChain.Field.industryId: industry_id})

    if not search_query:
        return 0, Error.PARAMS_ERROR, None

    document_count = IndustryChain.s_col.count_documents(search_query)
    if document_count:
        return 1, None, {
            'version': cluster_configs['industry_chain_version'],
            'dataCount': document_count
        }

    return 0, Error.GET_DATA_FAIL, None


def logic_industry_chain_search(industry_id, region, page_index, page_size):
    """
    产业链检索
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
            IndustryChain.Field.industryId: industry_id,
            IndustryChain.Field.province: {"$in": region.split(',')},
        })
    else:
        search_query.update({IndustryChain.Field.industryId: industry_id})

    if not search_query:
        return 0, Error.PARAMS_ERROR, None

    # 导出字段
    fields = [
        IndustryChain.Field.nameId,
        IndustryChain.Field.name,
        IndustryChain.Field.socialCreditCode,
        IndustryChain.Field.regNumber,
        IndustryChain.Field.regCapitalCoinType,
        IndustryChain.Field.regCapitalValue,
        IndustryChain.Field.province,
        IndustryChain.Field.city,
        IndustryChain.Field.district,
        IndustryChain.Field.addressValue,
        IndustryChain.Field.foundTime,
        IndustryChain.Field.industryClassification,
        IndustryChain.Field.industryName,
        IndustryChain.Field.industryFirstLevel,
        IndustryChain.Field.industrySecondLevel,
        IndustryChain.Field.industryThirdLevel,
    ]
    total, result_list = common_industry_chain_search(
        IndustryChain, search_query, page_index, page_size, fields
    )
    if result_list:
        return 1, None, {
            'dataList': result_list,
            'dataCount': len(result_list),
            'dataTotal': total
        }

    return 0, Error.GET_DATA_FAIL, None
