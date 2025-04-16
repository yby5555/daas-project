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
from apps.logic.industrial_merchants import query_mongo_paginate
from apps.model.macro_statistics.city_macro_data import CityMacroData
from apps.model.macro_statistics.yearbook import Yearbook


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


def logic_economic_overview(match_keyword, keyword_type):
    """
    经济概况
    Args:
        match_keyword:
        keyword_type:

    Returns:

    """
    try:
        assert keyword_type in ['province', 'city']
    except:
        return 0, Error.PARAMS_ERROR, None

    if keyword_type == 'province':
        query = {
            Yearbook.Field.province: match_keyword,
            Yearbook.Field.city: None
        }
    else:
        query = {
            keyword_type: match_keyword,
        }

    # 城市宏观数据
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

    # 年鉴数据
    gdp_list = []
    industrial_structure_list = []
    local_finance_list = []
    industrial_output_list = []
    fixed_asset_invest_list = []
    social_retail_list = []
    for doc in Yearbook.s_col.find(query, [
        Yearbook.Field.year,
        Yearbook.Field.GDP,
        Yearbook.Field.primaryIndustryPercent,
        Yearbook.Field.secondaryIndustryPercent,
        Yearbook.Field.tertiaryIndustryPercent,
        Yearbook.Field.localBudgetRevenue,
        Yearbook.Field.localBudgetExpenditure,
        Yearbook.Field.scienceTechExpenditure,
        Yearbook.Field.educationExpenditure,
        Yearbook.Field.totalIndustrialOutput,
        Yearbook.Field.scaleIndustrialOutput,
        Yearbook.Field.industrialAddedValue,
        Yearbook.Field.fixedAssetInvestmentRate,
        Yearbook.Field.retailSalesConsumerGoods,
        Yearbook.Field.retailSalesConsumerGoodsRate,
    ]).sort([(Yearbook.Field.year, -1)]):
        # GDP
        if doc.get(Yearbook.Field.GDP):
            gdp_list.append({
                Yearbook.Field.GDP: doc[Yearbook.Field.GDP],
                Yearbook.Field.year: doc[Yearbook.Field.year]
            })

        # 产业结构
        industrial_structure = {}
        if doc.get(Yearbook.Field.primaryIndustryPercent):
            industrial_structure[Yearbook.Field.primaryIndustryPercent] = doc[Yearbook.Field.primaryIndustryPercent]
            if doc.get(Yearbook.Field.GDP):
                industrial_structure['primaryIndustryGDP'] = (doc[Yearbook.Field.GDP] * doc[Yearbook.Field.primaryIndustryPercent]) / 100
        if doc.get(Yearbook.Field.secondaryIndustryPercent):
            industrial_structure[Yearbook.Field.secondaryIndustryPercent] = doc[Yearbook.Field.secondaryIndustryPercent]
            if doc.get(Yearbook.Field.GDP):
                industrial_structure['secondIndustryGDP'] = (doc[Yearbook.Field.GDP] * doc[Yearbook.Field.secondaryIndustryPercent]) / 100
        if doc.get(Yearbook.Field.tertiaryIndustryPercent):
            industrial_structure[Yearbook.Field.tertiaryIndustryPercent] = doc[Yearbook.Field.tertiaryIndustryPercent]
            if doc.get(Yearbook.Field.GDP):
                industrial_structure['tertiaryIndustryGDP'] = (doc[Yearbook.Field.GDP] * doc[Yearbook.Field.tertiaryIndustryPercent]) / 100
        if industrial_structure:
            industrial_structure_list.append({
                Yearbook.Field.year: doc[Yearbook.Field.year],
                **industrial_structure
            })

        # 地方财政
        local_finance = {}
        if doc.get(Yearbook.Field.localBudgetRevenue):
            local_finance[Yearbook.Field.localBudgetRevenue] = doc[Yearbook.Field.localBudgetRevenue]
        if doc.get(Yearbook.Field.localBudgetExpenditure):
            local_finance[Yearbook.Field.localBudgetExpenditure] = doc[Yearbook.Field.localBudgetExpenditure]
        if doc.get(Yearbook.Field.scienceTechExpenditure):
            local_finance[Yearbook.Field.scienceTechExpenditure] = doc[Yearbook.Field.scienceTechExpenditure]
        if doc.get(Yearbook.Field.educationExpenditure):
            local_finance[Yearbook.Field.educationExpenditure] = doc[Yearbook.Field.educationExpenditure]
        if local_finance:
            local_finance_list.append({
                Yearbook.Field.year: doc[Yearbook.Field.year],
                **local_finance,
            })

        # 工业产值
        industrial_output = {}
        if doc.get(Yearbook.Field.totalIndustrialOutput):
            industrial_output[Yearbook.Field.totalIndustrialOutput] = doc[Yearbook.Field.totalIndustrialOutput]
        if doc.get(Yearbook.Field.scaleIndustrialOutput):
            industrial_output[Yearbook.Field.scaleIndustrialOutput] = doc[Yearbook.Field.scaleIndustrialOutput]
        if doc.get(Yearbook.Field.industrialAddedValue):
            industrial_output[Yearbook.Field.industrialAddedValue] = doc[Yearbook.Field.industrialAddedValue]
        if industrial_output:
            industrial_output_list.append({
                Yearbook.Field.year: doc[Yearbook.Field.year],
                **industrial_output
            })

        # 固定资产投资
        if doc.get(Yearbook.Field.fixedAssetInvestmentRate):
            fixed_asset_invest_list.append({
                Yearbook.Field.year: doc[Yearbook.Field.year],
                Yearbook.Field.fixedAssetInvestmentRate: doc[Yearbook.Field.fixedAssetInvestmentRate],
            })

        # 社会消费品零售
        social_retail = {}
        if doc.get(Yearbook.Field.retailSalesConsumerGoods):
            social_retail[Yearbook.Field.retailSalesConsumerGoods] = doc[Yearbook.Field.retailSalesConsumerGoods]
        if doc.get(Yearbook.Field.retailSalesConsumerGoodsRate):
            social_retail[Yearbook.Field.retailSalesConsumerGoodsRate] = doc[Yearbook.Field.retailSalesConsumerGoodsRate]
        if social_retail:
            social_retail_list.append({
                Yearbook.Field.year: doc[Yearbook.Field.year],
                **social_retail
            })

    result.update({
        'gdpList': gdp_list,
        'industrialStructureList': industrial_structure_list,
        'localFinanceList': local_finance_list,
        'industrialOutputList': industrial_output_list,
        'fixedAssetInvestList': fixed_asset_invest_list,
        'socialRetailList': social_retail_list,
    })

    if result:
        return 1, None, result
    else:
        return 0, Error.GET_DATA_FAIL, None


def logic_infrastructure(match_keyword, keyword_type):
    """
    基础建设
    Args:
        match_keyword:
        keyword_type:

    Returns:

    """
    try:
        assert keyword_type in ['province', 'city']
    except:
        return 0, Error.PARAMS_ERROR, None

    if keyword_type == 'province':
        query = {
            Yearbook.Field.province: match_keyword,
            Yearbook.Field.city: None
        }
    else:
        query = {
            keyword_type: match_keyword,
        }

    fields = [
        Yearbook.Field.province,
        Yearbook.Field.city,
        Yearbook.Field.year,
        Yearbook.Field.schoolData,
        Yearbook.Field.primarySchoolData,
        Yearbook.Field.middleSchoolData,
        Yearbook.Field.secVocSchoolData,
        Yearbook.Field.higherSchoolData,
        Yearbook.Field.hospitalData,
        Yearbook.Field.resourceData,
    ]

    province = ''
    city = ''
    school_data_list = []
    primary_school_data_list = []
    middle_school_data_list = []
    sec_voc_school_data_list = []
    higher_school_data_list = []
    hospital_data_list = []
    resource_data_list = []
    for doc in Yearbook.s_col.find(query, fields).sort([(Yearbook.Field.year, -1)]):
        if doc.get(Yearbook.Field.province):
            province = doc[Yearbook.Field.province]
        if doc.get(Yearbook.Field.city):
            city = doc[Yearbook.Field.city]
        if doc.get(Yearbook.Field.schoolData):
            school_data_list.append({
                **doc[Yearbook.Field.schoolData],
                Yearbook.Field.year: doc[Yearbook.Field.year]
            })
        if doc.get(Yearbook.Field.primarySchoolData):
            primary_school_data_list.append({
                **doc[Yearbook.Field.primarySchoolData],
                Yearbook.Field.year: doc[Yearbook.Field.year]
            })
        if doc.get(Yearbook.Field.middleSchoolData):
            middle_school_data_list.append({
                **doc[Yearbook.Field.middleSchoolData],
                Yearbook.Field.year: doc[Yearbook.Field.year]
            })
        if doc.get(Yearbook.Field.secVocSchoolData):
            sec_voc_school_data_list.append({
                **doc[Yearbook.Field.secVocSchoolData],
                Yearbook.Field.year: doc[Yearbook.Field.year]
            })
        if doc.get(Yearbook.Field.higherSchoolData):
            higher_school_data_list.append({
                **doc[Yearbook.Field.higherSchoolData],
                Yearbook.Field.year: doc[Yearbook.Field.year]
            })
        if doc.get(Yearbook.Field.hospitalData):
            hospital_data_list.append({
                **doc[Yearbook.Field.hospitalData],
                Yearbook.Field.year: doc[Yearbook.Field.year]
            })
        if doc.get(Yearbook.Field.resourceData):
            resource_data_list.append({
                **doc[Yearbook.Field.resourceData],
                Yearbook.Field.year: doc[Yearbook.Field.year]
            })

    result = {
        Yearbook.Field.province: province,
        Yearbook.Field.city: city,
        Yearbook.Field.schoolData: school_data_list,
        Yearbook.Field.primarySchoolData: primary_school_data_list,
        Yearbook.Field.middleSchoolData: middle_school_data_list,
        Yearbook.Field.secVocSchoolData: sec_voc_school_data_list,
        Yearbook.Field.higherSchoolData: higher_school_data_list,
        Yearbook.Field.hospitalData: hospital_data_list,
        Yearbook.Field.resourceData: resource_data_list
    }

    if result:
        return 1, None, result
    else:
        return 0, Error.GET_DATA_FAIL, None

