# -*- coding: utf-8 -*-
"""
    enterprise_events.py
    ~~~~~~~
    
    
    
    :author: YangYongKeng
    :copyright: (c) 2025, Tungee
    :date created: 2025-08-13
    :python version: 3.8
"""
from apps.api_internal import Error, MAX_PAGE, MAX_PAGE_SIZE
from apps.logic.industrial_merchants import validate_params_search_by_enterprise, query_mongo_paginate
from apps.model.industrial_merchants.daas_enterprise import DaasEnterprise
from apps.model.industrial_merchants.enterprise_events import EnterpriseEvents
from apps.utils.common import strQ2B
from apps.utils.id_helper import la_id_to_name_id, name_id_to_la_id


class EventType:
    FOUND = '公司成立'
    RELOCATION = '迁址信息'
    BRANCH = '开设分公司'
    INVEST = '投资子公司'
    LEGAL_PERSON = '法人变更'


def logic_enterprise_query(match_keyword, keyword_type, event_type, page_index, page_size):
    """
    企业查询
    Args:
        match_keyword:
        keyword_type:
        event_type:
        page_index:
        page_size:

    Returns:

    """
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
        # nameId转换
        if keyword_type == 'nameId':
            match_keyword = la_id_to_name_id(match_keyword)
            keyword_type = '_id'

        # 名称中文括号转换成英文括号
        if keyword_type == 'name':
            match_keyword = strQ2B(match_keyword)
    except:
        return 0, Error.PARAMS_ERROR, None, None

    # 验证翻页参数
    if page_index and page_size:
        try:
            assert 0 < page_index <= MAX_PAGE
            assert 0 < page_size <= MAX_PAGE_SIZE
        except (AssertionError, TypeError):
            return 0, Error.PARAMS_ERROR, None, None

    # 企业查询
    enterprise = DaasEnterprise.s_col.find_one(
        {keyword_type: match_keyword},
        [
            DaasEnterprise.Field._id,
            DaasEnterprise.Field.name,
            DaasEnterprise.Field.socialCreditCode,
            DaasEnterprise.Field.regNumber,
        ]
    )
    if enterprise is None:
        return 0, Error.GET_DATA_FAIL, None, None

    # 企业事件查询
    query = {
        EnterpriseEvents.Field.nameId: enterprise[DaasEnterprise.Field._id]
    }
    if event_type:
        query.update({
            EnterpriseEvents.Field.eventType: event_type
        })

    sort = [
        (EnterpriseEvents.Field.eventDate, -1)
    ]

    events, total = query_mongo_paginate(EnterpriseEvents, query, None, sort, page=page_index, size=page_size)

    for event in events:
        event[EnterpriseEvents.Field.nameId] = name_id_to_la_id(event.pop(EnterpriseEvents.Field.nameId))
        # nameId处理
        if event.get(EnterpriseEvents.Field.foundEvent):
            estate_id = event[EnterpriseEvents.Field.foundEvent].get('estateId')
            if estate_id:
                event[EnterpriseEvents.Field.foundEvent]['estateId'] = name_id_to_la_id(estate_id)
        if event.get(EnterpriseEvents.Field.relocationEvent):
            move_out_estate_id = event[EnterpriseEvents.Field.relocationEvent].get('moveOutEstateId')
            if move_out_estate_id:
                event[EnterpriseEvents.Field.relocationEvent]['moveOutEstateId'] = name_id_to_la_id(move_out_estate_id)
            move_in_estate_id = event[EnterpriseEvents.Field.relocationEvent].get('moveInEstateId')
            if move_in_estate_id:
                event[EnterpriseEvents.Field.relocationEvent]['moveInEstateId'] = name_id_to_la_id(move_in_estate_id)
        if event.get(EnterpriseEvents.Field.investEvent):
            name_id = event[EnterpriseEvents.Field.investEvent].get('nameId')
            if name_id:
                event[EnterpriseEvents.Field.investEvent]['nameId'] = name_id_to_la_id(name_id)
        if event.get(EnterpriseEvents.Field.branchEvent):
            name_id = event[EnterpriseEvents.Field.branchEvent].get('nameId')
            if name_id:
                event[EnterpriseEvents.Field.branchEvent]['nameId'] = name_id_to_la_id(name_id)

    if events:
        result = {
            'dataList': events,
            'dataCount': len(events),
            'dataPage': page_index,
            'dataTotal': total
        }
        req_info = {
            'nameId': name_id_to_la_id(enterprise['_id'])
        }
        return 1, {}, result, req_info
    else:
        return 0, Error.GET_DATA_FAIL, None, None
