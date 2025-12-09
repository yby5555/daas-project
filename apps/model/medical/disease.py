# -*- coding: utf-8 -*-
"""
    disease.py
    ~~~~~~~
    
    
    
    :author: YangYongKeng
    :copyright: (c) 2025, Tungee
    :date created: 2025-11-10
    :python version: 3.8
"""
from pymongo import IndexModel

from apps.model.base import StaticBase, KuanghuInnerBase


class Disease(StaticBase):
    """疾病表

    字段名	数据类型	字段含义	具体信息
    _id	str	疾病ID(链接生成)	无
    diseaseName	str	疾病名	无
    diseaseAlias	str	疾病别名	无
    diseaseDepartment   list of dict	就诊科室
    diseaseProneGroup	str	高发人群
    diseaseIntroduction	str	介绍	无
    diseaseCauses	str	发病原因	无
    diseaseSymptoms	str	症状表现	无
    diseasePrevention	str	如何预防	无
    diseaseExaminations	str	检查	无
    diseaseTreatment	str	治疗	无
    diseaseRelatedList	list of dict	疾病相关疾病	{name:疾病名称(str),nameId:疾病名称映射Id(str),nameIdSource:映射来源(str)}
    diseaseRelatedCheckList	list of dict	疾病相关检查	{name:检查名称(str),nameId:检查名称映射Id(str),nameIdSource:映射来源(str)}
    diseaseCheckHospitalList	list of dict	疾病检查相关医院	{name:医院名称(str),goodVoteCnt:好评数(str),nameId:医院名称映射Id(str),nameIdSource:映射来源(str)}

    """
    COL_NAME = 'Disease'

    class Field:
        _id = '_id'
        diseaseName = 'diseaseName'
        diseaseAlias = 'diseaseAlias'
        diseaseDepartment = 'diseaseDepartment'
        diseaseProneGroup = 'diseaseProneGroup'
        diseaseIntroduction = 'diseaseIntroduction'
        diseaseCauses = 'diseaseCauses'
        diseaseSymptoms = 'diseaseSymptoms'
        diseasePrevention = 'diseasePrevention'
        diseaseExaminations = 'diseaseExaminations'
        diseaseTreatment = 'diseaseTreatment'
        diseaseRelatedList = 'diseaseRelatedList'
        diseaseRelatedCheckList = 'diseaseRelatedCheckList'
        diseaseCheckHospitalList = 'diseaseCheckHospitalList'


class InnerDisease(KuanghuInnerBase):
    """疾病表

    字段名	数据类型	字段含义	具体信息
    _id	str	疾病ID(链接生成)	无
    diseaseDepartment	就诊科室
    diseaseClassification	list of dict	疾病分类路径	{first_class:一级路径(str),second_class:二级路径(str),third_class:三级路径(str)}
    diseaseName	str	疾病名	无
    diseaseAlias	str	疾病别名	无
    diseaseIntroduction	str	介绍	无
    diseaseCauses	str	发病原因	无
    diseaseSymptoms	str	症状表现	无
    diseasePrevention	str	如何预防	无
    diseaseExaminations	str	检查	无
    diseaseTreatment	str	治疗	无
    diseaseHtml	str	原始页面oss	无
    diseaseSource	str	来源	无
    diseaseLink	str	链接	无
    update_time	str	更新时间	无
    diseaseRelatedList	list of dict	疾病相关疾病	{name:疾病名称(str),nameId:疾病名称映射Id(str),nameIdSource:映射来源(str)}
    diseaseRelatedCheckList	list of dict	疾病相关检查	{name:检查名称(str),nameId:检查名称映射Id(str),nameIdSource:映射来源(str)}
    diseaseCheckHospitalList	list of dict	疾病检查相关医院	{name:医院名称(str),goodVoteCnt:好评数(str),nameId:医院名称映射Id(str),nameIdSource:映射来源(str)}

    """
    COL_NAME = 'Disease'

    class Field:
        _id = '_id'
        diseaseDepartment = 'diseaseDepartment'
        diseaseClassification = 'diseaseClassification'
        diseaseName = 'diseaseName'
        diseaseAlias = 'diseaseAlias'
        diseaseIntroduction = 'diseaseIntroduction'
        diseaseCauses = 'diseaseCauses'
        diseaseSymptoms = 'diseaseSymptoms'
        diseasePrevention = 'diseasePrevention'
        diseaseExaminations = 'diseaseExaminations'
        diseaseTreatment = 'diseaseTreatment'
        diseaseHtml = 'diseaseHtml'
        diseaseSource = 'diseaseSource'
        diseaseLink = 'diseaseLink'
        update_time = 'update_time'
        diseaseRelatedList = 'diseaseRelatedList'
        diseaseRelatedCheckList = 'diseaseRelatedCheckList'
        diseaseCheckHospitalList = 'diseaseCheckHospitalList'
