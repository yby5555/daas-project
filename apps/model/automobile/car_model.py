# -*- coding: utf-8 -*-
"""
    car_model.py
    ~~~~~~~
    
    车型表
    
    :author: YBY
    :copyright: (c) 2025, Tungee
    :date created: 2025-12-16
    :python version: 3.8
"""
from pymongo import IndexModel
from apps.model.base import StaticBase


class CarModel(StaticBase):
    """车型表

    车型id	str
    品牌厂商id	str
    品牌厂商名称	str
    车型名称	str
    状态	str
    售价	str
    图片url	str
    图片oss	str
    车型主图oss	str
    全国历史销量列表	list of dict
    城市历史终端销量列表	list of dict
    车款列表	list of str
    厂商	str
    级别	str
    上市时间	str

    """
    COL_NAME = 'CarModel'

    class Field:
        _id = '_id'
        manufacturerId = 'manufacturerId' #厂商ID
        manufacturerName = 'manufacturerName' #厂商名称
        carModelName = 'carModelName' #车型名称
        status = 'status' #状态
        price = 'price' #价格
        imageUrl = 'imageUrl' #图片链接
        imageOss = 'imageOss' #图片
        mainImageOss = 'mainImageOss'
        nationalHistoricalSalesList = 'nationalHistoricalSalesList' #全国历史销量列表
        cityHistoricalTerminalSalesList = 'cityHistoricalTerminalSalesList' #城市历史终端销量列表
        carTrimList = 'carTrimList' #车款列表
        maker = 'maker' #厂商
        level = 'level' #级别
        launchTime = 'launchTime' #上市时间
        newLaunchTime = 'newLaunchTime'

    @classmethod
    def create_indexes(cls):
        INDEXES = [
            IndexModel([(cls.Field.manufacturerId, 1)], background=True),
            IndexModel([
                (cls.Field.manufacturerId, 1),
                (cls.Field.status, 1),
            ], background=True),
            IndexModel([
                (cls.Field.manufacturerId, 1),
                (cls.Field.level, 1)
            ], background=True)
        ]
        cls.p_col.create_indexes(INDEXES)
