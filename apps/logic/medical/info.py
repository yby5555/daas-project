# -*- coding: utf-8 -*-
"""
    info.py
    ~~~~~~~
    
    
    
    :author: YangYongKeng
    :copyright: (c) 2025, Tungee
    :date created: 2025-11-11
    :python version: 3.8
"""
import logging

from apps.api_internal import Error
from apps.model.medical.check import Check
from apps.model.medical.disease import Disease
from apps.model.medical.medical_info import MedicalInfo
from apps.model.medical.treatment import Treatment
from apps.model.medical.vaccine import Vaccine
from apps.utils.id_helper import name_id_to_la_id, la_id_to_name_id

logger = logging.getLogger('default')


def logic_medical_info_search(form_data):
    """
    医疗大数据-资料查询

    Args:
        form_data:

    Returns:

    """
    # 翻页参数
    page_index = form_data.get('pageIndex', default=1, type=int)
    page_size = form_data.get('pageSize', default=10, type=int)

    # 构造查询条件
    must_list = []

    # 关键词
    if form_data.get('keyword'):
        keyword = form_data['keyword']
        must_list.append({
            "multi_match": {
              "query": keyword,
              "type": "phrase",
              "fields": [
                  MedicalInfo.Field.medicalName + "^10",
                  MedicalInfo.Field.medicalAlias + "^5",
                  MedicalInfo.Field.medicalIntroduction + "^1"
              ]
            }
        })

    # 资料分类
    if form_data.get(MedicalInfo.Field.medicalType):
        must_list.append({
            "term": {
                MedicalInfo.Field.medicalType: form_data[MedicalInfo.Field.medicalType]
            }
        })

    # 就诊科室
    department = form_data.get(MedicalInfo.Field.medicalDepartmentList)
    if department:
        department_list = department.split(',')

        nested_must_list = []
        for key, value in zip(
            ['facultyName', 'secfacultyName'], 
            department_list
        ):
            nested_must_list.append({
                'term': {F'medicalDepartmentList.{key}': value}
            })

        if nested_must_list:
            must_list.append({
                'nested': {
                    'path': MedicalInfo.Field.medicalDepartmentList,
                    'query': {
                        'bool': {
                            'must': nested_must_list
                        }
                    }
                }
            })

    # 构造查询条件
    query = {
        "bool": {
            "must": must_list
        }
    }

    # 返回字段
    fields = [
        MedicalInfo.Field.medicalName,
        MedicalInfo.Field.medicalType,
        MedicalInfo.Field.medicalAlias,
        MedicalInfo.Field.medicalDepartmentList,
        MedicalInfo.Field.medicalComplications,
        MedicalInfo.Field.medicalIntroduction,
        MedicalInfo.Field.diseaseProneGroup,
        MedicalInfo.Field.relatedDisease,
        MedicalInfo.Field.checkBody,
        MedicalInfo.Field.vaccineRecipient,
        MedicalInfo.Field.vaccineInjSite,
        MedicalInfo.Field.vaccineInjMode,
        MedicalInfo.Field.vaccineInjCount,
        MedicalInfo.Field.treatmentPreCheck,
    ]

    highlight_fields = {
        "fields": {
            "medicalName": {},
            "medicalAlias": {},
            "medicalIntroduction": {
                "fragment_size": 150,
                "number_of_fragments": 1
            }
        },
        "pre_tags": ["<em>"],
        "post_tags": ["</em>"]
    }

    sort = [
        {"_score": {"order": "desc"}}
    ]

    search_params = {
        "from": (page_index - 1) * page_size,
        "size": page_size,
        "query": query,  # 查询条件
        "_source": fields,
        "highlight": highlight_fields,  # 高亮
        "sort": sort,  # 排序规则
        "aggs": dict(),  # 目前搜索没有聚合条件
        "track_total_hits": True,  # 返回的total使用真实total，否则超过1w时，结果返回的total是 大于等于(gte)10000
        "track_scores": True,  # 是否无论如何也进行评分(有排序条件的时候，是不会计算评分的，_score为空)
    }

    es_data = MedicalInfo.es_connector.search(search_params)

    total = es_data["hits"]["total"]["value"]
    hits = es_data["hits"]["hits"]
    result_list = list()
    for hit in hits:
        result = hit['_source']
        result[MedicalInfo.Field._id] = name_id_to_la_id(hit[MedicalInfo.Field._id])
        if hit.get('highlight'):
            result['highlight'] = hit['highlight']
        result_list.append(result)

    if result_list:
        result = {
            'dataList': result_list,
            'dataCount': len(result_list),
            'dataPage': page_index,
            'dataTotal': total
        }
        return 1, {}, result, None

    return 0, Error.GET_DATA_FAIL, None, None


def logic_medical_info_details(medical_info_id, medical_info_type):
    """
    医疗大数据-资料详情

    Returns:

    """
    try:
        assert medical_info_id and medical_info_type
    except:
        return 0, Error.PARAMS_ERROR, None, None

    if medical_info_type == Check.COL_NAME:
        return logic_check_details(medical_info_id)
    elif medical_info_type == Disease.COL_NAME:
        return logic_disease_details(medical_info_id)
    elif medical_info_type == Treatment.COL_NAME:
        return logic_treatment_details(medical_info_id)
    elif medical_info_type == Vaccine.COL_NAME:
        return logic_vaccine_details(medical_info_id)
    else:
        return 0, Error.PARAMS_ERROR, None, None


def logic_check_details(medical_info_id):
    """
    检查详情页

    Args:
        medical_info_id:

    Returns:

    """
    try:
        medical_info_id = la_id_to_name_id(medical_info_id)
    except:
        return 0, Error.PARAMS_ERROR, None, None

    check_details = Check.s_col.find_one(
        medical_info_id,
        [
            Check.Field.checkName,
            Check.Field.checkAlias,
            Check.Field.checkDepartmentList,
            Check.Field.checkDisease,
            Check.Field.checkIntroduction,
            Check.Field.checkPurpose,
            Check.Field.checkPrepare,
            Check.Field.checkBody,
            Check.Field.checkMethod,
            Check.Field.checkTaboo,
            Check.Field.checkRisk,
            Check.Field.checkDiseaseRelatedList,
            Check.Field.checkHospitalList,
            Check.Field.checkTreatmentRelatedList,
        ]
    )

    if check_details:
        check_details[Check.Field._id] = name_id_to_la_id(check_details[Check.Field._id])

        for disease in check_details.get(Check.Field.checkDiseaseRelatedList, []):
            if disease.get('nameId'):
                disease['nameId'] = name_id_to_la_id(disease['nameId'])

        for treatment in check_details.get(Check.Field.checkTreatmentRelatedList, []):
            if treatment.get('nameId'):
                treatment['nameId'] = name_id_to_la_id(treatment['nameId'])

        for hospital in check_details.get(Check.Field.checkHospitalList, []):
            if hospital.get('nameId'):
                hospital['nameId'] = name_id_to_la_id(hospital['nameId'])

        return 1, {}, check_details, None
    else:
        return 0, Error.GET_DATA_FAIL, None, None


def logic_disease_details(medical_info_id):
    """
    疾病详情页

    Args:
        medical_info_id:

    Returns:

    """
    try:
        medical_info_id = la_id_to_name_id(medical_info_id)
    except:
        return 0, Error.PARAMS_ERROR, None, None

    disease_details = Disease.s_col.find_one(
        medical_info_id,
        [
            Disease.Field.diseaseName,
            Disease.Field.diseaseAlias,
            Disease.Field.diseaseDepartment,
            Disease.Field.diseaseProneGroup,
            Disease.Field.diseaseIntroduction,
            Disease.Field.diseaseCauses,
            Disease.Field.diseaseSymptoms,
            Disease.Field.diseasePrevention,
            Disease.Field.diseaseExaminations,
            Disease.Field.diseaseTreatment,
            Disease.Field.diseaseRelatedList,
            # Disease.Field.diseaseRelatedCheckList,
            Disease.Field.diseaseCheckHospitalList,
        ]
    )

    if disease_details:

        # 相关检查
        related_check_list = []
        for check in Check.s_col.find(
            {Check.Field.checkDiseaseRelatedList + '.nameId': disease_details[Disease.Field._id]},
            [
                Check.Field.checkName,
            ]
        ):
            check['name'] = check.pop(Check.Field.checkName)
            check['nameId'] = name_id_to_la_id(check.pop('_id'))
            check['source'] = Check.COL_NAME
            related_check_list.append(check)
        if related_check_list:
            disease_details['relatedCheckList'] = related_check_list

        # 相关治疗
        related_treatment_list = []
        for treatment in Treatment.s_col.find(
            {Treatment.Field.treatmentDiseaseRelatedList + '.nameId': disease_details[Disease.Field._id]},
            [
                Treatment.Field.treatmentName,
            ]
        ):
            treatment['name'] = treatment.pop(Treatment.Field.treatmentName)
            treatment['nameId'] = name_id_to_la_id(treatment.pop('_id'))
            treatment['source'] = Treatment.COL_NAME
            related_treatment_list.append(treatment)
        if related_treatment_list:
            disease_details['relatedTreatmentList'] = related_treatment_list

        # id加密
        disease_details[Disease.Field._id] = name_id_to_la_id(disease_details[Disease.Field._id])

        for disease in disease_details.get(Disease.Field.diseaseRelatedList, []):
            if disease.get('nameId'):
                disease['nameId'] = name_id_to_la_id(disease['nameId'])

        # for check in disease_details.get(Disease.Field.diseaseRelatedCheckList, []):
        #     if check.get('nameId'):
        #         check['nameId'] = name_id_to_la_id(check['nameId'])

        for hospital in disease_details.get(Disease.Field.diseaseCheckHospitalList, []):
            if hospital.get('nameId'):
                hospital['nameId'] = name_id_to_la_id(hospital['nameId'])

        for department in disease_details.get(Disease.Field.diseaseDepartment, []):
            if department.get('nameId'):
                department['nameId'] = name_id_to_la_id(department['nameId'])

        return 1, {}, disease_details, None
    else:
        return 0, Error.GET_DATA_FAIL, None, None


def logic_treatment_details(medical_info_id):
    """
    治疗详情页

    Args:
        medical_info_id:

    Returns:

    """
    try:
        medical_info_id = la_id_to_name_id(medical_info_id)
    except:
        return 0, Error.PARAMS_ERROR, None, None

    treatment_details = Treatment.s_col.find_one(
        medical_info_id,
        [
            Treatment.Field.treatmentName,
            Treatment.Field.treatmentDepartmentList,
            Treatment.Field.treatmentDisease,
            Treatment.Field.treatmentComplications,
            Treatment.Field.treatmentPreCheck,
            Treatment.Field.treatmentIntroduction,
            Treatment.Field.treatmentPrepare,
            Treatment.Field.treatmentTaboo,
            Treatment.Field.treatmentRisk,
            Treatment.Field.treatmentNutritionAndDiet,
            Treatment.Field.treatmentPrecautions,
            Treatment.Field.treatmentRehabilitation,
            Treatment.Field.treatmentRegularCheck,
            Treatment.Field.treatmentDiseaseRelatedList,
            Treatment.Field.treatmentHospitalList,
            Treatment.Field.treatmentCheckRelatedList,
        ]
    )

    if treatment_details:
        treatment_details[Treatment.Field._id] = name_id_to_la_id(treatment_details[Treatment.Field._id])

        for disease in treatment_details.get(Treatment.Field.treatmentDiseaseRelatedList, []):
            if disease.get('nameId'):
                disease['nameId'] = name_id_to_la_id(disease['nameId'])

        for check in treatment_details.get(Treatment.Field.treatmentCheckRelatedList, []):
            if check.get('nameId'):
                check['nameId'] = name_id_to_la_id(check['nameId'])

        for hospital in treatment_details.get(Treatment.Field.treatmentHospitalList, []):
            if hospital.get('nameId'):
                hospital['nameId'] = name_id_to_la_id(hospital['nameId'])

        return 1, {}, treatment_details, None
    else:
        return 0, Error.GET_DATA_FAIL, None, None


def logic_vaccine_details(medical_info_id):
    """
    疫苗详情页

    Args:
        medical_info_id:

    Returns:

    """
    try:
        medical_info_id = la_id_to_name_id(medical_info_id)
    except:
        return 0, Error.PARAMS_ERROR, None, None

    vaccine_details = Vaccine.s_col.find_one(
        medical_info_id,
        [
            Vaccine.Field.vaccineName,
            Vaccine.Field.vaccineRecipient,
            Vaccine.Field.vaccineInjSite,
            Vaccine.Field.vaccineInjMode,
            Vaccine.Field.vaccineInjCount,
            Vaccine.Field.vaccineIntroduction,
            Vaccine.Field.vaccineEfficacy,
            Vaccine.Field.vaccineGuidance,
            Vaccine.Field.vaccineReaction,
            Vaccine.Field.vaccineTaboo,
            Vaccine.Field.vaccinePrecautions,
        ]
    )

    if vaccine_details:
        vaccine_details[Vaccine.Field._id] = name_id_to_la_id(vaccine_details[Vaccine.Field._id])

        return 1, {}, vaccine_details, None
    else:
        return 0, Error.GET_DATA_FAIL, None, None
