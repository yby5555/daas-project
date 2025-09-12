# -*- coding: utf-8 -*-
"""
    accommodation.py
    ~~~~~~~
    
    
    
    :author: YangYongKeng
    :copyright: (c) 2025, Tungee
    :date created: 2025-09-12
    :python version: 3.8
"""
from apps.constants.error_code import Error
from apps.model.culture_tourism.accommodation import Accommodation
from apps.utils.common import query_mongo_paginate
from apps.utils.id_helper import name_id_to_la_id


def logic_accommodation_search(form_data):
    """
    餐饮民宿搜索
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
    if form_data.get(Accommodation.Field.taName):
        query.update({
            Accommodation.Field.taName: {
                '$regex': form_data[Accommodation.Field.taName]
            }
        })
    # 旅宿类型
    if form_data.get(Accommodation.Field.taType):
        query.update({
            Accommodation.Field.taType: form_data[Accommodation.Field.taType]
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
            Accommodation.Field.foundTime: found_time_range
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
    if form_data.get(Accommodation.Field.operStatus):
        query.update({
            Accommodation.Field.operStatus: form_data[Accommodation.Field.operStatus]
        })

    # 返回字段
    fields = [
        Accommodation.Field.taName,
        Accommodation.Field.taType,
        Accommodation.Field.taLicenseNumber,
        Accommodation.Field.taPublishDate,
        Accommodation.Field.name,
        Accommodation.Field.nameId,
        Accommodation.Field.legalRepresentative,
        Accommodation.Field.foundTime,
        Accommodation.Field.regCapital,
        Accommodation.Field.address,
        Accommodation.Field.operStatus,
        Accommodation.Field.logo,
    ]

    sort = [
        (Accommodation.Field.isOperating, -1),
        (Accommodation.Field._id, 1),
    ]

    accommodations, total = query_mongo_paginate(
        Accommodation, query, fields, sort=sort,
        page=page_index,
        size=page_size,
    )

    for accommodation in accommodations:
        if accommodation.get(Accommodation.Field.nameId):
            accommodation[Accommodation.Field.nameId] = name_id_to_la_id(accommodation[Accommodation.Field.nameId])

    if accommodations:
        result = {
            'dataList': accommodations,
            'dataCount': len(accommodations),
            'dataPage': page_index,
            'dataTotal': total
        }
        return 1, {}, result, None

    return 0, Error.GET_DATA_FAIL, None, None
