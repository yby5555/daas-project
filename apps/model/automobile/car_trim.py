# -*- coding: utf-8 -*-
"""
    car_trim.py
    ~~~~~~~
    
    车款表
    
    :author: YBY
    :copyright: (c) 2025, Tungee
    :date created: 2025-12-16
    :python version: 3.8
"""
from pymongo import IndexModel
from apps.model.base import StaticBase


class CarTrim(StaticBase):
    """车款表

    品牌厂商id	
    品牌厂商名称	
    车型id	
    车型名称	
    车款id	
    车款名称	
    厂商指导价	
    上市时间	
    车型类别	
    动力/能源类型	
    地方指导价列表	list of dict
    配置参数    dict
        车身	
        电动机	
        电池/补能	
        变速箱	
        底盘转向	
        车轮自动	
        主动安全	
        被动安全	
        辅助/操控配置	
        辅助驾驶功能	
        辅助驾驶硬件	
        外部配置	
        内部配置	
        座椅配置	
        车机/互联	
        影音娱乐	
        灯光功能	
        玻璃/后视镜	
        空调/制冷	

    """
    COL_NAME = 'CarTrim'

    class Field:
        _id = '_id'
        manufacturerId = 'manufacturerId'
        manufacturerName = 'manufacturerName'
        carModelId = 'carModelId'
        carModelName = 'carModelName'
        carTrimId = 'carTrimId'
        carTrimName = 'carTrimName'
        manufacturerGuidePrice = 'manufacturerGuidePrice'
        launchTime = 'launchTime'
        newLaunchTime = 'newLaunchTime'
        carType = 'carType'
        secondCarType = 'secondCarType'
        powerEnergyType = 'powerEnergyType'
        regionalGuidePriceList = 'regionalGuidePriceList'
        carSpecs = 'carSpecs'

    @classmethod
    def create_indexes(cls):
        INDEXES = [
            # 基础过滤：厂商ID + 上市时间 (覆盖车款列表查询)
            IndexModel([
                (cls.Field.manufacturerId, 1),
                (cls.Field.launchTime, -1)
            ], background=True),
            
            # 批量查询优化：车型ID (用于逻辑层批量获取车款)
            IndexModel([(cls.Field.carModelId, 1)], background=True),
            
            # 单独厂商ID索引 (用于最简单的厂商筛选)
            IndexModel([(cls.Field.manufacturerId, 1)], background=True),
            
            # 多条件组合筛选
            IndexModel([
                (cls.Field.manufacturerId, 1),
                (cls.Field.powerEnergyType, 1)
            ], background=True),
            
            IndexModel([
                (cls.Field.manufacturerId, 1),
                (cls.Field.carType, 1)
            ], background=True),
            
            IndexModel([
                (cls.Field.manufacturerId, 1),
                (cls.Field.manufacturerGuidePrice, 1)
            ], background=True)
        ]
        cls.p_col.create_indexes(INDEXES)
