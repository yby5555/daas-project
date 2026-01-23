# -*- coding: utf-8 -*-
"""
    business_district.py
    ~~~~~~~
    
    商圈表
    
    :author: YBY
    :copyright: (c) 2025, Tungee
    :date created: 2025-12-16
    :python version: 3.8
"""
from apps.model.base import StaticBase


class BusinessDistrict(StaticBase):
    """商圈表

    所属商圈	
    商圈人流量	
    商圈周边房价	
    商圈类型	
    地址	

    """
    COL_NAME = 'businessDistrict'

    class Field:
        _id = '_id'
        businessDistrictName = 'businessDistrictName' #商圈名称
        # businessDistrictTraffic = 'businessDistrictTraffic'
        businessDistrictSurroundingHousePrice = 'businessDistrictSurroundingHousePrice' #商圈周边房价
        businessDistrictType = 'businessDistrictType' #商圈类型
        address = 'address' #地址
        monthFootTraffic = 'monthFootTraffic' #商圈月均人流量


