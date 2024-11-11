#!/usr/bin/env python
# -*- coding:utf-8 -*-
"""
    estate.py
    ~~~~~~~~~~~~~~~~~~~~~~~
    

    
    :author: MartinFang
    :copyright: (c) 2024, Tungee
    :date created: 2024-09-26, 15:19:54
    :python version: 3.7
"""

from apps.model.base import Base


class Estate(Base):
    """
    楼盘数据
    * `_id` (str) - 楼盘id
    * `estateName` (str) - 楼盘名
    * `estateAliasName` (list of str) - 楼盘别名
    * `estateAddress` (dict) - 楼盘地址
        * `province` (str) 省
        * `city` (str) 市
        * `district` (str) 区
        * `value` (str)
    * `estateDeveloper` (str) - 开发商
    * `estatePropertyEnterprise` (str) - 物业公司
    * `estatePropertyType` (str) - 物业类型(楼盘数据中的estateTypeCal)
    * `estateBusinessCircle` (str) - 商圈
    * `estateBuildingArea` (str) - 总建筑面积
    * `estateCompletionTime` (str) - 竣工时间
    * `estateTotalLayer` (list of dict) - 总层数
        * `type` (str) 类型-total/地上/地下
        * `value` (str)
        * `quantity` (int) 数量
    * `estateParkingSpace` (list of dict) - 停车位
        * `type` (str) 类型-total/地上/地下
        * `value` (str)
        * `quantity` (int) 数量
    * `estatePropertyCosts` (dict) - 物业费
        * `price` (dict) 价格
            * `min` (float)
            * `max` (float)
        * `value` (str) 原始值
        * `unit` (str) 单位
    * `estateLiftQuantity` (list of dict) - 电梯数量
        * `type` (str) 类型-total/货梯/电梯
        * `value` (str)
        * `quantity` (int) 数量
    * `estateAverageRentPrice` (dict) - 在租均价
        * `price` (dict) 价格
            * `min` (float)
            * `max` (float)
        * `value` (str) 原始值
        * `unit` (str) 单位
    * `estateRentAreaRange` (dict) - 房源面积范围
        * `min` (float)
        * `max` (float)
    * `estateEnterpriseCount` (int) - 楼盘企业数
    * `estateLngAndLat` (dict) - 坐标
        * `lng` (float) 经度
        * `lat` (float) 纬度
    * `estateCoords` (dict) - 电子围栏
        * `gridType` (str) 电子围栏类型-polygon/multipolygon
        * `coords` (list of list of list of list of float) 坐标点
    """

    COL_NAME = 'daas_estate'

    class Field:
        _id = '_id'
        estateName = 'estateName'
        estateAliasName = 'estateAliasName'
        estateAddress = 'estateAddress'
        estateDeveloper = 'estateDeveloper'
        estatePropertyEnterprise = 'estatePropertyEnterprise'
        estatePropertyType = 'estatePropertyType'
        estateBusinessCircle = 'estateBusinessCircle'
        estateBuildingArea = 'estateBuildingArea'
        estateCompletionTime = 'estateCompletionTime'
        estateTotalLayer = 'estateTotalLayer'
        estateParkingSpace = 'estateParkingSpace'
        estatePropertyCosts = 'estatePropertyCosts'
        estateLiftQuantity = 'estateLiftQuantity'
        estateAverageRentPrice = 'estateAverageRentPrice'
        estateRentAreaRange = 'estateRentAreaRange'
        estateEnterpriseCount = 'estateEnterpriseCount'
        estateLngAndLat = 'estateLngAndLat'
        estateCoords = 'estateCoords'
        estateEnterpriseIds = 'estateEnterpriseIds'
