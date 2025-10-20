# -*- coding: utf-8 -*-
"""
    estate_data.py
    ~~~~~~~
    
    
    
    :author: YangYongKeng
    :copyright: (c) 2025, Tungee
    :date created: 2025-10-16
    :python version: 3.8
"""
from apps.api_internal import Error
from apps.model.estate.estate import Estate
from apps.utils.common import query_mongo_paginate
from apps.utils.id_helper import name_id_to_la_id, la_id_to_name_id


def logic_estate_list(keyword, address, property_type, industry_theme, page_index, page_size):
    """
    楼宇大数据列表页查询
    Args:
        keyword:
        address:
        property_type:
        industry_theme:
        page_index:
        page_size:

    Returns:

    """
    query = {}
    if keyword:
        query.update({
            "$or": [
                {Estate.Field.estateName: {"$regex": keyword, "$options": "i"}},
                {Estate.Field.estateAliasName: {"$regex": keyword, "$options": "i"}}
            ]
        })
    if address:
        address_parts = address.split(',')
        if len(address_parts) == 1:
            query.update(
                {'estateAddress.province': address_parts[0]}
            )
        elif len(address_parts) == 2:
            query.update(
                {
                    'estateAddress.province': address_parts[0],
                    'estateAddress.city': address_parts[1],
                }
            )
        elif len(address_parts) == 3:
            query.update(
                {
                    'estateAddress.province': address_parts[0],
                    'estateAddress.city': address_parts[1],
                    'estateAddress.district': address_parts[2],
                }
            )
    if property_type:
        query.update(
            {Estate.Field.estatePropertyType: property_type}
        )
    if industry_theme:
        query.update(
            {Estate.Field.estateThemeList: industry_theme}
        )

    # 需要对入驻企业为0，且状态为未发布的进行过滤
    query.update({
        # 入驻企业不为0
        Estate.Field.estateEnterpriseCount: {'$ne': 0},
        # 状态为手工录入或已发布
        Estate.Field.status: {'$in': [1, 2]}
    })

    # 导出字段
    fields = [
        Estate.Field.estateName,
        Estate.Field.estatePropertyType,
        Estate.Field.estateThemeList,
        Estate.Field.topIndustries,
        Estate.Field.estateAliasName,
        Estate.Field.estateAddress,
        Estate.Field.estateEnterpriseCount,
        Estate.Field.estateBuildingArea,
        Estate.Field.estateAverageRentPrice,
        # TODO: 补充在地在册、在册企业
    ]

    total, estate_list = query_mongo_paginate(Estate, query, fields, sort=None, page=page_index, size=page_size, pop_id=False)
    for estate in estate_list:
        estate[Estate.Field._id] = name_id_to_la_id(estate[Estate.Field._id])

    if estate_list:
        return 1, None, {
            'dataList': estate_list,
            'dataCount': len(estate_list),
            'dataPage': page_index,
            'dataTotal': total
        }, None

    return 0, Error.GET_DATA_FAIL, None, None


def logic_estate_details(estate_id):
    """
    楼宇大数据详情页
    Args:
        estate_id:

    Returns:

    """
    try:
        estate_id = la_id_to_name_id(estate_id)
    except:
        return 0, Error.PARAMS_ERROR, None, None

    estate_details = Estate.s_col.find_one(
        estate_id,
        [
            Estate.Field.estateName,
            Estate.Field.estatePropertyType,
            Estate.Field.estateThemeList,
            Estate.Field.topIndustries,
            Estate.Field.estateAliasName,
            Estate.Field.estateBuildingArea,
            Estate.Field.estateAverageRentPrice,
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
            Estate.Field.estateDesc,
            Estate.Field.aroundFacilities,
            # TODO: 补充在地在册、在册企业
        ]
    )

    if estate_details:
        estate_details[Estate.Field._id] = name_id_to_la_id(estate_details[Estate.Field._id])
        return 1, {}, estate_details, None
    else:
        return 0, Error.GET_DATA_FAIL, None, None
