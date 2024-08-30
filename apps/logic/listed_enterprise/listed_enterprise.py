#!/usr/bin/env python
# -*- coding:utf-8 -*-
"""
    listed_enterprise.py
    ~~~~~~~~~~~~~~~~~~~~~~~
    上期

    
    :author: MartinFang
    :copyright: (c) 2024, Tungee
    :date created: 2024-08-29, 11:15:18
    :python version: 3.7
"""

from ...utils.id_helper import la_id_to_name_id, name_id_to_la_id
from ...model.listed_enterprise.report_main_data import ReportMainData

MAX_PAGE_SIZE = 10


def common_report_search(search_query, sort_query, page_index, page_size, fields):
    """
    搜索上市企业财报通用搜索
    Args:
        search_query:
        sort_query:
        page_index:
        page_size:
        fields:

    Returns:
    """

    skip = (page_index - 1) * page_size
    cursor = ReportMainData.s_col.find(search_query, fields).sort(sort_query)
    total = ReportMainData.s_col.count_documents(search_query)
    result_list = list(cursor.skip(skip).limit(page_size))
    return total, result_list


def cal_report_main_data(docs):
    """
    搜索上市企业财报逻辑
    Args:
        docs:

    Returns:
    """
    if not docs:
        return None
    new_docs = []
    for doc in docs:
        report_main_data_basic = doc.pop('reportMainDataBasic') or dict()
        if not report_main_data_basic:
            continue
        # 每股指标
        share_indicators = {
            k: report_main_data_basic[k] for k in [
                'basicEPS',
                'nonDeductEPS',
                'dilutedEPS',
                'netAssetPerShare',
                'publicFundPerShare',
                'undistributedProfit',
                'operatingCashPerShare',
            ] if k in report_main_data_basic
        }
        if share_indicators:
            doc[ReportMainData.Field.shareIndicators] = share_indicators

        # 成长能力指标
        growth_indicators = {
            k: report_main_data_basic[k] for k in [
                'operatingRevenue',
                'grossProfit',
                'netProfitAttrib',
                'nonDeductNetProfit',
                'revenueYoY',
                'netProfitYoY',
                'nonDeductProfitYoY',
                'revenueRollingGrowth',
                'netProfitRollingGrowth',
                'nonDeductNetRolling',
            ] if k in report_main_data_basic
        }
        if growth_indicators:
            doc[ReportMainData.Field.growthIndicators] = growth_indicators

        # 盈利能力指标
        profit_indicators = {
            k: report_main_data_basic[k] for k in [
                'roeWeighted',
                'ROEExcluding',
                'totalAssetReturnW',
                'grossMargin',
                'netProfitMargin',
            ] if k in report_main_data_basic
        }
        if profit_indicators:
            doc[ReportMainData.Field.profitIndicators] = profit_indicators

        # 收益质量指标
        earnings_quality = {
            k: report_main_data_basic[k] for k in [
                'advancesToRevenue',
                'netCashToSales',
                'netCashToRevenue',
                'actualTaxRate',
            ] if k in report_main_data_basic
        }
        if earnings_quality:
            doc[ReportMainData.Field.earningsQuality] = earnings_quality

        # 财务风险指标
        financial_risk = {
            k: report_main_data_basic[k] for k in [
                'currentRatio',
                'quickRatio',
                'cashFlowRatio',
                'assetLiability',
                'equityMultiplier',
                'debtEquityRatio',
            ] if k in report_main_data_basic
        }
        if financial_risk:
            doc[ReportMainData.Field.financialRisk] = financial_risk

        # 运营能力指标
        operational_capacity = {
            k: report_main_data_basic[k] for k in [
                'totalAssetDays',
                'inventoryDays',
                'receivablesDays',
                'totalAssetTurnover',
                'inventoryTurnover',
                'receivablesTurnover',
            ] if k in report_main_data_basic
        }
        if operational_capacity:
            doc[ReportMainData.Field.operationalCapacity] = operational_capacity

        # 专项指标
        special_indicators = {
            k: report_main_data_basic[k] for k in [
                'depositTotal',
                'loanTotal',
                'loanDepositRatio',
                'capitalAdequacy',
                'coreCapitalRatio',
                'nonPerformingRate',
                'loanCoverageRatio',
                'capitalNet',
                'totalInvestReturn',
                'netInvestReturn',
                'earnedPremium',
                'indemnityExpend',
                'surrenderRate',
                'solvencyRatio',
                'netCapital',
                'netAsset',
                'netCapitalToAsset',
                'selfStockToNetAsset',
                'selfFixedIncomeToAsset',
                'operationRiskProvision',
                'brokerageProvision',
                'selfOperationProvision',
                'underwritingProvision',
                'marginFinancingProvision',
            ] if k in report_main_data_basic
        }
        if special_indicators:
            doc[ReportMainData.Field.specialIndicators] = special_indicators
        new_docs.append(doc)
    return new_docs


def logic_report_main_data_search(keyword, keyword_type, page_index, page_size):
    """
    搜索上市企业财报主要指标逻辑
    Args:
        keyword:
        keyword_type:
        page_index:
        page_size:

    Returns:
    """
    if any([
        not keyword,
        keyword_type not in [
            ReportMainData.Field.name,
            ReportMainData.Field.nameId,
            ReportMainData.Field.socialCreditCode,
            ReportMainData.Field.reportStockCode,
        ],
        page_index < 1,
        page_size < 1 or page_size > MAX_PAGE_SIZE,
    ]):
        return 0, 2, None
    if keyword_type == ReportMainData.Field.nameId:
        try:
            keyword = la_id_to_name_id(keyword)
        except:
            return 0, 2, None
    fields = [
        ReportMainData.Field.reportStockCode,
        ReportMainData.Field.shortName,
        ReportMainData.Field.reportDate,
        ReportMainData.Field.reportName,
        'reportMainDataBasic',
    ]
    search_query = {
        keyword_type: keyword,
        'reportMainDataBasic': {'$exists': True}
    }
    sort_query = [
        (ReportMainData.Field.reportStockCode, 1),
        (ReportMainData.Field.reportDate, -1),
    ]
    total, result_list = common_report_search(search_query, sort_query, page_index, page_size, fields)
    result_list = cal_report_main_data(result_list)
    if result_list:
        return 1, None, {
            'dataList': result_list,
            'dataCount': len(result_list),
            'dataTotal': total
        }
    return 0, 3, None


def logic_report_main_data_scan(page_index, page_size):
    """
    遍历上市企业财报主要指标逻辑
    Args:
        page_index:
        page_size:

    Returns:
    """
    if any([
        page_index < 1,
        page_size < 1 or page_size > MAX_PAGE_SIZE,
    ]):
        return 0, 2, None
    fields = [
        ReportMainData.Field.reportStockCode,
        ReportMainData.Field.shortName,
        ReportMainData.Field.reportDate,
        ReportMainData.Field.reportName,
        'reportMainDataBasic',
    ]
    search_query = {
        'reportMainDataBasic': {'$exists': True}
    }
    sort_query = [
        (ReportMainData.Field.reportStockCode, 1),
        (ReportMainData.Field.reportDate, -1),
    ]
    total, result_list = common_report_search(search_query, sort_query, page_index, page_size, fields)
    result_list = cal_report_main_data(result_list)
    if result_list:
        return 1, None, {
            'dataList': result_list,
            'dataCount': len(result_list),
            'dataTotal': total
        }
    return 0, 3, None
