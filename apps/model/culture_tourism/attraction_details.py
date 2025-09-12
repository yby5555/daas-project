# -*- coding: utf-8 -*-
"""
    attraction_details.py
    ~~~~~~~
    
    
    
    :author: YangYongKeng
    :copyright: (c) 2025, Tungee
    :date created: 2025-09-12
    :python version: 3.8
"""
from apps.model.base import StaticBase


class AttractionDetails(StaticBase):
    """景区详情"""

    COL_NAME = 'attraction_details'

    class Field:
        _id = '_id'
        taName = 'taName'  # 景区名
        # taBatchNumber = 'taBatchNumber'  # 公布批次
        # taLicenseNumber = 'taLicenseNumber'  # 编号
        taProvince = 'taProvince'  # 省
        taCity = 'taCity'  # 市
        taDistrict = 'taDistrict'  # 区
        taAddress = 'taAddress'  # 详细地址
        taOperatingEntity = 'taOperatingEntity'  # 运营主体
        taFeatures = 'taFeatures'  # 核心特色
        taAttractions = 'taAttractions'  # 主要设施景点
        taCultureValues = 'taCultureValues'  # 文化价值
        taIntroduction = 'taIntroduction'  # 简介
        taLandArea = 'taLandArea'  # 占地面积
        taBuildingArea = 'taBuildingArea'  # 建筑面积
        taPlanning = 'taPlanning'  # 文旅规划
