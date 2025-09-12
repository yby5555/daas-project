#!/usr/bin/env python
# -*- coding:utf-8 -*-
"""
    office.py
    ~~~~~~~~~~~~~~~~~~~~~~~
    

    
    :author: MartinFang
    :copyright: (c) 2025, Tungee
    :date created: 2025-01-06, 21:49:43
    :python version: 3.7
"""
from apps.api_internal import Error, MAX_PAGE_SIZE, OFFICE_SEARCH_MAX_PAGE_SIZE
from apps.utils.id_helper import la_id_to_name_id, name_id_to_la_id
from apps.model.estate.office import Office
from apps.model.estate.office_stats import OfficeStats
from apps.model.industrial_merchants.daas_enterprise import DaasEnterprise


def common_office_handle(docs):
    """
    通用办公地址处理逻辑
    Args:
        docs:

    Returns:
    """
    if not docs:
        return None
    new_docs = []
    for doc in docs:
        doc[Office.Field._id] = name_id_to_la_id(doc[Office.Field._id])
        doc[Office.Field.nameId] = name_id_to_la_id(doc[Office.Field.nameId])
        if doc.get(Office.Field.estateId):
            doc[Office.Field.estateId] = name_id_to_la_id(doc[Office.Field.estateId])
        new_docs.append(doc)

    return new_docs


def common_office_search(model, search_query, page_index, page_size, fields, sort_query=None):

    """
    楼盘通用搜索
    Args:
        model:
        search_query:
        page_index:
        page_size:
        fields:
        sort_query:

    Returns:
    """

    skip = (page_index - 1) * page_size
    cursor = model.s_col.find(search_query, fields)
    if sort_query:
        sort_query.append(('_id', 1))
        cursor = cursor.sort(sort_query)
    total = model.s_col.count_documents(search_query)
    result_list = list(cursor.skip(skip).limit(page_size))
    return total, result_list


def enterprise_id_search(search_query):
    """
    企业id搜索
    Args:
        search_query:

    Returns:
    """
    ent_id = (DaasEnterprise.s_col.find_one(search_query, []) or {}).get(DaasEnterprise.Field._id)
    return ent_id


def logic_office_search(keyword, keyword_type, address, office_tags, page_index, page_size):
    """
    检索办公地址
    Args:
        keyword:
        keyword_type:
        address:
        office_tags: str - 以','分割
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
        return 0, Error.PARAMS_ERROR, None, None

    # 验证翻页参数
    try:
        assert page_index > 0 and page_size <= OFFICE_SEARCH_MAX_PAGE_SIZE
    except (AssertionError, TypeError):
        return 0, Error.PARAMS_ERROR, None, None

    # nameId转换
    try:
        if keyword_type == 'nameId':
            keyword = la_id_to_name_id(keyword)
    except:
        return 0, Error.PARAMS_ERROR, None, None

    # 获取企业nameId
    if keyword_type == 'nameId':
        name_id = keyword
    else:
        name_id = enterprise_id_search({keyword_type: keyword})

    if not name_id:
        return 0, Error.GET_DATA_FAIL, None, None

    # 搜索条件
    search_query = {
        Office.Field.nameId: name_id
    }

    if address:
        address_parts = address.split(',')
        if len(address_parts) == 1:
            search_query.update(
                {'officeAddress.province': address_parts[0]}
            )
        elif len(address_parts) == 2:
            search_query.update(
                {
                    'officeAddress.province': address_parts[0],
                    'officeAddress.city': address_parts[1],
                }
            )
    
    if office_tags:
        office_tags = office_tags.split(',')
        search_query.update({Office.Field.officeTags: {"$in": office_tags}})

    # 导出字段
    fields = [
        Office.Field.nameId,
        Office.Field.officeAddress,
        Office.Field.officeSourceType,
        Office.Field.officeSettleType,
        Office.Field.estateId,
        Office.Field.estateName,
        Office.Field.officeTags,
    ]

    # 排序方式
    sort_query = [
        (Office.Field.officeSettleTypeOrder, 1),
    ]

    total, result_list = common_office_search(Office, search_query, page_index, page_size, fields, sort_query=sort_query)
    result_list = common_office_handle(result_list)
    if result_list:
        req_info = {'nameId': name_id_to_la_id(name_id)}
        return 1, None, {
            'dataList': result_list,
            'dataCount': len(result_list),
            'dataTotal': total
        }, req_info

    return 0, Error.GET_DATA_FAIL, None, None


def logic_enterprise_office_stats(keyword, keyword_type, page_index, page_size):
    """
    企业办公地址统计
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
        return 0, Error.PARAMS_ERROR, None, None

    # nameId转换
    try:
        if keyword_type == 'nameId':
            keyword = la_id_to_name_id(keyword)
    except:
        return 0, Error.PARAMS_ERROR, None, None

    # 获取企业nameId
    if keyword_type == 'nameId':
        name_id = keyword
    else:
        name_id = enterprise_id_search({keyword_type: keyword})

    if not name_id:
        return 0, Error.GET_DATA_FAIL, None, None

    # 搜索条件
    search_query = {
        OfficeStats.Field._id: name_id
    }

    # 导出字段
    fields = [
        OfficeStats.Field.officeCityStats
    ]

    total, result_list = common_office_search(OfficeStats, search_query, page_index, page_size, fields)
    if result_list:
        result = result_list[0]
        result[OfficeStats.Field.officeCityCount] = len(result.get(OfficeStats.Field.officeCityStats, []))
        req_info = {'nameId': name_id_to_la_id(name_id)}
        result[Office.Field._id] = name_id_to_la_id(result[Office.Field._id])
        return 1, None, result, req_info

    return 0, Error.GET_DATA_FAIL, None, None


def logic_enterprise_office_province_stats(keyword, keyword_type, page_index, page_size):
    """
    企业办公地址统计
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
        return 0, Error.PARAMS_ERROR, None, None

    # nameId转换
    try:
        if keyword_type == 'nameId':
            keyword = la_id_to_name_id(keyword)
    except:
        return 0, Error.PARAMS_ERROR, None, None

    # 获取企业nameId
    if keyword_type == 'nameId':
        name_id = keyword
    else:
        name_id = enterprise_id_search({keyword_type: keyword})

    if not name_id:
        return 0, Error.GET_DATA_FAIL, None, None

    # 搜索条件
    search_query = {
        Office.Field.nameId: name_id
    }

    pipeline = [
        {'$match': search_query},
        {'$group': {'_id': '$officeAddress.province', 'count': {'$sum': 1}}}
    ]
    
    aggs_result = list(Office.s_col.aggregate(pipeline))
    result = {Office.Field.nameId: name_id_to_la_id(name_id)}

    if aggs_result:
        result[OfficeStats.Field.officeProvinceCount] = len(aggs_result)
        result[OfficeStats.Field.officeProvinceStats] = list()
        for doc in aggs_result:
            result[OfficeStats.Field.officeProvinceStats].append({
                'province': doc['_id'],
                'count': doc['count']
            })
        result[OfficeStats.Field.officeProvinceStats].sort(key=lambda x: x['count'], reverse=True)
        req_info = {'nameId': name_id_to_la_id(name_id)}
        return 1, None, result, req_info

    return 0, Error.GET_DATA_FAIL, None, None


def handle_settle_in_enterprise(results):
    """
    楼盘年鉴
    Args:
        results:
    Returns:
    """
    new_results = []
    for result in results:
        name_id = result[Office.Field.nameId]
        ent_doc = DaasEnterprise.s_col.find_one({'_id': name_id}, [
            DaasEnterprise.Field.name,
            DaasEnterprise.Field.address,
        ])
        if ent_doc:
            ent_doc.pop('_id')
            address = ent_doc.pop(DaasEnterprise.Field.address, None)
            if address and result.get(Office.Field.officeSettleType) == '办公地址入驻':
                ent_doc['regAddress'] = address
            result.update(ent_doc)
        new_results.append(result)

    return new_results


def logic_settle_in_enterprise(keyword, page_index, page_size):
    """
    楼盘年鉴
    Args:
        keyword:
        page_index:
        page_size:

    Returns:
    """
    # 验证查询参数
    try:
        assert keyword
        keyword = la_id_to_name_id(keyword)
    except AssertionError:
        return 0, Error.PARAMS_ERROR, None
    # 验证翻页参数
    try:
        assert page_index > 0 and page_size <= MAX_PAGE_SIZE
    except (AssertionError, TypeError):
        return 0, Error.PARAMS_ERROR, None

    search_query = {Office.Field.estateId: keyword}

    # 导出字段
    fields = [
        Office.Field.nameId,
        Office.Field.officeAddress,
        Office.Field.officeSettleType,
        Office.Field.officeSourceType,
    ]

    total, result_list = common_office_search(Office, search_query, page_index, page_size, fields)
    if result_list:
        result_list = handle_settle_in_enterprise(result_list)
        result_list = common_office_handle(result_list)
        return 1, None, {
            'dataList': result_list,
            'dataCount': len(result_list),
            'dataTotal': total
        }

    return 0, Error.GET_DATA_FAIL, None