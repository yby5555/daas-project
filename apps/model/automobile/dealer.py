# -*- coding: utf-8 -*-
"""
    dealer.py
    ~~~~~~~
    
    经销商表
    
    :author: YBY
    :copyright: (c) 2025, Tungee
    :date created: 2025-12-16
    :python version: 3.8
"""
from pymongo import IndexModel
from apps.model.base import StaticBase


class Dealer(StaticBase):
    """经销商表

    所属行业	
    经销商id	
    经销商	
    门店名称	
    所属品牌厂商id列表	
    主营品牌列表	
    经销类型	
    有无展厅	
    执照oss	
    所属省份	
    所属城市	
    所属区	
    地址	
    地址经度	
    地址维度	
    电话	
    热销车型	
    综合评分	
    所属商圈	
    商圈id
    经度
    纬度
    企业主体
    企业主体id
    年营业额
    """
    COL_NAME = 'dealer'

    class Field:
        _id = '_id'
        industry = 'industry'
        dealerId = 'dealerId'
        dealerName = 'dealerName'
        storeName = 'storeName'
        manufacturerIdList = 'manufacturerIdList'
        mainBrandList = 'mainBrandList'
        dealerType = 'dealerType'
        hasShowroom = 'hasShowroom'
        licenseOss = 'licenseOss'
        province = 'province'
        city = 'city'
        district = 'district'
        address = 'address'
        addressLongitude = 'addressLongitude'
        addressLatitude = 'addressLatitude'
        phone = 'phone'
        hotSellingCarModel = 'hotSellingCarModel'
        comprehensiveScore = 'comprehensiveScore'
        businessDistrict = 'businessDistrict'
        businessDistrictId = 'businessDistrictId'
        businessType = 'businessType'
        businessMonthFootTraffic = 'businessMonthFootTraffic'
        lat = 'lat'
        lng = 'lng'
        EnterpriseEntity = 'EnterpriseEntity'
        EnterpriseEntityId = 'EnterpriseEntityId'
        Revenue = 'Revenue'
        RevenueSearch = 'RevenueSearch' #年营业额映射

    @classmethod
    def create_indexes(cls):
        INDEXES = [
            # 基础过滤：厂商ID (注意这是个数组字段，MongoDB会自动为数组元素建索引)
            IndexModel([(cls.Field.manufacturerIdList, 1)], background=True),
            IndexModel([(cls.Field.province, 1)], background=True),
            IndexModel([(cls.Field.city, 1)], background=True),
            IndexModel([(cls.Field.district, 1)], background=True),
            IndexModel([(cls.Field.dealerType, 1)], background=True),
            IndexModel([(cls.Field.Revenue, 1)], sparse=True, background=True)
        ]
        cls.p_col.create_indexes(INDEXES)
