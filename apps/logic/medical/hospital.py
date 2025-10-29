# -*- coding: utf-8 -*-
"""
    hospital.py
    ~~~~~~~
    
    
    
    :author: YangYongKeng
    :copyright: (c) 2025, Tungee
    :date created: 2025-10-28
    :python version: 3.8
"""
from apps.api_internal import Error
from apps.model.medical.hospital import Hospital
from apps.model.medical.hospital_operating_entity import HospitalOperatingEntity
from apps.utils.common import query_mongo_paginate
from apps.utils.id_helper import name_id_to_la_id, la_id_to_name_id


def logic_hospital_search(form_data):
    """
    医疗大数据-医院查询

    Args:
        form_data:

    Returns:

    """
    # 翻页参数
    page_index = form_data.get('pageIndex', default=1, type=int)
    page_size = form_data.get('pageSize', default=10, type=int)

    # 构造查询条件
    query = {}

    # 关键词（医院名称）
    if form_data.get(Hospital.Field.hospitalName):
        query.update({
            '$or': [
                {
                    Hospital.Field.hospitalName: {
                        '$regex': form_data[Hospital.Field.hospitalName]
                    }
                },
                {
                    Hospital.Field.hospitalIntroduction: {
                        '$regex': form_data[Hospital.Field.hospitalName]
                    }
                }
            ]
        })

    # 医院类型
    if form_data.get(Hospital.Field.hospitalType):
        query.update({
            Hospital.Field.hospitalType: form_data[Hospital.Field.hospitalType]
        })

    # 医院等级
    if form_data.get(Hospital.Field.hospitalLevel):
        query.update({
            Hospital.Field.hospitalLevel: form_data[Hospital.Field.hospitalLevel]
        })

    # 专业类型
    if form_data.get(Hospital.Field.hospitalProfessionalType):
        query.update({
            Hospital.Field.hospitalProfessionalType: form_data[Hospital.Field.hospitalProfessionalType]
        })

    # 所在地区
    if form_data.get(Hospital.Field.hospitalProvince):
        query.update({
            Hospital.Field.hospitalProvince: form_data[Hospital.Field.hospitalProvince]
        })
    if form_data.get(Hospital.Field.hospitalCity):
        query.update({
            Hospital.Field.hospitalCity: form_data[Hospital.Field.hospitalCity]
        })
    if form_data.get(Hospital.Field.hospitalDistrict):
        query.update({
            Hospital.Field.hospitalDistrict: form_data[Hospital.Field.hospitalDistrict]
        })

    # 返回字段
    fields = [
        Hospital.Field.hospitalName,
        Hospital.Field.hospitalIntroduction,
        Hospital.Field.hospitalLevel,
        Hospital.Field.hospitalType,
        Hospital.Field.hospitalProfessionalType,
        Hospital.Field.hospitalProvince,
        Hospital.Field.hospitalCity,
        Hospital.Field.hospitalDistrict,
        Hospital.Field.hospitalAddressDetail,
        Hospital.Field.hospitalDepartment,
        Hospital.Field.hospitalDepartmentCount,
        Hospital.Field.hospitalCampusCount,
    ]

    sort = [
        (Hospital.Field.hasDesc, -1),
        (Hospital.Field.hasContact, -1),
        (Hospital.Field.hospitalDepartmentCount, -1),
        (Hospital.Field._id, 1)
    ]

    hospitals, total = query_mongo_paginate(
        Hospital, query, fields, sort=sort,
        page=page_index,
        size=page_size,
        pop_id=False
    )

    # pipeline = [
    #     {
    #         "$addFields": {
    #             "hasDesc": {
    #                 "$cond": {
    #                     "if": {
    #                         "$gt": ["$hospitalDesc", None]
    #                     },
    #                     "then": 1,
    #                     "else": 0
    #                 }
    #             },
    #             "hasContact": {
    #                 "$cond": {
    #                     "if": {
    #                         "$gt": ["$hospitalContact", None]
    #                     },
    #                     "then": 1,
    #                     "else": 0
    #                 }
    #             },
    #             "hospitalDepartmentCount": {
    #                 "$size": {
    #                     "$ifNull": ["$hospitalDepartment", []]
    #                 }
    #             }
    #         }
    #     },
    #     {
    #         "$match": query
    #     },
    #     {
    #         "$sort": {
    #             "hasDesc": -1,
    #             "hasContact": -1,
    #             "hospitalDepartmentCount": -1,
    #             Hospital.Field._id: 1
    #         }
    #     },
    #     {
    #         "$skip": (page_index - 1) * page_size
    #     },
    #     {
    #         "$limit": page_size
    #     },
    #     {
    #         "$project": {
    #             field: 1
    #             for field in fields
    #         }
    #     }
    # ]
    # result = Hospital.s_col.aggregate([
    #     {
    #         "$facet": {
    #             "hospitals": pipeline,
    #             "total": [
    #                 {"$match": query},
    #                 {"$count": "count"}
    #             ]
    #         }
    #     }
    # ]).next()
    #
    # hospitals = result['hospitals']
    # total = result['total'][0]['count']
    for hospital in hospitals:
        # # 查询运营主体
        # operating_entity = HospitalOperatingEntity.s_col.find_one(hospital[Hospital.Field._id])
        # if operating_entity:
        #     operating_entity[HospitalOperatingEntity.Field.nameId] = name_id_to_la_id(
        #         operating_entity[HospitalOperatingEntity.Field.nameId])
        #     hospital.update(operating_entity)

        hospital[Hospital.Field._id] = name_id_to_la_id(hospital[Hospital.Field._id])
        # # 科室数量
        # hospital['hospitalDepartmentCount'] = len(hospital.pop(Hospital.Field.hospitalDepartment, []))
        # # 院区数量
        # hospital['hospitalCampusCount'] = len(hospital.get(Hospital.Field.hospitalAddressDetail, []))

    if hospitals:
        result = {
            'dataList': hospitals,
            'dataCount': len(hospitals),
            'dataPage': page_index,
            'dataTotal': total
        }
        return 1, {}, result, None

    return 0, Error.GET_DATA_FAIL, None, None


def logic_hospital_details(hospital_id):
    """
    医疗大数据-医院详情页

    Args:
        hospital_id:

    Returns:

    """
    try:
        hospital_id = la_id_to_name_id(hospital_id)
    except:
        return 0, Error.PARAMS_ERROR, None, None

    hospital_details = Hospital.s_col.find_one(
        hospital_id,
        [
            Hospital.Field.hospitalName,
            Hospital.Field.hospitalIntroduction,
            Hospital.Field.hospitalLevel,
            Hospital.Field.hospitalType,
            Hospital.Field.hospitalProfessionalType,
            Hospital.Field.hospitalProvince,
            Hospital.Field.hospitalCity,
            Hospital.Field.hospitalDistrict,
            Hospital.Field.hospitalAddressDetail,
            Hospital.Field.hospitalDesc,
            Hospital.Field.hospitalContact,
            Hospital.Field.hospitalDepartment,
            Hospital.Field.hospitalDepartmentCount,
            Hospital.Field.hospitalCampusCount,
        ]
    )

    if hospital_details:
        # # 查询运营主体
        # operating_entity = HospitalOperatingEntity.s_col.find_one(hospital_details[Hospital.Field._id])
        # if operating_entity:
        #     operating_entity[HospitalOperatingEntity.Field.nameId] = name_id_to_la_id(
        #         operating_entity[HospitalOperatingEntity.Field.nameId])
        #     hospital_details.update(operating_entity)
        #     req_info.update({'nameId': hospital_details[HospitalOperatingEntity.Field.nameId]})

        hospital_details[Hospital.Field._id] = name_id_to_la_id(hospital_details[Hospital.Field._id])
        # # 科室数量
        # hospital_details['hospitalDepartmentCount'] = len(hospital_details.get(Hospital.Field.hospitalDepartment, []))
        # # 院区数量
        # hospital_details['hospitalCampusCount'] = len(hospital_details.get(Hospital.Field.hospitalAddressDetail, []))

        req_info = {}
        if hospital_details.get(Hospital.Field.nameId):
            req_info['nameId'] = hospital_details.get(Hospital.Field.nameId)

        return 1, {}, hospital_details, req_info if req_info else None
    else:
        return 0, Error.GET_DATA_FAIL, None, None
