# -*- coding: utf-8 -*-
"""
    vaccine.py
    ~~~~~~~
    
    
    
    :author: YangYongKeng
    :copyright: (c) 2025, Tungee
    :date created: 2025-11-10
    :python version: 3.8
"""
from pymongo import IndexModel

from apps.model.base import StaticBase, KuanghuInnerBase


class Vaccine(StaticBase):
    """疫苗表

    字段名	数据类型	字段含义	具体信息
    _id	str	疫苗ID	无
    vaccineName	str	疫苗名称	无
    vaccineRecipient	str	接种对象	无
    vaccineInjSite	str	接种部位	无
    vaccineInjMode	str	接种方式	无
    vaccineInjCount	str	接种次数	无
    vaccineIntroduction	str	疫苗介绍	无
    vaccineEfficacy	str	疫苗作用与功效	无
    vaccineGuidance	str	疫苗指导	无
    vaccineReaction	str	疫苗不良反应	无
    vaccineTaboo	str	疫苗接种禁忌	无
    vaccinePrecautions	str	疫苗注意事项	无

    """
    COL_NAME = 'Vaccine'

    class Field:
        _id = '_id'
        vaccineName = 'vaccineName'
        vaccineRecipient = 'vaccineRecipient'
        vaccineInjSite = 'vaccineInjSite'
        vaccineInjMode = 'vaccineInjMode'
        vaccineInjCount = 'vaccineInjCount'
        vaccineIntroduction = 'vaccineIntroduction'
        vaccineEfficacy = 'vaccineEfficacy'
        vaccineGuidance = 'vaccineGuidance'
        vaccineReaction = 'vaccineReaction'
        vaccineTaboo = 'vaccineTaboo'
        vaccinePrecautions = 'vaccinePrecautions'


class InnerVaccine(KuanghuInnerBase):
    """疫苗表

    字段名	数据类型	字段含义	具体信息
    _id	str	疫苗ID	无
    update_time	datatime	采集时间	无
    vaccineName	str	疫苗名称	无
    vaccineLink	str	疫苗链接	无
    vaccineSource	str	数据来源	无
    vaccineHtml	str	原始页面OSS	无
    vaccineDepartmentList	list	疫苗相关科室	无
    vaccineIntroduction	str	疫苗介绍	无
    vaccineEfficacy	str	疫苗作用与功效	无
    vaccineGuidance	str	疫苗指导	无
    vaccineReaction	str	疫苗不良反应	无
    vaccineTaboo	str	疫苗接种禁忌	无
    vaccinePrecautions	str	疫苗注意事项	无

    """
    COL_NAME = 'Vaccine'

    class Field:
        _id = '_id'
        update_time = 'update_time'
        vaccineName = 'vaccineName'
        vaccineLink = 'vaccineLink'
        vaccineSource = 'vaccineSource'
        vaccineHtml = 'vaccineHtml'
        vaccineDepartmentList = 'vaccineDepartmentList'
        vaccineIntroduction = 'vaccineIntroduction'
        vaccineEfficacy = 'vaccineEfficacy'
        vaccineGuidance = 'vaccineGuidance'
        vaccineReaction = 'vaccineReaction'
        vaccineTaboo = 'vaccineTaboo'
        vaccinePrecautions = 'vaccinePrecautions'
