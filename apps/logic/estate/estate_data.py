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


def logic_estate_analysis(estate_id):
    """
    楼宇大数据详情页-楼宇分析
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
            # TODO: 补充在地在册、在册企业
            Estate.Field.estateListEnterpriseStats,
            Estate.Field.estateTopIndustriesDistributionStats,
            Estate.Field.estateRegCapitalDistributionStats,
            Estate.Field.estateRegDurationDistributionStats,
            Estate.Field.estateActiveEnterpriseStats,
            Estate.Field.estateOpenEnterpriseStats,
        ]
    )

    if estate_details:
        list_enterprise_register_set = set()
        list_enterprise_office_set = set()

        # 榜单企业、规上企业
        for stats in estate_details.get(Estate.Field.estateListEnterpriseStats, []):
            register_ids = stats.pop('enterpriseIds', [])
            office_ids = stats.pop('officeAddressIds', [])
            if stats['type'] in [
                '高新企业',
                '科技型中小企业',
                '专精特新中小企业',
                '专精特新小巨人',
                '瞪羚',
                '独角兽',
            ]:
                list_enterprise_register_set.update(register_ids)
                list_enterprise_office_set.update(office_ids)

            register_count = len(register_ids)
            office_count = len(office_ids)

            stats['register'] = register_count
            stats['office'] = office_count
            stats['total'] = register_count + office_count

        # 行业分布
        for stats in estate_details.get(Estate.Field.estateTopIndustriesDistributionStats, []):
            register_count = len(stats.pop('enterpriseIds', []))
            office_count = len(stats.pop('officeAddressIds', []))

            stats['register'] = register_count
            stats['office'] = office_count
            stats['total'] = register_count + office_count

        # 注册资本分布
        for stats in estate_details.get(Estate.Field.estateRegCapitalDistributionStats, []):
            register_count = len(stats.pop('enterpriseIds', []))
            office_count = len(stats.pop('officeAddressIds', []))

            stats['register'] = register_count
            stats['office'] = office_count
            stats['total'] = register_count + office_count

        # 企业年龄分布
        for stats in estate_details.get(Estate.Field.estateRegDurationDistributionStats, []):
            register_count = len(stats.pop('enterpriseIds', []))
            office_count = len(stats.pop('officeAddressIds', []))

            stats['register'] = register_count
            stats['office'] = office_count
            stats['total'] = register_count + office_count

        # 类型企业占比情况
        active_enterprise_stats = estate_details.pop(Estate.Field.estateActiveEnterpriseStats, {})
        operating_enterprise_stats = estate_details.pop(Estate.Field.estateOpenEnterpriseStats, {})
        estate_details['estateTypeEnterpriseStats'] = [
            {
                'type': '榜单型企业',
                'register': len(list_enterprise_register_set),
                'office': len(list_enterprise_office_set),
                'total': len(list_enterprise_register_set.union(list_enterprise_office_set))
            },
            {
                'type': '活跃型企业',
                'register': len(active_enterprise_stats.get('enterpriseIds', [])),
                'office': len(active_enterprise_stats.get('officeAddressIds', [])),
                'total': len(active_enterprise_stats.get('enterpriseIds', [])) + len(active_enterprise_stats.get('officeAddressIds', [])),
            },
            {
                'type': '现存存量企业（在营）',
                'register': len(operating_enterprise_stats.get('enterpriseIds', [])),
                'office': len(operating_enterprise_stats.get('officeAddressIds', [])),
                'total': len(operating_enterprise_stats.get('enterpriseIds', [])) + len(operating_enterprise_stats.get('officeAddressIds', [])),
            }
        ]

        estate_details[Estate.Field._id] = name_id_to_la_id(estate_details[Estate.Field._id])
        return 1, {}, estate_details, None
    else:
        return 0, Error.GET_DATA_FAIL, None, None
