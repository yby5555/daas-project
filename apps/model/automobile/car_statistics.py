# -*- coding: utf-8 -*-
"""
    car_statistics.py
    ~~~~~~~

    车辆统计表

    :author: YBY
    :copyright: (c) 2025, Tungee
    :date created: 2025-12-16
    :python version: 3.8
"""
from apps.model.base import StaticBase



class CarStatistics(StaticBase):
    COL_NAME = 'CarStatistics'
    class Field:
        _id = '_id'
        nameId = 'nameId'
        nameIdSource = 'nameIdSource'
        province = 'province'
        city = 'city'
        year = 'year'
        type = 'type'
        num = 'num'