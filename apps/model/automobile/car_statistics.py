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
from pymongo import IndexModel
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

    @classmethod
    def create_indexes(cls):
        INDEXES = [
            IndexModel([
                (cls.Field.nameId, 1),
                (cls.Field.nameIdSource, 1),
                (cls.Field.city, 1),
                (cls.Field.province, 1),
                (cls.Field.year, -1)  # 经常按年份查询或排序，加上会更快
            ], background=True)
        ]
        cls.p_col.create_indexes(INDEXES)