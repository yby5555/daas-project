# -*- coding: utf-8 -*-
"""
    city_macro_data.py
    ~~~~~~~
    
    
    
    :author: YangYongKeng
    :copyright: (c) 2024, Tungee
    :date created: 2024-11-30
    :python version: 3.6
"""
from apps.api_internal import Error
from apps.model.macro_statistics.city_macro_data import CityMacroData


def logic_base_info(province, city):
    """
    城市基本信息
    Args:
        province:
        city:

    Returns:

    """
    if province is None and city is None:
        return 0, Error.PARAMS_ERROR, None
    if province and city is None:
        query = {
            CityMacroData.Field.province: province,
            CityMacroData.Field.city: city
        }
    else:
        query = {}
        if province:
            query[CityMacroData.Field.province] = province
        if city:
            query[CityMacroData.Field.city] = city

    fields = [
        CityMacroData.Field.province,
        CityMacroData.Field.city,
        CityMacroData.Field.GDP,
        CityMacroData.Field.totalCount,
        CityMacroData.Field.listedEnterpriseCount,
        CityMacroData.Field.specializedAndNewCount,
        CityMacroData.Field.highTechEnterpriseCount,
        CityMacroData.Field.investInOtherCityCount,
        CityMacroData.Field.patentGrantCount,
        CityMacroData.Field.patentInventionCount,
    ]

    result = CityMacroData.s_col.find_one(query, fields)
    if result:
        result.pop('_id', None)
        return 1, None, result
    else:
        return 0, Error.GET_DATA_FAIL, None


def logic_industrial_development(province, city):
    """
    产业发展
    Args:
        province:
        city:

    Returns:

    """
    if province is None and city is None:
        return 0, Error.PARAMS_ERROR, None
    if province and city is None:
        query = {
            CityMacroData.Field.province: province,
            CityMacroData.Field.city: city
        }
    else:
        query = {}
        if province:
            query[CityMacroData.Field.province] = province
        if city:
            query[CityMacroData.Field.city] = city

    fields = [
        CityMacroData.Field.province,
        CityMacroData.Field.city,
        CityMacroData.Field.areaDistribution,
        CityMacroData.Field.overTenPercentCount,
        CityMacroData.Field.lastMonthNewCount,
        CityMacroData.Field.growthTrend,
        CityMacroData.Field.listTypeDistribution,
        CityMacroData.Field.regCapitalStats,
        CityMacroData.Field.enterpriseAgeStats,
        CityMacroData.Field.firstIndustryStats,
        CityMacroData.Field.secondIndustryStats,
        CityMacroData.Field.strategicEmergingFirstIndustryStats,
        CityMacroData.Field.strategicEmergingSecondIndustryStats,
        CityMacroData.Field.strategicEmergingIndustryGrowthTrend,
    ]

    result = CityMacroData.s_col.find_one(query, fields)
    if result:
        result.pop('_id', None)
        return 1, None, result
    else:
        return 0, Error.GET_DATA_FAIL, None
