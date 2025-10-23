# -*- coding: utf-8 -*-
"""
    travel_agency.py
    ~~~~~~~
    
    
    
    :author: YangYongKeng
    :copyright: (c) 2025, Tungee
    :date created: 2025-09-12
    :python version: 3.8
"""
from apps.model.base import StaticBase


class TravelAgency(StaticBase):
    """出境游"""

    COL_NAME = 'travel_agency'

    class Field:
        _id = '_id'
        uuid = 'uuid'
        taName = 'taName'
        contentSource = 'contentSource'
        sourceType = 'sourceType'
        taType = 'taType'  # 旅宿类型
        taLicenseNumber = 'taLicenseNumber'  # 标牌编号
        taAddress = 'taAddress'
        taPhone = 'taPhone'
        taFax = 'taFax'
        taPublishDate = 'taPublishDate'
        taProvince = 'taProvince'
        taCity = 'taCity'
        englishName = 'englishName'
        name = 'name'  # 经营主体
        nameId = 'nameId'  # 主体id
        address = 'address'  # 注册地址
        foundTime = 'foundTime'  # 注册时长
        regCapital = 'regCapital'  # 注册资本
        regCapitalRmb = 'regCapitalRmb'  # 注册资本-人民币
        operStatus = 'operStatus'  # 企业状态
        legalRepresentative = 'legalRepresentative'  # 法定代表人
        annualTurnoverAlgValue = 'annualTurnoverAlgValue'  # 年营业额
        businessTags = 'businessTags'  # 标签
        logo = 'logo'
        isOperating = 'isOperating'

