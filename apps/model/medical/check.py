# -*- coding: utf-8 -*-
"""
    check.py
    ~~~~~~~
    
    
    
    :author: YangYongKeng
    :copyright: (c) 2025, Tungee
    :date created: 2025-11-10
    :python version: 3.8
"""
from pymongo import IndexModel

from apps.model.base import StaticBase, KuanghuInnerBase


class Check(StaticBase):
    """检查表

    字段名	数据类型	字段含义	具体信息
    _id	str	链接生成	无
    checkName	str	名称	无
    checkHospitalList	list of dict	检查相关医院列表	{name:医院名称(str),goodVoteCnt:好评数(str),nameId:医院名称映射Id(str),nameIdSource:映射来源(str)}
    checkDiseaseRelatedList	list of dict	疾病列表	{name:疾病名称(str),nameId:疾病名称映射Id(str),nameIdSource:映射来源(str)}
    checkDepartmentList	list	检查科室列表	无
    checkIntroduction	str	检查介绍	无
    checkDisease	str	检查相关疾病	无
    checkPurpose	str	检查目的	无
    checkPrepare	str	检查准备	无
    checkBody	str	检查部位	无
    checkMethod	str	检查方式	无
    checkTaboo	str	检查禁忌	无
    checkRisk	str	检查风险	无
    checkTreatmentRelatedList   list of dict    相关治疗列表

    """
    COL_NAME = 'Check'

    class Field:
        _id = '_id'
        checkName = 'checkName'
        checkAlias = 'checkAlias'
        checkHospitalList = 'checkHospitalList'
        checkDiseaseRelatedList = 'checkDiseaseRelatedList'
        checkDepartmentList = 'checkDepartmentList'
        checkIntroduction = 'checkIntroduction'
        checkDisease = 'checkDisease'
        checkPurpose = 'checkPurpose'
        checkPrepare = 'checkPrepare'
        checkBody = 'checkBody'
        checkMethod = 'checkMethod'
        checkTaboo = 'checkTaboo'
        checkRisk = 'checkRisk'
        checkTreatmentRelatedList = 'checkTreatmentRelatedList'

    @classmethod
    def create_indexes(cls):
        INDEXES = [
            # 疾病关联查询
            IndexModel([(cls.Field.checkDiseaseRelatedList + '.nameId', 1)], sparse=False, background=True),
        ]
        cls.p_col.create_indexes(INDEXES)


class InnerCheck(KuanghuInnerBase):
    """检查表

    字段名	数据类型	字段含义	具体信息
    _id	str	链接生成	无
    update_time	datatime	采集时间	无
    checkName	str	名称	无
    checkLink	str	链接	无
    checkSource	str	数据来源	无
    checkHtml	str	原始页面OSS	无
    checkHospitalList	list of dict	检查相关医院列表	{name:医院名称(str),goodVoteCnt:好评数(str),nameId:医院名称映射Id(str),nameIdSource:映射来源(str)}
    checkDiseaseRelatedList	list of dict	疾病列表	{name:疾病名称(str),nameId:疾病名称映射Id(str),nameIdSource:映射来源(str)}
    checkDepartmentList	list	检查科室列表	无
    checkIntroduction	str	检查介绍	无
    checkDisease	str	检查相关疾病	无
    checkPurpose	str	检查目的	无
    checkPrepare	str	检查准备	无
    checkBody	str	检查部位	无
    checkMethod	str	检查方式	无
    checkTaboo	str	检查禁忌	无
    checkRisk	str	检查风险	无

    """
    COL_NAME = 'Check'

    class Field:
        _id = '_id'
        update_time = 'update_time'
        checkName = 'checkName'
        checkLink = 'checkLink'
        checkSource = 'checkSource'
        checkHtml = 'checkHtml'
        checkHospitalList = 'checkHospitalList'
        checkDiseaseRelatedList = 'checkDiseaseRelatedList'
        checkDepartmentList = 'checkDepartmentList'
        checkIntroduction = 'checkIntroduction'
        checkDisease = 'checkDisease'
        checkPurpose = 'checkPurpose'
        checkPrepare = 'checkPrepare'
        checkBody = 'checkBody'
        checkMethod = 'checkMethod'
        checkTaboo = 'checkTaboo'
        checkRisk = 'checkRisk'
