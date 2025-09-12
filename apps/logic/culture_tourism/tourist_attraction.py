# -*- coding: utf-8 -*-
"""
    tourist_attraction.py
    ~~~~~~~
    
    
    
    :author: YangYongKeng
    :copyright: (c) 2025, Tungee
    :date created: 2025-09-11
    :python version: 3.8
"""
from apps.api_internal import Error
from apps.constants.common import TUNGEE_STATIC_URL
from apps.model.culture_tourism.attraction_details import AttractionDetails
from apps.model.culture_tourism.tourist_attraction import TouristAttraction
from apps.utils.common import query_mongo_paginate
from apps.utils.id_helper import la_id_to_name_id, name_id_to_la_id


def logic_scenic_area_search(form_data):
    """
    旅游景区查询
    Args:
        form_data:

    Returns:

    """
    # 翻页参数
    page_index = form_data.get('pageIndex', default=1, type=int)
    page_size = form_data.get('pageSize', default=10, type=int)

    # 构造查询条件
    query = {}
    if form_data.get(TouristAttraction.Field.taName):
        query.update({
            TouristAttraction.Field.taName: {
                '$regex': form_data[TouristAttraction.Field.taName]
            }
        })
    if form_data.get(TouristAttraction.Field.taCategory):
        query.update({
            TouristAttraction.Field.taCategory: form_data[TouristAttraction.Field.taCategory]
        })
    if form_data.get(TouristAttraction.Field.taProvince):
        query.update({
            TouristAttraction.Field.taProvince: form_data[TouristAttraction.Field.taProvince]
        })
    if form_data.get(TouristAttraction.Field.taCity):
        query.update({
            TouristAttraction.Field.taCity: form_data[TouristAttraction.Field.taCity]
        })

    # 限定国标景区
    query.update({TouristAttraction.Field.taType: "国标景区"})

    # 返回字段
    fields = [
        TouristAttraction.Field.taName,
        TouristAttraction.Field.taCategory,
        TouristAttraction.Field.taProvince,
        TouristAttraction.Field.taCity,
        TouristAttraction.Field.taRegion,
        TouristAttraction.Field.taEvaluationYear,
        TouristAttraction.Field.taPublishDate,
        TouristAttraction.Field.taOperatingEntity,
        TouristAttraction.Field.taImage,
        TouristAttraction.Field.taImageLink,
        TouristAttraction.Field.taBatchNumber,
    ]

    sort = [
        (TouristAttraction.Field.hasImage, -1),
        (TouristAttraction.Field.score, -1),
        (TouristAttraction.Field._id, 1),
    ]

    attractions, total = query_mongo_paginate(
        TouristAttraction, query, fields, sort=sort,
        page=page_index,
        size=page_size,
        pop_id=False
    )

    for attraction in attractions:
        attraction[TouristAttraction.Field._id] = name_id_to_la_id(attraction[TouristAttraction.Field._id])

        if attraction.get(TouristAttraction.Field.taImage):
            attraction[TouristAttraction.Field.taImage] = TUNGEE_STATIC_URL + attraction[TouristAttraction.Field.taImage]

        if attraction.get(TouristAttraction.Field.taOperatingEntity):
            for entity in attraction[TouristAttraction.Field.taOperatingEntity]:
                if entity.get('nameId'):
                    entity['nameId'] = name_id_to_la_id(entity['nameId'])

    if attractions:
        result = {
            'dataList': attractions,
            'dataCount': len(attractions),
            'dataPage': page_index,
            'dataTotal': total
        }
        return 1, {}, result, None

    return 0, Error.GET_DATA_FAIL, None, None


def logic_scenic_area_details(attraction_id):
    """
    旅游景区详情
    Args:
        attraction_id:

    Returns:

    """
    try:
        attraction_id = la_id_to_name_id(attraction_id)
    except:
        return 0, Error.PARAMS_ERROR, None, None

    attraction = TouristAttraction.s_col.find_one(
        attraction_id,
        [
            TouristAttraction.Field.taName,
            TouristAttraction.Field.taType,
            TouristAttraction.Field.taBatchNumber,
        ]
    )

    details = AttractionDetails.s_col.find_one(
        attraction_id,
        [
            AttractionDetails.Field.taName,
            AttractionDetails.Field.taAddress,
            AttractionDetails.Field.taLandArea,
            AttractionDetails.Field.taBuildingArea,
            AttractionDetails.Field.taFeatures,
            AttractionDetails.Field.taAttractions,
            AttractionDetails.Field.taOperatingEntity,
            AttractionDetails.Field.taCultureValues,
            AttractionDetails.Field.taIntroduction,
            AttractionDetails.Field.taPlanning,
        ]
    )

    if attraction:
        # 补充详情
        if details:
            attraction.update(details)

        attraction[TouristAttraction.Field._id] = name_id_to_la_id(attraction[TouristAttraction.Field._id])

        if attraction.get(TouristAttraction.Field.taOperatingEntity):
            for entity in attraction[TouristAttraction.Field.taOperatingEntity]:
                if entity.get('nameId'):
                    entity['nameId'] = name_id_to_la_id(entity['nameId'])

        return 1, {}, attraction, None
    else:
        return 0, Error.GET_DATA_FAIL, None, None


def logic_countryside_search(form_data):
    """
    乡村查询
    Args:
        form_data:

    Returns:

    """
    # 翻页参数
    page_index = form_data.get('pageIndex', default=1, type=int)
    page_size = form_data.get('pageSize', default=10, type=int)

    # 构造查询条件
    query = {}
    if form_data.get(TouristAttraction.Field.taName):
        query.update({
            TouristAttraction.Field.taName: {
                '$regex': form_data[TouristAttraction.Field.taName]
            }
        })
    if form_data.get(TouristAttraction.Field.taBatchNumber):
        query.update({
            TouristAttraction.Field.taBatchNumber: form_data[TouristAttraction.Field.taBatchNumber]
        })
    if form_data.get(TouristAttraction.Field.taProvince):
        query.update({
            TouristAttraction.Field.taProvince: form_data[TouristAttraction.Field.taProvince]
        })
    if form_data.get(TouristAttraction.Field.taCity):
        query.update({
            TouristAttraction.Field.taCity: form_data[TouristAttraction.Field.taCity]
        })

    # 限定乡村旅游
    query.update({TouristAttraction.Field.taType: "乡村旅游"})

    # 返回字段
    fields = [
        TouristAttraction.Field.taName,
        TouristAttraction.Field.taBatchNumber,
        TouristAttraction.Field.taLicenseNumber,
        TouristAttraction.Field.taProvince,
        TouristAttraction.Field.taCity,
        TouristAttraction.Field.taRegion,
        TouristAttraction.Field.taEvaluationYear,
        TouristAttraction.Field.taPublishDate,
        TouristAttraction.Field.taImage,
        TouristAttraction.Field.taImageLink,
    ]

    sort = [
        (TouristAttraction.Field.hasImage, -1),
        (TouristAttraction.Field.score, -1),
        (TouristAttraction.Field._id, 1),
    ]

    attractions, total = query_mongo_paginate(
        TouristAttraction, query, fields, sort=sort,
        page=page_index,
        size=page_size,
        pop_id=False
    )

    for attraction in attractions:
        attraction[TouristAttraction.Field._id] = name_id_to_la_id(attraction[TouristAttraction.Field._id])

        if attraction.get(TouristAttraction.Field.taImage):
            attraction[TouristAttraction.Field.taImage] = TUNGEE_STATIC_URL + attraction[TouristAttraction.Field.taImage]

    if attractions:
        result = {
            'dataList': attractions,
            'dataCount': len(attractions),
            'dataPage': page_index,
            'dataTotal': total
        }
        return 1, {}, result, None

    return 0, Error.GET_DATA_FAIL, None, None


def logic_countryside_details(attraction_id):
    """
    乡村详情
    Args:
        attraction_id:

    Returns:

    """
    try:
        attraction_id = la_id_to_name_id(attraction_id)
    except:
        return 0, Error.PARAMS_ERROR, None, None

    attraction = TouristAttraction.s_col.find_one(
        attraction_id,
        [
            TouristAttraction.Field.taName,
            TouristAttraction.Field.taBatchNumber,
            TouristAttraction.Field.taLicenseNumber,
        ]
    )

    details = AttractionDetails.s_col.find_one(
        attraction_id,
        [
            AttractionDetails.Field.taAddress,
            AttractionDetails.Field.taProvince,
            AttractionDetails.Field.taCity,
            AttractionDetails.Field.taDistrict,
            AttractionDetails.Field.taLandArea,
            AttractionDetails.Field.taIntroduction,
            AttractionDetails.Field.taPlanning,
        ]
    )

    if attraction:
        # 补充详情
        if details:
            attraction.update(details)
        attraction[TouristAttraction.Field._id] = name_id_to_la_id(attraction[TouristAttraction.Field._id])
        return 1, {}, attraction, None
    else:
        return 0, Error.GET_DATA_FAIL, None, None
