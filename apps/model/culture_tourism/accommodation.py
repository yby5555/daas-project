# -*- coding: utf-8 -*-
"""
    accommodation.py
    ~~~~~~~
    
    
    
    :author: YangYongKeng
    :copyright: (c) 2025, Tungee
    :date created: 2025-09-12
    :python version: 3.8
"""
from apps.model.base import StaticBase


class Accommodation(StaticBase):

    COL_NAME = 'accommodation'

    class Field:
        _id = '_id'
        uuid = 'uuid'
        sourceType = 'sourceType'
        taName = 'taName'  # 酒店/民宿名称
        taType = 'taType'  # 旅宿类型
        taLicenseNumber = 'taLicenseNumber'  # 标牌编号
        taBatchNumber = 'taBatchNumber'  # 批次
        taPublishDate = 'taPublishDate'  # 发布时间
        taProvince = 'taProvince'
        taCity = 'taCity'
        name = 'name'  # 经营主体
        nameId = 'nameId'  # 主体id
        address = 'address'  # 注册地址
        foundTime = 'foundTime'  # 注册时长
        regCapital = 'regCapital'  # 注册资本
        regCapitalRmb = 'regCapitalRmb'  # 注册资本-人民币
        operStatus = 'operStatus'  # 企业状态
        legalRepresentative = 'legalRepresentative'  # 法定代表人
        logo = 'logo'
        isOperating = 'isOperating'
