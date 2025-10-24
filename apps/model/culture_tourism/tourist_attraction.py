# -*- coding: utf-8 -*-
"""
    tourist_attraction.py
    ~~~~~~~
    
    
    
    :author: YangYongKeng
    :copyright: (c) 2025, Tungee
    :date created: 2025-09-11
    :python version: 3.8
"""
from apps.model.base import Base, StaticBase


class TouristAttraction(StaticBase):
    """景区"""
    COL_NAME = 'tourist_attraction'

    class Field:
        _id = '_id'
        taType = 'taType'  # 类型
        taName = 'taName'  # 景区名称
        taCategory = 'taCategory'  # 景区类型
        taBatchNumber = 'taBatchNumber'  # 认定/公示批次 | 景区级别
        taEvaluationYear = 'taEvaluationYear'  # 评定/入选年份
        taLicenseNumber = 'taLicenseNumber'  # 编号
        taOperatingEntity = 'taOperatingEntity'  # 运营主体
        taImage = 'taImage'  # 景区oss图片链接
        taImageLink = 'taImageLink'  # 景区图片链接
        taAddressValue = 'taAddressValue'  # 地址
        taRegion = 'taRegion'  # 所属地区
        taProvince = 'taProvince'  # 所属省份
        taCity = 'taCity'  # 所属城市
        taPublishDate = 'taPublishDate'  # 发布时间
        taSource = 'taSource'  # 来源
        taId = 'taId'  # 网站景区ID
        taUrl = 'taUrl'  # 源链接
        hasImage = 'hasImage'
        score = 'score'
