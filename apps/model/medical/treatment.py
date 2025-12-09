# -*- coding: utf-8 -*-
"""
    treatment.py
    ~~~~~~~
    
    
    
    :author: YangYongKeng
    :copyright: (c) 2025, Tungee
    :date created: 2025-11-10
    :python version: 3.8
"""
from pymongo import IndexModel

from apps.model.base import StaticBase, KuanghuInnerBase


class Treatment(StaticBase):
    """治疗表

    字段名	数据类型	字段含义	具体信息
    _id	str	治疗id(链接生成)	无
    treatmentName	str	治疗名称	无
    treatmentDepartmentList	list	治疗相关科室	无
    treatmentIntroduction	str	治疗介绍	无
    treatmentDisease	str	治疗相关疾病	无
    treatmentComplications	str	并发症	无
    treatmentPreCheck	str	术前检查	无
    treatmentPrepare	str	治疗准备	无
    treatmentTaboo	str	治疗禁忌	无
    treatmentRisk	str	治疗风险	无
    treatmentNutritionAndDiet	str	治疗营养与饮食	无
    treatmentPrecautions	str	治疗注意事项	无
    treatmentRehabilitation	str	治疗康复锻炼	无
    treatmentRegularCheck	str	治疗定期检查	无
    treatmentHospitalList	list of dict	疾病检查相关医院	{name:医院名称(str),goodVoteCnt:好评数(str),nameId:医院名称映射Id(str),nameIdSource:映射来源(str)}
    treatmentDiseaseRelatedList	list of dict	疾病相关疾病	{name:疾病名称(str),nameId:疾病名称映射Id(str),nameIdSource:映射来源(str)}
    treatmentCheckRelatedList	list of dict	相关检查列表	{name:检查名称(str),nameId:检查名称映射Id(str),nameIdSource:映射来源(str)}

    """
    COL_NAME = 'Treatment'

    class Field:
        _id = '_id'
        treatmentName = 'treatmentName'
        treatmentDepartmentList = 'treatmentDepartmentList'
        treatmentIntroduction = 'treatmentIntroduction'
        treatmentDisease = 'treatmentDisease'
        treatmentComplications = 'treatmentComplications'
        treatmentPreCheck = 'treatmentPreCheck'
        treatmentPrepare = 'treatmentPrepare'
        treatmentTaboo = 'treatmentTaboo'
        treatmentRisk = 'treatmentRisk'
        treatmentNutritionAndDiet = 'treatmentNutritionAndDiet'
        treatmentPrecautions = 'treatmentPrecautions'
        treatmentRehabilitation = 'treatmentRehabilitation'
        treatmentRegularCheck = 'treatmentRegularCheck'
        treatmentHospitalList = 'treatmentHospitalList'
        treatmentDiseaseRelatedList = 'treatmentDiseaseRelatedList'
        treatmentCheckRelatedList = 'treatmentCheckRelatedList'

    @classmethod
    def create_indexes(cls):
        INDEXES = [
            # 疾病关联查询
            IndexModel([(cls.Field.treatmentDiseaseRelatedList + '.nameId', 1)], sparse=False, background=True),
        ]
        cls.p_col.create_indexes(INDEXES)


class InnerTreatment(KuanghuInnerBase):
    """治疗表

    字段名	数据类型	字段含义	具体信息
    _id	str	治疗id(链接生成)	无
    update_time	datatime	采集时间	无
    treatmentName	str	治疗名称	无
    treatmentLink	str	治疗链接	无
    treatmentSource	str	数据来源	无
    treatmentHtml	str	原始页面OSS	无
    treatmentDepartmentList	list	治疗相关科室	无
    treatmentIntroduction	str	治疗介绍	无
    treatmentDisease	str	治疗相关疾病	无
    treatmentPrepare	str	治疗准备	无
    treatmentTaboo	str	治疗禁忌	无
    treatmentRisk	str	治疗风险	无
    treatmentNutritionAndDiet	str	治疗营养与饮食	无
    treatmentPrecautions	str	治疗注意事项	无
    treatmentRehabilitation	str	治疗康复锻炼	无
    treatmentRegularCheck	str	治疗定期检查	无
    treatmentHospitalList	list of dict	疾病检查相关医院	{name:医院名称(str),goodVoteCnt:好评数(str),nameId:医院名称映射Id(str),nameIdSource:映射来源(str)}
    treatmentDiseaseRelatedList	list of dict	疾病相关疾病	{name:疾病名称(str),nameId:疾病名称映射Id(str),nameIdSource:映射来源(str)}

    """
    COL_NAME = 'Treatment'

    class Field:
        _id = '_id'
        update_time = 'update_time'
        treatmentName = 'treatmentName'
        treatmentLink = 'treatmentLink'
        treatmentSource = 'treatmentSource'
        treatmentHtml = 'treatmentHtml'
        treatmentDepartmentList = 'treatmentDepartmentList'
        treatmentIntroduction = 'treatmentIntroduction'
        treatmentDisease = 'treatmentDisease'
        treatmentPrepare = 'treatmentPrepare'
        treatmentTaboo = 'treatmentTaboo'
        treatmentRisk = 'treatmentRisk'
        treatmentNutritionAndDiet = 'treatmentNutritionAndDiet'
        treatmentPrecautions = 'treatmentPrecautions'
        treatmentRehabilitation = 'treatmentRehabilitation'
        treatmentRegularCheck = 'treatmentRegularCheck'
        treatmentHospitalList = 'treatmentHospitalList'
        treatmentDiseaseRelatedList = 'treatmentDiseaseRelatedList'
