#!/usr/bin/env python
# -*- coding:utf-8 -*-
"""
    office_stats.py
    ~~~~~~~~~~~~~~~~~~~~~~~
    

    
    :author: MartinFang
    :copyright: (c) 2025, Tungee
    :date created: 2025-01-09, 16:10:28
    :python version: 3.7
"""
from apps.model.base import Base


class OfficeStats(Base):
    """
    楼盘数据
    * `_id` (str) - 企业id
    * `officeCityStats` (list of dict) - 办公城市统计
        * `city` (str) 城市
        * `count` (int) 数量
    * `cityCount` (int) - 企业id
    * `officeProvinceStats` (list of dict) - 办公省份统计
        * `province` (str) 省份
        * `count` (int) 数量
    * `provinceCount` (int) - 省份数量
    """

    COL_NAME = 'daas_office_stats'

    class Field:
        _id = '_id'
        officeCityStats = 'officeCityStats'
        officeCityCount = 'cityCount'
        officeProvinceStats = 'officeProvinceStats'
        officeProvinceCount = 'provinceCount'

