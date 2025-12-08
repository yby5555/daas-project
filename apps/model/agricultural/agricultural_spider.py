# -*- coding: utf-8 -*-
"""
    agricultural_spider.py
    ~~~~~~~



    :author: YBY
    :copyright: (c) 2025, Tungee
    :date created: 2025-11-24
    :python version: 3.8
"""
from pymongo import IndexModel

from apps.model.base import KuanghuInnerBase


class SpiderAgriculturalAnalysisReport(KuanghuInnerBase):
    """
        爬虫-农业报告表
    """
    COL_NAME = 'AgriculturalAnalysisReport'

    class Field:
        _id = '_id'  # Source_reportUrl 生成
        publishTime = 'publishTime'  # 发布时间
        reportTitle = 'reportTitle'  # 报告标题
        reportContent = 'reportContent'  # 报告内容
        reportHtml = 'reportHtml' #报告原始html
        reportType = 'reportType'  # 报告类型
        reportSource = 'reportSource'  # 报告来源
        reportUrl = 'reportUrl'  # 报告链接
        animalConclusion = 'animalConclusion' # 畜产品价格
        aquaticConclusion = 'aquaticConclusion' #水产品价格
        fruitsConclusion = 'fruitsConclusion' #水果价格
        vegetablesConclusion = 'vegetablesConclusion' #蔬菜价格
        rangeOfElevation = 'rangeOfElevation' #升降幅度
        indexConclusion = 'indexConclusion' #价格指数
        upVegetablesConclusion = 'upVegetablesConclusion' # 蔬菜涨幅
        downVegetablesConclusion = 'downVegetablesConclusion' #蔬菜降幅
        title = 'title' #标题
        conclusion = 'conclusion' #结论
        reportPdf = 'reportPdf'



    @classmethod
    def create_indexes(cls):
        INDEXES = [
            IndexModel([(cls.Field.publishTime, -1)], sparse=False, background=True),
            IndexModel([(cls.Field.reportType, 1)], sparse=False, background=True),
        ]
        cls.p_col.create_indexes(INDEXES)


class SpiderAgriculturalIndex(KuanghuInnerBase):
    """
        爬虫-农业指数表
    """
    COL_NAME = 'AgriculturalIndex'

    class Field:
        _id = '_id'  # Source_indexName_publishTime(字符串形式) 生成
        publishTime = 'publishTime'  # 发布时间
        currentIndexValue = 'currentIndexValue'  # 当前指数值
        previousIndexValue = 'previousIndexValue'  # 上一天指数值
        indexName = 'indexName'  # 指数名称
        indexType = 'indexType'  # 指数类型
        chainRatio = 'chainRatio'  # 环比


    @classmethod
    def create_indexes(cls):
        INDEXES = [
            IndexModel([(cls.Field.publishTime, -1)], sparse=False, background=True)
        ]
        cls.p_col.create_indexes(INDEXES)


class SpiderAgriculturalProduct(KuanghuInnerBase):
    """
        爬虫-农业产品表
    """
    COL_NAME = 'AgriculturalProduct'

    class Field:
        _id = '_id'  # productName生成
        Classification = 'Classification'  # 农产品分类路径 {first_class:一级路径(str), second_class:二级路径(str)}
        productName = 'productName'  # 农产品名称
        productImage = 'productImage'  # 农产品图片
        productImageUrl = 'productImageUrl'  # 农产品图片url
        date = 'date' #农村品价格更新时间
        marketStatisticsList = 'marketStatisticsList' #农产品市场统计数据
        updateStatisticsTime = 'update_statistics_time'
        doD = 'doD' #环比
        doDSort = 'doDSort' #环比排序字段



    @classmethod
    def create_indexes(cls):
        INDEXES = [
            IndexModel([(cls.Field.productName, 1)], sparse=False, background=True),
            IndexModel([(cls.Field.date, -1)], sparse=False, background=True),
            IndexModel([(cls.Field.doDSort, -1)], sparse=False, background=True),
        ]
        cls.p_col.create_indexes(INDEXES)


class SpiderAgriculturalProductQuotation(KuanghuInnerBase):
    """
        爬虫-农产品报价信息表
    """
    COL_NAME = 'AgriculturalProductQuotation'

    class Field:
        _id = '_id'  # Source_date(字符串类型)_marketName_productName 生成
        productId = 'productId'  # 农产品信息表的_id
        productName = 'productName'  # 农产品名称
        marketId = 'marketId'  # 报价批发表的_id
        marketName = 'marketName'  # 报价批发市场
        highestPrice = 'highestPrice'  # 最高价
        lowestPrice = 'lowestPrice'  # 最低价
        bulkPrice = 'bulkPrice'  # 大宗价
        origin = 'origin'  # 产地
        unit = 'unit'  # 单位
        date = 'date'  # 日期




    @classmethod
    def create_indexes(cls):
        INDEXES = [
            IndexModel([(cls.Field.productName, 1)], sparse=False, background=True),
            IndexModel([(cls.Field.date, -1)], sparse=False, background=True),
            IndexModel([
                (cls.Field.date, -1),
                (cls.Field.productName, 1)
            ], sparse=False, background=True)
        ]
        cls.p_col.create_indexes(INDEXES)


class SpiderAgriculturalStatistics(KuanghuInnerBase):
    """
        爬虫-农业统计表
    """
    COL_NAME = 'AgriculturalStatistics'

    class Field:
        _id = '_id' # productName_today
        bulkAveragePrice = 'bulkAveragePrice'  # 大宗平均价
        highPrice = 'highPrice'  # 当天最高价
        lowPrice = 'lowPrice'  # 当天最低价
        marketNameCount = 'marketNameCount'  # 市场数量
        originBulkAveragePriceList = 'originBulkAveragePriceList'  # 原产地统计信息
        originCount = 'originCount'  # 产地数量
        productName = 'product_name'  # 产品名称
        today = 'today' #价格日期
        unit = 'unit' #单位
        doD = 'doD' #环比
        highPriceMarket = 'highPriceMarket' #最高价市场主体
        newHighPriceMarket = 'newHighPriceMarket' #最高价市场
        highPriceOrigin = 'highPriceOrigin' #最高价产地
        lowPriceMarket = 'lowPriceMarket' #最低价市场主体
        newLowPriceMarket = 'newLowPriceMarket' #最低价市场
        lowPriceOrigin = 'lowPriceOrigin' #最低价产地
        priceChange = 'priceChange' #价格变化
        updateTime = 'update_time'
        doDSort = 'doDSort' #环比排序字段


    @classmethod
    def create_indexes(cls):
        INDEXES = [
            IndexModel([(cls.Field.productName, 1)], sparse=False, background=True),
            IndexModel([(cls.Field.today, -1)], sparse=False, background=True),
            IndexModel([(cls.Field.doDSort, -1)], sparse=False, background=True),
            IndexModel([
                (cls.Field.productName, 1),
                (cls.Field.today, -1)
            ], sparse=False, background=True)
        ]
        cls.p_col.create_indexes(INDEXES)


class SpiderAgriculturalMarket(KuanghuInnerBase):
    """
        爬虫-农业统计表
    """
    COL_NAME = 'AgriculturalMarket'

    class Field:
        _id = '_id'
        openingDate = 'openingDate'
        productionMarketingType = 'productionMarketingType'
        unitType = 'unitType'
        leaderName = 'leaderName'
        leaderPhone = 'leaderPhone'
        tel = 'tel'
        content = 'content'
        newMarketName = 'newMarketName'
        newEnterpriseName = 'newEnterpriseName'
        marketName = 'marketName'
        enterpriseName = 'enterpriseName'
        nameId = 'nameId'
        openStatus = 'openStatus'
        province = 'province'
        city = 'city'
        address = 'address'
        district = 'district'
        lat = 'lat'
        lng = 'lng'
        siteArea = 'siteArea'
        buildingArea = 'buildingArea'






