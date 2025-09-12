# -*- coding: utf-8 -*-
"""
    travel_agency.py
    ~~~~~~~
    
    
    
    :author: YangYongKeng
    :copyright: (c) 2025, Tungee
    :date created: 2025-09-12
    :python version: 3.8
"""
from apps.constants.error_code import Error
from apps.utils.common import query_mongo_paginate

from apps.model.culture_tourism.travel_agency import TravelAgency
from apps.utils.id_helper import name_id_to_la_id


def logic_travel_agency_search(form_data):
    """
    出境游搜索
    Args:
        form_data:

    Returns:

    """
    # 翻页参数
    page_index = form_data.get('pageIndex', default=1, type=int)
    page_size = form_data.get('pageSize', default=10, type=int)

    # 构造查询条件
    query = {}
    # 名称
    if form_data.get(TravelAgency.Field.taName):
        query.update({
            TravelAgency.Field.taName: {
                '$regex': form_data[TravelAgency.Field.taName]
            }
        })
    # 所在地区
    if form_data.get('address'):
        for field, value in zip(
            ['province', 'city', 'district'],
            form_data['address'].split(',')
        ):
            query.update({
                f'address.{field}': value
            })
    # 注册时长
    found_time_range = {}
    if form_data.get('foundTimeBegin'):
        found_time_range['$gte'] = form_data['foundTimeBegin']
    if form_data.get('foundTimeEnd'):
        found_time_range['$lte'] = form_data['foundTimeEnd']
    if found_time_range:
        query.update({
            TravelAgency.Field.foundTime: found_time_range
        })
    # 注册资本
    reg_capital_range = {}
    if form_data.get('regCapitalMin'):
        reg_capital_range['$gte'] = form_data.get('regCapitalMin', type=int)
    if form_data.get('regCapitalMax'):
        reg_capital_range['$lte'] = form_data.get('regCapitalMax', type=int)
    if reg_capital_range:
        query.update({
            'regCapital.value': reg_capital_range
        })
    # 营业状态
    if form_data.get(TravelAgency.Field.operStatus):
        query.update({
            TravelAgency.Field.operStatus: form_data[TravelAgency.Field.operStatus]
        })

    # 返回字段
    fields = [
        TravelAgency.Field.taName,
        TravelAgency.Field.taLicenseNumber,
        TravelAgency.Field.taPublishDate,
        TravelAgency.Field.englishName,
        TravelAgency.Field.name,
        TravelAgency.Field.nameId,
        TravelAgency.Field.legalRepresentative,
        TravelAgency.Field.foundTime,
        TravelAgency.Field.regCapital,
        TravelAgency.Field.operStatus,
        TravelAgency.Field.address,
        TravelAgency.Field.annualTurnoverAlgValue,
        TravelAgency.Field.businessTags,
        TravelAgency.Field.logo,
    ]

    sort = [
        (TravelAgency.Field.isOperating, -1),
        (TravelAgency.Field._id, 1),
    ]

    travel_agencies, total = query_mongo_paginate(
        TravelAgency, query, fields, sort=sort,
        page=page_index,
        size=page_size,
    )

    for travel_agency in travel_agencies:
        if travel_agency.get(TravelAgency.Field.nameId):
            travel_agency[TravelAgency.Field.nameId] = name_id_to_la_id(travel_agency[TravelAgency.Field.nameId])

    if travel_agencies:
        result = {
            'dataList': travel_agencies,
            'dataCount': len(travel_agencies),
            'dataPage': page_index,
            'dataTotal': total
        }
        return 1, {}, result, None

    return 0, Error.GET_DATA_FAIL, None, None
