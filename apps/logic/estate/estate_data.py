# -*- coding: utf-8 -*-
"""
    estate_data.py
    ~~~~~~~
    
    
    
    :author: YangYongKeng
    :copyright: (c) 2025, Tungee
    :date created: 2025-10-16
    :python version: 3.8
"""
import logging
import re

from apps.api_internal import Error
from apps.constants.common import ES_MAX_PAGE_SIZE, MAX_PAGE, TUNGEE_STATIC_URL
from apps.model.estate.estate import Estate
from apps.model.estate.estate_analysis import EstateAnalysis
from apps.model.estate.estate_enterprise import EstateEnterprise
from apps.utils.common import query_mongo_paginate
from apps.utils.id_helper import name_id_to_la_id, la_id_to_name_id


logger = logging.getLogger('default')


def logic_estate_type_stats():
    """
    楼宇大数据首页-类型统计

    Returns:

    """
    agg_result = Estate.s_col.aggregate([
        {
            "$group": {
                "_id": "$estatePropertyType",
                "count": {"$sum": "$estateEnterpriseCount"}
            }
        }
    ])
    agg_result = [
        {"key": each["_id"], "count": each["count"]}
        for each in agg_result
    ]

    return 1, None, agg_result, None


def logic_estate_theme_stats():
    """
    楼宇大数据首页-产业主题统计

    Returns:

    """
    agg_result = Estate.s_col.aggregate([
        {
            "$unwind": "$estateThemeList"
        },
        {
            "$group": {
                "_id": "$estateThemeList",
                "count": {"$sum": 1}
            }
        }
    ])
    agg_result = [
        {"key": each["_id"], "count": each["count"]}
        for each in agg_result
    ]

    return 1, None, agg_result, None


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
        Estate.Field.status: {'$nin': [0, 3]}  # 1,2,null
    })

    # 导出字段
    fields = [
        Estate.Field.estateName,
        Estate.Field.estateMainPicture,
        Estate.Field.estatePropertyType,
        Estate.Field.estateThemeList,
        Estate.Field.topIndustries,
        Estate.Field.estateAliasName,
        Estate.Field.estateAddress,
        Estate.Field.estateEnterpriseCount,
        Estate.Field.estateBuildingArea,
        Estate.Field.estateAverageRentPrice,
    ]

    estate_list, total = query_mongo_paginate(Estate, query, fields, sort=None, page=page_index, size=page_size, pop_id=False)
    for estate in estate_list:
        # 补充在地在册数量、在册企业数量
        estate_analysis = EstateAnalysis.s_col.find_one(
            estate[Estate.Field._id],
            [
                EstateAnalysis.Field.localRegisteredCount,
                EstateAnalysis.Field.registeredEnterpriseCount,
            ]
        )
        if estate_analysis:
            estate.update(estate_analysis)

        if estate.get(Estate.Field.estateMainPicture):
            estate[Estate.Field.estateMainPicture] = TUNGEE_STATIC_URL + estate[Estate.Field.estateMainPicture]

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
            Estate.Field.estateMainPicture,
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
            Estate.Field.estateLngAndLat,
        ]
    )

    if estate_details:
        # 补充在地在册数量、在册企业数量
        estate_analysis = EstateAnalysis.s_col.find_one(
            estate_details[Estate.Field._id],
            [
                EstateAnalysis.Field.localRegisteredCount,
                EstateAnalysis.Field.registeredEnterpriseCount,
            ]
        )
        if estate_analysis:
            estate_details.update(estate_analysis)

        if estate_details.get(Estate.Field.estateMainPicture):
            estate_details[Estate.Field.estateMainPicture] = TUNGEE_STATIC_URL + estate_details[Estate.Field.estateMainPicture]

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

    estate_analysis = EstateAnalysis.s_col.find_one(estate_id)

    if estate_analysis:
        estate_analysis.pop(EstateAnalysis.Field.yearbookStats, None)
        estate_analysis[EstateAnalysis.Field._id] = name_id_to_la_id(estate_analysis[EstateAnalysis.Field._id])
        return 1, {}, estate_analysis, None
    else:
        return 0, Error.GET_DATA_FAIL, None, None


def logic_estate_enterprise(estate_id, form_data):
    """
    楼宇大数据-办公企业

    Args:
        estate_id:
        form_data:

    Returns:

    """
    try:
        estate_id = la_id_to_name_id(estate_id)
    except:
        return 0, Error.PARAMS_ERROR, None, None

    # 验证翻页参数
    page_index = form_data.get('pageIndex', default=1, type=int)
    page_size = form_data.get('pageSize', default=10, type=int)
    try:
        assert 0 < page_index <= MAX_PAGE and 0 < page_size <= ES_MAX_PAGE_SIZE
    except AssertionError:
        return 0, Error.PARAMS_ERROR, None, None

    must_list = []

    # 入驻信息查询条件
    settle_must_list = [
        # 入驻楼盘
        {"term": {"estateList.estateId": estate_id}}
    ]

    # 入驻分类
    if form_data.get('settleType'):
        settle_type_mapping = {
            '在地在册': 'local_and_registered',
            '在册企业': 'registered_enterprise',
            '在地办公': 'operate_locally'
        }
        settle_type_value = settle_type_mapping.get(form_data['settleType'])
        if settle_type_value:
            settle_must_list.append(
                {"term": {"estateList.settleType": settle_type_value}}
            )

    # 入驻时间
    if form_data.get('settleTime'):
        min_date = form_data.get('settleTime', {}).get('min')
        max_date = form_data.get('settleTime', {}).get('max')
        date_range = {}
        if min_date:
            date_range['gte'] = min_date
        if max_date:
            date_range['lte'] = max_date
        settle_must_list.append(
            {"range": {"estateList.settleTime": date_range}}
        )

    # 楼盘入驻信息嵌套查询
    settle_nested_query = {
        "nested": {
            "path": "estateList",
            "query": {
                "bool": {
                    "must": settle_must_list
                }
            }
        }
    }
    must_list.append(settle_nested_query)

    # 办公地址-多级查询（允许筛选不是该入驻楼盘的办公地址）
    office_should_list = []
    if form_data.get('officeAddressList'):
        for office_level_list in form_data.get('officeAddressList', []):
            office_must = []
            for field, value in zip(
                    ['officeProvince', 'officeCity', 'officeDistrict'],
                    office_level_list
            ):
                office_must.append({
                    'term': {f'estateList.settleAddress.{field}': value}
                })
            office_should_list.append({"bool": {"must": office_must}})

    # 办公地址-详细地址
    if form_data.get('officeAddressValue'):
        for value in form_data.get('officeAddressValue', []):
            office_should_list.append(
                {"match_phrase": {"estateList.settleAddress.officeAddress": value}}
            )

    # 办公地址嵌套查询
    if office_should_list:
        office_nested_query = {
            "nested": {
                "path": "estateList",
                "query": {
                    "bool": {
                        "should": office_should_list
                    }
                }
            }
        }
        must_list.append(office_nested_query)

    # 注册地址-区域分级
    address_should_list = []
    if form_data.get(EstateEnterprise.Field.address):
        for address_level_list in form_data.get('addressList', []):
            address_must = []
            for field, value in zip(
                    ['province', 'city', 'district'],
                    address_level_list
            ):
                address_must.append({
                    'term': {f'address.{field}': value}
                })
            address_should_list.append({"bool": {"must": address_must}})

    # 注册地址-详细地址
    if form_data.get('addressValue'):
        for value in form_data.get('addressValue', []):
            address_should_list.append(
                {"match_phrase": {"address.value": value}}
            )

    if address_should_list:
        must_list.append({'bool': {'should': address_should_list}})

    # 最新工商地址变更时间
    if form_data.get(EstateEnterprise.Field.lastAddressChangeDate):
        min_date = form_data.get(EstateEnterprise.Field.lastAddressChangeDate, {}).get('min')
        max_date = form_data.get(EstateEnterprise.Field.lastAddressChangeDate, {}).get('max')
        date_range = {}
        if min_date:
            date_range['gte'] = min_date
        if max_date:
            date_range['lte'] = max_date
        must_list.append(
            {"range": {EstateEnterprise.Field.lastAddressChangeDate: date_range}}
        )

    # 营业状态
    if form_data.get(EstateEnterprise.Field.operStatus_v2):
        must_list.append({
            "term": {"operStatus_v2.first": form_data[EstateEnterprise.Field.operStatus_v2]}
        })

    # 注册时长
    if form_data.get(EstateEnterprise.Field.foundTime):
        min_date = form_data.get(EstateEnterprise.Field.foundTime, {}).get('min')
        max_date = form_data.get(EstateEnterprise.Field.foundTime, {}).get('max')
        date_range = {}
        if min_date:
            date_range['gte'] = min_date
        if max_date:
            date_range['lte'] = max_date
        must_list.append(
            {"range": {EstateEnterprise.Field.foundTime: date_range}}
        )

    # 注册资本
    if form_data.get(EstateEnterprise.Field.regCapitalRmb):
        min_value = form_data.get(EstateEnterprise.Field.regCapitalRmb, {}).get('min')
        max_value = form_data.get(EstateEnterprise.Field.regCapitalRmb, {}).get('max')
        value_range = {}
        if min_value:
            value_range['gte'] = min_value
        if max_value:
            value_range['lte'] = max_value
        must_list.append(
            {"range": {EstateEnterprise.Field.regCapitalRmb: value_range}}
        )

    # 所属行业
    if form_data.get('industryList'):
        industry_should_list = []
        for industry_level_list in form_data.get('industryList', []):
            industry_must = []
            for industry_level, value in zip(
                [
                    EstateEnterprise.Field.firstIndustriesV2,
                    EstateEnterprise.Field.secondIndustriesV2,
                    EstateEnterprise.Field.thirdIndustriesV2,
                    EstateEnterprise.Field.fourthIndustriesV2,
                ],
                industry_level_list
            ):
                industry_must.append(
                    {"term": {industry_level: value}}
                )
            if industry_must:
                industry_should_list.append({
                    "bool": {"must": industry_must}
                })
        if industry_should_list:
            must_list.append({"bool": {"should": industry_should_list}})

    # 是否经营异常（有经营异常:1,无经营异常:没有该字段）
    if EstateEnterprise.Field.isAnomaly in form_data:
        value = form_data[EstateEnterprise.Field.isAnomaly]
        if value == 1:
            must_list.append({"exists": {"field": EstateEnterprise.Field.isAnomaly}})
        elif value == 0:
            must_list.append({"bool": {"must_not": {"exists": {"field": EstateEnterprise.Field.isAnomaly}}}})

    # 榜单企业、规上企业
    for tag in [
        EstateEnterprise.Field.isSpecializedAndNew,
        EstateEnterprise.Field.isSpecializedAndNewGiant,
        EstateEnterprise.Field.isUnicornEnterprise,
        EstateEnterprise.Field.isGazelleEnterprise,
        EstateEnterprise.Field.isTopEnterprise,
        EstateEnterprise.Field.isManufacturing500,
        EstateEnterprise.Field.isFactory500,
        EstateEnterprise.Field.isPrivate500,
        EstateEnterprise.Field.isTopEconomic500,
        EstateEnterprise.Field.isGreenFactory,
        EstateEnterprise.Field.isGreenProduct,
        EstateEnterprise.Field.isManufacturingChamp,
        EstateEnterprise.Field.isTechInnovateModel,
        EstateEnterprise.Field.isEnterpriseTechCenter,
        EstateEnterprise.Field.isEaglet,
        EstateEnterprise.Field.isMakerSpace,
        EstateEnterprise.Field.isHighTechEnterprise,
        EstateEnterprise.Field.isTechnologySMEs,
        EstateEnterprise.Field.isInnovativeSMEnterprise,
        EstateEnterprise.Field.isAboveScaleIndustry,
        EstateEnterprise.Field.isAboveScaleService,
        EstateEnterprise.Field.isAboveScaleWholesaleRetail,
        EstateEnterprise.Field.isAboveScaleAccommodationCatering,
    ]:
        if tag in form_data:
            value = form_data[tag]
            if value == 1:
                must_list.append({"exists": {"field": tag}})
            elif value == 0:
                must_list.append({"bool": {"must_not": {"exists": {"field": tag}}}})

    # 企业名称
    if form_data.get(EstateEnterprise.Field.name):
        must_list.append(
            {
                "multi_match": {
                    "query": form_data[EstateEnterprise.Field.name],
                    "type": "phrase",
                    "fields": ["name", "name.short", "name.pinyin"]
                }
            }
        )

    # 构造查询条件
    query = {
        "bool": {
            "must": must_list
        }
    }
    logger.info(query)

    # 导出字段
    fields = [
        EstateEnterprise.Field.name,
        EstateEnterprise.Field.operStatus_v2,
        EstateEnterprise.Field.enterpriseScaleAlgValueV2,
        EstateEnterprise.Field.isSpecializedAndNew,
        EstateEnterprise.Field.isSpecializedAndNewGiant,
        EstateEnterprise.Field.isUnicornEnterprise,
        EstateEnterprise.Field.isGazelleEnterprise,
        EstateEnterprise.Field.isTopEnterprise,
        EstateEnterprise.Field.isManufacturing500,
        EstateEnterprise.Field.isFactory500,
        EstateEnterprise.Field.isPrivate500,
        EstateEnterprise.Field.isTopEconomic500,
        EstateEnterprise.Field.isGreenFactory,
        EstateEnterprise.Field.isGreenProduct,
        EstateEnterprise.Field.isManufacturingChamp,
        EstateEnterprise.Field.isTechInnovateModel,
        EstateEnterprise.Field.isEnterpriseTechCenter,
        EstateEnterprise.Field.isEaglet,
        EstateEnterprise.Field.isMakerSpace,
        EstateEnterprise.Field.isHighTechEnterprise,
        EstateEnterprise.Field.isTechnologySMEs,
        EstateEnterprise.Field.isInnovativeSMEnterprise,
        EstateEnterprise.Field.isAboveScaleIndustry,
        EstateEnterprise.Field.isAboveScaleService,
        EstateEnterprise.Field.isAboveScaleWholesaleRetail,
        EstateEnterprise.Field.isAboveScaleAccommodationCatering,
        EstateEnterprise.Field.regCapitalOrigin,
        EstateEnterprise.Field.foundTime,
        EstateEnterprise.Field.address,
        EstateEnterprise.Field.legalRepresentative,
        EstateEnterprise.Field.firstIndustriesV2,
        EstateEnterprise.Field.secondIndustriesV2,
        EstateEnterprise.Field.thirdIndustriesV2,
        EstateEnterprise.Field.fourthIndustriesV2,
        EstateEnterprise.Field.estateList
    ]

    # 排序条件
    sort = []

    search_params = {
        "from": (page_index - 1) * page_size,
        "size": page_size,
        "query": query,  # 查询条件
        "_source": fields,
        "sort": sort,  # 排序规则
        "aggs": dict(),  # 目前搜索没有聚合条件
        "track_total_hits": True,  # 返回的total使用真实total，否则超过1w时，结果返回的total是 大于等于(gte)10000
        "track_scores": True,  # 是否无论如何也进行评分(有排序条件的时候，是不会计算评分的，_score为空)
    }

    es_data = EstateEnterprise.es_connector.search(search_params)

    total = es_data["hits"]["total"]["value"]
    hits = es_data["hits"]["hits"]
    result_list = list()
    for hit in hits:
        result = hit['_source']
        result[EstateEnterprise.Field._id] = name_id_to_la_id(hit[EstateEnterprise.Field._id])

        # 提取入驻信息（智能建议）
        for estate in result.pop(EstateEnterprise.Field.estateList, []):
            if estate['estateId'] != estate_id:
                continue
            if estate.get('officeEstateSettleInInfo'):
                result['officeEstateSettleInInfo'] = estate['officeEstateSettleInInfo']
                if result['officeEstateSettleInInfo'].get('preAlterEstateId'):
                    result['officeEstateSettleInInfo']['preAlterEstateId'] = name_id_to_la_id(
                        result['officeEstateSettleInInfo']['preAlterEstateId']
                    )
            if estate.get('settleAddress'):
                result['settleAddress'] = estate['settleAddress']

        result_list.append(result)

    if result_list:
        return 1, {}, {
            'dataList': result_list,
            'dataCount': len(result_list),
            'dataPage': page_index,
            'dataTotal': total
        }, None

    return 0, Error.GET_DATA_FAIL, None, None


def logic_estate_yearbook(estate_id, form_data):
    """
    楼宇大数据-楼宇年鉴

    同一个所属楼盘id下：

        2025的存量企业列表 = 【在地在册+在册办公】列表

        2025的迁入企业列表 =[i for i in 历史迁入企业列表 if i in 存量企业列表]
        2025的新增企业列表 =[i for i in 历史新增企业列表 if i in存量企业列表]
        2025的迁出企业列表 =[i for i in 历史迁出企业列表 if date>=20250101  and date<=20251231]
        2025的灭失企业列表 =[i for i in 历史灭失企业列表 if date>=20250101  and date<=20251231]

    Args:
        estate_id:
        form_data:

    Returns:

    """
    try:
        estate_id = la_id_to_name_id(estate_id)
    except:
        return 0, Error.PARAMS_ERROR, None, None

    # 验证翻页参数
    page_index = form_data.get('pageIndex', default=1, type=int)
    page_size = form_data.get('pageSize', default=10, type=int)
    try:
        assert 0 < page_index <= MAX_PAGE and 0 < page_size <= ES_MAX_PAGE_SIZE
    except AssertionError:
        return 0, Error.PARAMS_ERROR, None, None

    # 必选参数
    filter_type = form_data.get('filterType', default='全部', type=str)
    year = form_data.get('year')

    try:
        assert filter_type in ['全部', '新增', '灭失', '迁入', '迁出']
        assert re.match(r'\d{4}', year)
    except:
        return 0, Error.PARAMS_ERROR, None, None

    # 导出字段
    fields = [
        EstateEnterprise.Field.name,
        EstateEnterprise.Field.operStatus_v2,
        EstateEnterprise.Field.enterpriseScaleAlgValueV2,
        EstateEnterprise.Field.isSpecializedAndNew,
        EstateEnterprise.Field.isSpecializedAndNewGiant,
        EstateEnterprise.Field.isUnicornEnterprise,
        EstateEnterprise.Field.isGazelleEnterprise,
        EstateEnterprise.Field.isTopEnterprise,
        EstateEnterprise.Field.isManufacturing500,
        EstateEnterprise.Field.isFactory500,
        EstateEnterprise.Field.isPrivate500,
        EstateEnterprise.Field.isTopEconomic500,
        EstateEnterprise.Field.isGreenFactory,
        EstateEnterprise.Field.isGreenProduct,
        EstateEnterprise.Field.isManufacturingChamp,
        EstateEnterprise.Field.isTechInnovateModel,
        EstateEnterprise.Field.isEnterpriseTechCenter,
        EstateEnterprise.Field.isEaglet,
        EstateEnterprise.Field.isMakerSpace,
        EstateEnterprise.Field.isHighTechEnterprise,
        EstateEnterprise.Field.isTechnologySMEs,
        EstateEnterprise.Field.isInnovativeSMEnterprise,
        EstateEnterprise.Field.isAboveScaleIndustry,
        EstateEnterprise.Field.isAboveScaleService,
        EstateEnterprise.Field.isAboveScaleWholesaleRetail,
        EstateEnterprise.Field.isAboveScaleAccommodationCatering,
        EstateEnterprise.Field.regCapitalOrigin,
        EstateEnterprise.Field.foundTime,
        EstateEnterprise.Field.address,
        EstateEnterprise.Field.legalRepresentative,
        EstateEnterprise.Field.firstIndustriesV2,
        EstateEnterprise.Field.secondIndustriesV2,
        EstateEnterprise.Field.thirdIndustriesV2,
        EstateEnterprise.Field.fourthIndustriesV2,
        EstateEnterprise.Field.estateList,
    ]

    # 年鉴筛选年份
    date_range = {
        'gte': f'{year}-01-01',
        'lte': f'{year}-12-31',
    }

    # 新增企业查询（历史新增+现存企业）
    found_query = {
        "bool": {
            "must": [
                # 历史新增
                {
                    "nested": {
                        "path": EstateEnterprise.Field.historyFoundList,
                        "query": {
                            "bool": {
                                "must": [
                                    {"range": {"historyFoundList.date": date_range}},
                                    {"term": {"historyFoundList.estateId": estate_id}},
                                ]
                            }
                        }
                    }
                },
                # 现存企业
                {
                    "nested": {
                        "path": "estateList",
                        "query": {
                            "term": {
                                "estateList.estateId": estate_id
                            }
                        }
                    }
                }
            ]
        }
    }

    # 灭失企业查询
    loss_query = {
        "nested": {
            "path": EstateEnterprise.Field.historyLossList,
            "query": {
                "bool": {
                    "must": [
                        {"range": {"historyLossList.date": date_range}},
                        {"term": {"historyLossList.estateId": estate_id}},
                    ]
                }
            }
        }
    }

    # 迁入企业查询（历史迁入+现存企业）
    settle_in_query = {
        "bool": {
            "must": [
                # 历史迁入
                {
                    "nested": {
                        "path": EstateEnterprise.Field.historySettleInList,
                        "query": {
                            "bool": {
                                "must": [
                                    {"range": {"historySettleInList.date": date_range}},
                                    {"term": {"historySettleInList.estateId": estate_id}},
                                ]
                            }
                        }
                    }
                },
                # 现存企业
                {
                    "nested": {
                        "path": "estateList",
                        "query": {
                            "term": {
                                "estateList.estateId": estate_id
                            }
                        }
                    }
                }
            ]
        }
    }

    # 迁出企业查询
    move_out_query = {
        "nested": {
            "path": EstateEnterprise.Field.historyMoveOutList,
            "query": {
                "bool": {
                    "must": [
                        {"range": {"historyMoveOutList.date": date_range}},
                        {"term": {"historyMoveOutList.estateId": estate_id}},
                    ]
                }
            }
        }
    }

    # 构造查询条件
    if filter_type == '新增':
        query = found_query
        fields.append(EstateEnterprise.Field.historyFoundList)
    elif filter_type == '灭失':
        query = loss_query
        fields.append(EstateEnterprise.Field.historyLossList)
    elif filter_type == '迁入':
        query = settle_in_query
        fields.append(EstateEnterprise.Field.historySettleInList)
    elif filter_type == '迁出':
        query = move_out_query
        fields.append(EstateEnterprise.Field.historyMoveOutList)
    else:
        query = {
            "bool": {
                "should": [
                    found_query,
                    loss_query,
                    settle_in_query,
                    move_out_query
                ]
            }
        }
        fields.extend([
            EstateEnterprise.Field.historyFoundList,
            EstateEnterprise.Field.historyLossList,
            EstateEnterprise.Field.historySettleInList,
            EstateEnterprise.Field.historyMoveOutList,
        ])

    logger.info(query)

    # 排序条件
    sort = []

    search_params = {
        "from": (page_index - 1) * page_size,
        "size": page_size,
        "query": query,  # 查询条件
        "_source": fields,
        "sort": sort,  # 排序规则
        "aggs": dict(),  # 目前搜索没有聚合条件
        "track_total_hits": True,  # 返回的total使用真实total，否则超过1w时，结果返回的total是 大于等于(gte)10000
        "track_scores": True,  # 是否无论如何也进行评分(有排序条件的时候，是不会计算评分的，_score为空)
    }

    es_data = EstateEnterprise.es_connector.search(search_params)

    total = es_data["hits"]["total"]["value"]
    hits = es_data["hits"]["hits"]
    result_list = list()
    for hit in hits:
        result = hit['_source']
        result[EstateEnterprise.Field._id] = name_id_to_la_id(hit[EstateEnterprise.Field._id])
        result_list.append(result)

    if result_list:
        return 1, {}, {
            'dataList': result_list,
            'dataCount': len(result_list),
            'dataPage': page_index,
            'dataTotal': total
        }, None

    return 0, Error.GET_DATA_FAIL, None, None


def logic_estate_yearbook_stats(estate_id, args):
    """
    楼宇大数据-楼宇年鉴-年鉴统计

    同一个所属楼盘id下：

        2025的存量企业列表 = 【在地在册+在册办公】列表

        2025的迁入企业列表 =[i for i in 历史迁入企业列表 if i in 存量企业列表]
        2025的新增企业列表 =[i for i in 历史新增企业列表 if i in存量企业列表]
        2025的迁出企业列表 =[i for i in 历史迁出企业列表 if date>=20250101  and date<=20251231]
        2025的灭失企业列表 =[i for i in 历史灭失企业列表 if date>=20250101  and date<=20251231]

    Args:
        estate_id:
        args:

    Returns:

    """
    try:
        estate_id = la_id_to_name_id(estate_id)
    except:
        return 0, Error.PARAMS_ERROR, None, None

    # 必选参数
    filter_type = args.get('filterType', default='全部', type=str)
    try:
        assert filter_type in ['全部', '新增', '灭失', '迁入', '迁出']
    except:
        return 0, Error.PARAMS_ERROR, None, None

    analysis = EstateAnalysis.s_col.find_one(estate_id, [EstateAnalysis.Field.yearbookStats])
    if not analysis:
        return 0, Error.GET_DATA_FAIL, None, None

    result = None
    for stats in analysis.get(EstateAnalysis.Field.yearbookStats, []):
        if stats['type'] == filter_type:
            result = stats['yearStats']
            break
    if result:
        return 1, {}, result, None

    return 0, Error.GET_DATA_FAIL, None, None


def logic_estate_yearbook_stats_es(estate_id, args):
    """
    楼宇大数据-楼宇年鉴-年鉴统计

    同一个所属楼盘id下：

        2025的存量企业列表 = 【在地在册+在册办公】列表

        2025的迁入企业列表 =[i for i in 历史迁入企业列表 if i in 存量企业列表]
        2025的新增企业列表 =[i for i in 历史新增企业列表 if i in存量企业列表]
        2025的迁出企业列表 =[i for i in 历史迁出企业列表 if date>=20250101  and date<=20251231]
        2025的灭失企业列表 =[i for i in 历史灭失企业列表 if date>=20250101  and date<=20251231]

    Args:
        estate_id:
        args:

    Returns:

    """
    try:
        estate_id = la_id_to_name_id(estate_id)
    except:
        return 0, Error.PARAMS_ERROR, None, None

    # 必选参数
    filter_type = args.get('filterType', default='全部', type=str)
    try:
        assert filter_type in ['全部', '新增', '灭失', '迁入', '迁出']
    except:
        return 0, Error.PARAMS_ERROR, None, None

    # 新增企业查询（历史新增+现存企业）
    found_query = {
        "bool": {
            "must": [
                # 历史新增
                {
                    "nested": {
                        "path": EstateEnterprise.Field.historyFoundList,
                        "query": {
                            "bool": {
                                "must": [
                                    {"term": {"historyFoundList.estateId": estate_id}},
                                ]
                            }
                        }
                    }
                },
                # 现存企业
                {
                    "nested": {
                        "path": "estateList",
                        "query": {
                            "term": {
                                "estateList.estateId": estate_id
                            }
                        }
                    }
                }
            ]
        }
    }

    # 灭失企业查询
    loss_query = {
        "nested": {
            "path": EstateEnterprise.Field.historyLossList,
            "query": {
                "bool": {
                    "must": [
                        {"term": {"historyLossList.estateId": estate_id}},
                    ]
                }
            }
        }
    }

    # 迁入企业查询（历史迁入+现存企业）
    settle_in_query = {
        "bool": {
            "must": [
                # 历史迁入
                {
                    "nested": {
                        "path": EstateEnterprise.Field.historySettleInList,
                        "query": {
                            "bool": {
                                "must": [
                                    {"term": {"historySettleInList.estateId": estate_id}},
                                ]
                            }
                        }
                    }
                },
                # 现存企业
                {
                    "nested": {
                        "path": "estateList",
                        "query": {
                            "term": {
                                "estateList.estateId": estate_id
                            }
                        }
                    }
                }
            ]
        }
    }

    # 迁出企业查询
    move_out_query = {
        "nested": {
            "path": EstateEnterprise.Field.historyMoveOutList,
            "query": {
                "bool": {
                    "must": [
                        {"term": {"historyMoveOutList.estateId": estate_id}},
                    ]
                }
            }
        }
    }

    # 构造查询条件
    if filter_type == '新增':
        query = found_query
    elif filter_type == '灭失':
        query = loss_query
    elif filter_type == '迁入':
        query = settle_in_query
    elif filter_type == '迁出':
        query = move_out_query
    else:
        query = {
            "bool": {
                "should": [
                    found_query,
                    loss_query,
                    settle_in_query,
                    move_out_query
                ]
            }
        }

    # 运行时字段
    painless_script = f"""
        String targetEid = '{estate_id}'; // 占位符2：替换为实际的 estate_id
        String filterType = '{filter_type}'; // 占位符3：替换为 新增/灭失/迁入/迁出/全部
    """ + """
        // 1. 校验现存企业（新增/迁入需用到）
        boolean hasEstate = params._source.estateList?.stream().anyMatch(e -> targetEid.equals(e?.estateId));

        ZonedDateTime min = ZonedDateTime.of(1970,1,1,0,0,0,0, ZoneOffset.UTC);
        ZonedDateTime max = ZonedDateTime.of(2100,12,31,23,59,59,0, ZoneOffset.UTC);

        // 2. 按 filterType 处理对应列表
        if (filterType == "新增" || filterType == "全部") {
          // 新增相关：historyFoundList + 现存企业校验
          if (params._source.historyFoundList != null) {
            for (def item : params._source.historyFoundList) {
              if (item != null && targetEid.equals(item.estateId) && hasEstate) {
                ZonedDateTime date = ZonedDateTime.parse(item.date + "T00:00:00Z");
                emit((long)date.getYear());
              }
            }
          }
        }

        if (filterType == "灭失" || filterType == "全部") {
          // 灭失相关：historyLossList（无需现存企业校验）
          if (params._source.historyLossList != null) {
            for (def item : params._source.historyLossList) {
              if (item != null && targetEid.equals(item.estateId)) {
                ZonedDateTime date = ZonedDateTime.parse(item.date + "T00:00:00Z");
                emit((long)date.getYear());
              }
            }
          }
        }

        if (filterType == "迁入" || filterType == "全部") {
          // 迁入相关：historySettleInList + 现存企业校验
          if (params._source.historySettleInList != null) {
            for (def item : params._source.historySettleInList) {
              if (item != null && targetEid.equals(item.estateId) && hasEstate) {
                ZonedDateTime date = ZonedDateTime.parse(item.date + "T00:00:00Z");
                emit((long)date.getYear());
              }
            }
          }
        }

        if (filterType == "迁出" || filterType == "全部") {
          // 迁出相关：historyMoveOutList（无需现存企业校验）
          if (params._source.historyMoveOutList != null) {
            for (def item : params._source.historyMoveOutList) {
              if (item != null && targetEid.equals(item.estateId)) {
                ZonedDateTime date = ZonedDateTime.parse(item.date + "T00:00:00Z");
                emit((long)date.getYear());
              }
            }
          }
        }
    """

    # es7.11以后
    runtime_mappings = {
        "target_year": {
            "type": "long",
            "script": painless_script
        }
    }

    # 聚合统计
    aggs = {
        "year_stats": {
            "terms": {
                "field": "target_year",
                # "size": 20,  # 覆盖所有可能年份
                "order": {"_key": "desc"} # 按年份升序
            },
            # 可选：统计父文档数（去重），不需要可删除
            "aggs": {
                "unique_enterprises": {
                  "cardinality": {"field": "_id"}
                }
            }
        }
    }

    # 排序条件
    sort = []

    search_params = {
        "size": 0,
        "query": query,  # 查询条件
        "sort": sort,  # 排序规则
        "runtime_mappings": runtime_mappings,
        "aggs": aggs,  # 目前搜索没有聚合条件
        "track_total_hits": True,  # 返回的total使用真实total，否则超过1w时，结果返回的total是 大于等于(gte)10000
        "track_scores": True,  # 是否无论如何也进行评分(有排序条件的时候，是不会计算评分的，_score为空)
    }

    logger.info(search_params)

    es_data = EstateEnterprise.es_connector.search(search_params)
    buckets = es_data["aggregations"]["year_stats"]["buckets"]
    result = list()
    for bucket in buckets:
        key = bucket["key"]
        # 取去重后的值
        count = bucket["unique_enterprises"]["value"]
        result.append({
            'key': key,
            'count': count,
        })

    if result:
        return 1, {}, result, None

    return 0, Error.GET_DATA_FAIL, None, None
