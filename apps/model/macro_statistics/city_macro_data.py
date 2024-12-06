# -*- coding: utf-8 -*-
"""
    city_macro_data.py
    ~~~~~~~
    
    
    
    :author: YangYongKeng
    :copyright: (c) 2024, Tungee
    :date created: 2024-11-30
    :python version: 3.6
"""
from apps.model.base import Base


class CityMacroData(Base):
    """
        _id = StringField()
        province = StringField()
        city = StringField()
        GDP = FloatField()  # GDP（万元）
        totalCount = IntegerField()  # 企业总数
        listedEnterpriseCount = IntegerField()  # 上市企业数量
        specializedAndNewCount = IntegerField()  # 专精特新数量（专精特新中小企业或专精特新小巨人）
        highTechEnterpriseCount = IntegerField()  # 国家高新企业数量
        investInOtherCityCount = IntegerField()  # 对外投资企业数量（该城市对外地城市投资的总数量）
        patentGrantCount = IntegerField()  # 专利授权数
        patentInventionCount = IntegerField()  # 发明专利数
        lastMonthNewCount = IntegerField()  # 上月新增企业数
        yearOnYearRatio = FloatField()  # 同比增长率（上月新增企业数对比去年同月新增企业数）
        areaDistribution = ListField(DictField({  # 企业区域分布
            'district': StringField(),
            'totalCount': IntegerField(),
            'listedEnterpriseCount': IntegerField(),
            'specializedAndNewCount': IntegerField(),
            'highTechEnterpriseCount': IntegerField(),
        }))
        mostEnterpriseDistrict = StringField()  # 企业分布最多的区域
        overTenPercentCount = IntegerField()  # 企业占比比超过10%的区域数
        growthTrend = ListField(DictField({  # 企业数量趋势
            'year': IntegerField(),  # 年份
            'quarter': IntegerField(),  # 季度
            'count': IntegerField(),  # 企业数
            'growthRate': FloatField(),  # 增长率
        }))
        listTypeDistribution = DictField({
            'listedEnterpriseCount': IntegerField(),  # 上市企业数量
            'highTechEnterpriseCount': IntegerField(),  # 国家高新企业数量
            'specializedAndNewSMECount': IntegerField(),  # 专精特新中小企业数量
            'specializedAndNewGiantCount': IntegerField(),  # 专精特新小巨人数量
            'topEnterpriseCount': IntegerField(),  # 500强企业数量
            'gazelleEnterpriseCount': IntegerField(),  # 瞪羚企业数量
            'unicornEnterpriseCount': IntegerField(),  # 独角兽企业数量
        })
        regCapitalStats = MapField(StringField(), IntegerField())  # 注册资本分析
        enterpriseAgeStats = MapField(StringField(), IntegerField())  # 企业年龄分布
        firstIndustryStats = MapField(StringField(), IntegerField())  # 一级行业分布
        secondIndustryStats = MapField(StringField(), IntegerField())  # 二级行业分布
        strategicEmergingFirstIndustryStats = MapField(StringField(), IntegerField())  # 战新一级行业分布
        strategicEmergingSecondIndustryStats = MapField(StringField(), IntegerField())  # 战新二级行业分布
        strategicEmergingIndustryGrowthTrend = ListField(DictField({  # 战新产业总量增长率
            'year': IntegerField(),  # 年份
            'count': IntegerField(),  # 企业数
            'growthRate': FloatField(),  # 增长率
        }))
    """
    COL_NAME = 'daas_city_macro_data'

    class Field:
        _id = '_id'
        province = 'province'
        city = 'city'
        GDP = 'GDP'  # GDP（万元）
        totalCount = 'totalCount'  # 企业总数
        listedEnterpriseCount = 'listedEnterpriseCount'  # 上市企业数量
        specializedAndNewCount = 'specializedAndNewCount'  # 专精特新数量（专精特新中小企业或专精特新小巨人）
        highTechEnterpriseCount = 'highTechEnterpriseCount'  # 国家高新企业数量
        investInOtherCityCount = 'investInOtherCityCount'  # 对外投资企业数量（该城市对外地城市投资的总数量）
        patentGrantCount = 'patentGrantCount'  # 专利授权数
        patentInventionCount = 'patentInventionCount'  # 发明专利数
        lastMonthNewCount = 'lastMonthNewCount'  # 上月新增企业数
        yearOnYearRatio = 'yearOnYearRatio'  # 同比增长率（上月新增企业数对比去年同月新增企业数）
        areaDistribution = 'areaDistribution'  # 企业区域分布
        mostEnterpriseDistrict = 'mostEnterpriseDistrict'  # 企业分布最多的区域
        overTenPercentCount = 'overTenPercentCount'  # 企业占比比超过10%的区域数
        growthTrend = 'growthTrend'  # 企业数量趋势
        listTypeDistribution = 'listTypeDistribution'
        regCapitalStats = 'regCapitalStats'  # 注册资本分析
        enterpriseAgeStats = 'enterpriseAgeStats'  # 企业年龄分布
        firstIndustryStats = 'firstIndustryStats'  # 一级行业分布
        secondIndustryStats = 'secondIndustryStats'  # 二级行业分布
        strategicEmergingFirstIndustryStats = 'strategicEmergingFirstIndustryStats'  # 战新一级行业分布
        strategicEmergingSecondIndustryStats = 'strategicEmergingSecondIndustryStats'  # 战新二级行业分布
        strategicEmergingIndustryGrowthTrend = 'strategicEmergingIndustryGrowthTrend'  # 战新产业总量增长率
