#!/usr/bin/env python
# -*- coding:utf-8 -*-
"""
    strategic_emerging_industry.py
    ~~~~~~~~~~~~~~~~~~~~~~~



    :author: MartinFang
    :copyright: (c) 2025, Tungee
    :date created: 2025-04-10, 15:51:52
    :python version: 3.7
"""

from apps.model.base import Base


class StrategicEmergingIndustry(Base):
    """
    战略新兴产业链
    * `_id` (str)
    * `nameId` (str) - 企业id
    * `name` (str) - 企业名
    * `socialCreditCode` (str) - 统一社会信用代码
    * `regNumber` (str) - 注册号
    * `regCapitalValue` (float) - 注册资本金额
    * `regCapitalCoinType` (str) - 注册资本币种
    * `province` (str) - 省份
    * `city` (str) - 城市
    * `district` (str) - 区域
    * `addressValue` (str) - 注册地址
    * `foundTime` (str) - 成立时间
    * `industryClassification` (str) - 产业分类
    * `industryId` (str) - 产业链id
    * `industryName` (str) - 产业名称
    * `industryFirstLevel` (str) - 一级产业层级
    * `industrySecondLevel` (str) - 二级产业层级
    * `industryThirdLevel` (str) - 三级产业层级
    """
    COL_NAME = 'daas_strategic_emerging_industry'

    class Field:
        _id = '_id'
        nameId = 'nameId'
        name = 'name'  # 企业名称
        socialCreditCode = 'socialCreditCode'  # 统一社会信用代码
        regNumber = 'regNumber'  # 注册号
        regCapitalValue = 'regCapitalValue'
        regCapitalCoinType = 'regCapitalCoinType'
        foundTime = 'foundTime'
        province = 'province'
        city = 'city'
        district = 'district'
        addressValue = 'addressValue'
        industryClassification = 'industryClassification'
        industryId = 'industryId'
        industryName = 'industryName'
        industryFirstLevel = 'industryFirstLevel'
        industrySecondLevel = 'industrySecondLevel'
        industryThirdLevel = 'industryThirdLevel'
