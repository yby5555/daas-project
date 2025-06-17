#!/usr/bin/env python
# -*- coding:utf-8 -*-
"""
    recruiting.py
    ~~~~~~~~~~~~~~~~~~~~~~~
    

    
    :author: MartinFang
    :copyright: (c) 2025, Tungee
    :date created: 2025-06-16, 15:15:55
    :python version: 3.7
"""

from apps.model.base import Base
from apps.configs import cluster_configs
from apps.datasource.es import Connector, es_client


class Recruiting(Base):
    """
    企业招聘
    # =================企业数据=================
    * `nameId` (str) - 企业id
    * `name` (str) - 企业名
    * `socialCreditCode` (str) - 统一社会信用代码
    * `regNumber` (str) - 注册号

    # =================招聘=================
    * `_id` (str) - 招聘id
    * `recruitingName` (str) - 岗位名称
    * `recruitingSource` (str) - 岗位来源
    * `recruitingPublishedTime` (str) - 发布时间
    * `recruitingType` (str) - 岗位类型
    * `recruitingEducation` (str) - 学历要求
    * `recruitingCount` (dict) - 岗位人数
        * `min` (int) 人数下限
        * `max` (int) 人数上限
    * `workingSalary` (dict) - 岗位薪水
        * `min` (int) 薪资下限
        * `max` (int) 薪资上限
    * `workingSeniority` (dict) - 工作经验
        * `min` (int) 经验下限
        * `max` (int) 经验上限
    * `recruitingAgeRequest` (dict) - 年龄要求
        * `min` (int) 经验下限
        * `max` (int) 经验上限
    * `recruitingSexRequest` (str) - 性别要求
    * `recruitingLanguage` (list of str) - 使用语言
    * `recruitingCity` (str) - 招聘城市
    * `recruitingDistrict` (dict) - 招聘地区
    * `workingAddress` (dict) - 上班地址
    * `recruitingCategory` (list of str) - 职位类别
    * `recruitingDepartment` (str) - 所属部门
    * `recruitingDesc (str) - 岗位描述
    * `recruitingKeyword` (list of str) - 岗位关键词
    * `benefitList` (list of str) - 福利列表
    """

    COL_NAME = 'daas_recruiting'
    index = cluster_configs.get("es.recruiting_index")

    es_connector = Connector(es_client, index)

    class Field:
        _id = '_id'
        nameId = 'nameId'
        name = 'name'
        socialCreditCode = 'socialCreditCode'
        regNumber = 'regNumber'
        recruitingName = 'recruitingName'
        recruitingSource = 'recruitingSource'
        recruitingPublishedTime = 'recruitingPublishedTime'
        recruitingType = 'recruitingType'
        recruitingEducation = 'recruitingEducation'
        recruitingCount = 'recruitingCount'
        workingSalary = 'workingSalary'
        workingSeniority = 'workingSeniority'
        recruitingAgeRequest = 'recruitingAgeRequest'
        recruitingSexRequest = 'recruitingSexRequest'
        recruitingLanguage = 'recruitingLanguage'
        recruitingCity = 'recruitingCity'
        recruitingDistrict = 'recruitingDistrict'
        workingAddress = 'workingAddress'
        recruitingCategory = 'recruitingCategory'
        recruitingDepartment = 'recruitingDepartment'
        recruitingDesc = 'recruitingDesc'
        recruitingKeyword = 'recruitingKeyword'
        benefitList = 'benefitList'
