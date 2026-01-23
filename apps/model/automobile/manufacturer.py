# -*- coding: utf-8 -*-
"""
    manufacturer.py
    ~~~~~~~
    
    汽车制造厂商表
    
    :author: YBY
    :copyright: (c) 2025, Tungee
    :date created: 2025-12-16
    :python version: 3.8
"""
from pymongo import IndexModel
from apps.model.base import StaticBase


class Manufacturer(StaticBase):
    """汽车制造厂商表

    品牌厂商id	str
    品牌厂商名称	str
    品牌厂商logo	str
    品牌厂商总公司	str
    品牌厂商总公司id	str
    品牌厂商简介	str
    品牌厂商类型	list of str
    品牌官网    str
    品牌所属国  str
    所属合资品牌id	str
    所属合资品牌名称	str
    所属合资品牌英文名称	str
    所属合资品牌logo	str
    所属合资品牌简介	str
    在售车型id列表	list of str
    未售/停售车型id列表	list of str
    年销售量    int
    全国历史销量列表	list of dict
    城市历史终端销量列表	list of dict

    """
    COL_NAME = 'manufacturer'
    SPIDER_COL_NAME = 'CarBrand'

    class Field:
        _id = '_id'
        manufacturerName = 'manufacturerName'  #品牌厂商名称
        manufacturerLogo = 'manufacturerLogo'  #品牌厂商logo
        manufacturerCompany = 'manufacturerCompany' #品牌厂商总公司
        manufacturerCompanyId = 'manufacturerCompanyId' #品牌厂商总公司id
        manufacturerIntroduction = 'manufacturerIntroduction' #品牌厂商简介
        manufacturerTypeList = 'manufacturerTypeList' #品牌厂商类型
        annualSalesVolume = 'annualSalesVolume' #年销量
        brandHomepage = 'brandHomepage`' #品牌官网
        brandCountry = 'brandCountry' #品牌所属国
        priceRange = 'priceRange' #价格区间
        hotSellingCarModelName = 'hotSellingCarModelName' #热销车型
        hotSellingCarModelList = 'hotSellingCarModelList' #热销车型列表
        onSaleCarModelNum = 'onSaleCarModelNum' #在售车型数量
        onSaleCarTrimNum = 'onSaleCarTrimNum' #在售车款数量
        newModelLaunchTime = 'newModelLaunchTime' #新款上市时间
        newModelNumThisYear = 'newModelNumThisYear' #今年新款数量

        jointVentureBrandId = 'jointVentureBrandId' #所属合资品牌id
        jointVentureBrandName = 'jointVentureBrandName' #所属合资品牌名称
        jointVentureBrandEnName = 'jointVentureBrandEnName' #所属合资品牌英文名称
        jointVentureBrandLogo = 'jointVentureBrandLogo'#所属合资品牌logo
        jointVentureBrandIntroduction = 'jointVentureBrandIntroduction' #所属合资品牌简介
        onSaleCarModelIdList = 'onSaleCarModelIdList' #在售车型id列表
        offSaleCarModelIdList = 'offSaleCarModelIdList' #未售/停售车型id列表
        nationalHistoricalSalesList = 'nationalHistoricalSalesList' #全国历史销量列表

        cityHistoricalTerminalSalesList = 'cityHistoricalTerminalSalesList' #城市历史终端销量列表
        brandStoreList = 'brandStoreList' #门店列表
        brandStoreNum = 'brandStoreNum'  #门店数量
        brandMonthSales = 'brandMonthSales' #月销量

        businessDistrictNum = 'businessDistrictNum' #商圈数量
        monthAvgFootTraffic = 'monthAvgFootTraffic' #商圈月均客流

    @classmethod
    def create_indexes(cls):
        INDEXES = [
            IndexModel([(cls.Field.manufacturerName, 1)], sparse=False, background=True),
            IndexModel([(cls.Field.manufacturerCompany, 1)], sparse=True, background=True),
            IndexModel([(cls.Field.brandCountry, 1)], sparse=True, background=True),
            IndexModel([(cls.Field.annualSalesVolume, 1)], sparse=True, background=True),
            IndexModel([(cls.Field.newModelLaunchTime, -1)], sparse=True, background=True)
        ]
        cls.p_col.create_indexes(INDEXES)




