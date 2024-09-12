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
from apps.api_internal import Error, MAX_PAGE_SIZE
from apps.utils.id_helper import la_id_to_name_id, name_id_to_la_id
from apps.model.listed_enterprise.report_main_data import ReportMainData
from apps.model.listed_enterprise.report_balance import ReportBalance


def common_report_search(model, search_query, sort_query, page_index, page_size, fields):
    """
    搜索上市企业财报通用搜索
    Args:
        model:
        search_query:
        sort_query:
        page_index:
        page_size:
        fields:

    Returns:
    """

    skip = (page_index - 1) * page_size
    cursor = model.s_col.find(search_query, fields).sort(sort_query)
    total = model.s_col.count_documents(search_query)
    result_list = list(cursor.skip(skip).limit(page_size))
    return total, result_list


def cal_report_main_data(docs):
    """
    上市企业财报主要指标处理逻辑
    Args:
        docs:

    Returns:
    """
    if not docs:
        return None
    new_docs = []
    for doc in docs:
        report_main_data_detail = doc.pop('reportMainDataDetail') or dict()
        if not report_main_data_detail:
            continue
        # 每股指标
        share_indicators = {
            k: report_main_data_detail[k] for k in [
                'basicEPS',
                'nonDeductEPS',
                'dilutedEPS',
                'netAssetPerShare',
                'publicFundPerShare',
                'undistributedProfit',
                'operatingCashPerShare',
            ] if k in report_main_data_detail
        }
        if share_indicators:
            doc[ReportMainData.Field.shareIndicators] = share_indicators

        # 成长能力指标
        growth_indicators = {
            k: report_main_data_detail[k] for k in [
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
            ] if k in report_main_data_detail
        }
        if growth_indicators:
            doc[ReportMainData.Field.growthIndicators] = growth_indicators

        # 盈利能力指标
        profit_indicators = {
            k: report_main_data_detail[k] for k in [
                'roeWeighted',
                'ROEExcluding',
                'totalAssetReturnW',
                'grossMargin',
                'netProfitMargin',
            ] if k in report_main_data_detail
        }
        if profit_indicators:
            doc[ReportMainData.Field.profitIndicators] = profit_indicators

        # 收益质量指标
        earnings_quality = {
            k: report_main_data_detail[k] for k in [
                'advancesToRevenue',
                'netCashToSales',
                'netCashToRevenue',
                'actualTaxRate',
            ] if k in report_main_data_detail
        }
        if earnings_quality:
            doc[ReportMainData.Field.earningsQuality] = earnings_quality

        # 财务风险指标
        financial_risk = {
            k: report_main_data_detail[k] for k in [
                'currentRatio',
                'quickRatio',
                'cashFlowRatio',
                'assetLiability',
                'equityMultiplier',
                'debtEquityRatio',
            ] if k in report_main_data_detail
        }
        if financial_risk:
            doc[ReportMainData.Field.financialRisk] = financial_risk

        # 运营能力指标
        operational_capacity = {
            k: report_main_data_detail[k] for k in [
                'totalAssetDays',
                'inventoryDays',
                'receivablesDays',
                'totalAssetTurnover',
                'inventoryTurnover',
                'receivablesTurnover',
            ] if k in report_main_data_detail
        }
        if operational_capacity:
            doc[ReportMainData.Field.operationalCapacity] = operational_capacity

        # 专项指标
        special_indicators = {
            k: report_main_data_detail[k] for k in [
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
            ] if k in report_main_data_detail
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
    # 验证查询参数
    try:
        assert keyword
        assert keyword_type in [
            ReportMainData.Field.name,
            ReportMainData.Field.nameId,
            ReportMainData.Field.socialCreditCode,
            ReportMainData.Field.reportStockCode,
        ]
    except AssertionError:
        return 0, Error.PARAMS_ERROR, None

    # 验证翻页参数
    try:
        assert page_index > 0 and page_size <= MAX_PAGE_SIZE
    except (AssertionError, TypeError):
        return 0, Error.PARAMS_ERROR, None

    # nameId转换
    try:
        if keyword_type == ReportMainData.Field.nameId:
            keyword = la_id_to_name_id(keyword)
    except:
        return 0, Error.PARAMS_ERROR, None

    fields = [
        ReportMainData.Field.reportStockCode,
        ReportMainData.Field.shortName,
        ReportMainData.Field.reportDate,
        ReportMainData.Field.reportName,
        'reportMainDataDetail',
    ]
    search_query = {
        keyword_type: keyword,
        'reportMainDataDetail': {'$exists': True}
    }
    sort_query = [
        (ReportMainData.Field.reportStockCode, 1),
        (ReportMainData.Field.reportDate, -1),
    ]
    total, result_list = common_report_search(ReportMainData, search_query, sort_query, page_index, page_size, fields)
    result_list = cal_report_main_data(result_list)
    if result_list:
        return 1, None, {
            'dataList': result_list,
            'dataCount': len(result_list),
            'dataTotal': total
        }
    return 0, Error.GET_DATA_FAIL, None


def logic_report_main_data_scan(page_index, page_size):
    """
    遍历上市企业财报主要指标逻辑
    Args:
        page_index:
        page_size:

    Returns:
    """
    # 验证翻页参数
    try:
        assert page_index > 0 and page_size <= MAX_PAGE_SIZE
    except (AssertionError, TypeError):
        return 0, Error.PARAMS_ERROR, None
    fields = [
        ReportMainData.Field.reportStockCode,
        ReportMainData.Field.shortName,
        ReportMainData.Field.reportDate,
        ReportMainData.Field.reportName,
        'reportMainDataDetail',
    ]
    search_query = {
        'reportMainDataDetail': {'$exists': True}
    }
    sort_query = [
        (ReportMainData.Field.reportStockCode, 1),
        (ReportMainData.Field.reportDate, -1),
    ]
    total, result_list = common_report_search(ReportMainData, search_query, sort_query, page_index, page_size, fields)
    result_list = cal_report_main_data(result_list)
    if result_list:
        return 1, None, {
            'dataList': result_list,
            'dataCount': len(result_list),
            'dataTotal': total
        }
    return 0, Error.GET_DATA_FAIL, None


def cal_report_balance(docs):
    """
    上市企业财报资产负债处理逻辑
    Args:
        docs:

    Returns:
    """
    if not docs:
        return None
    new_docs = []
    for doc in docs:
        report_balance_detail = doc.pop('reportBalanceDetail') or dict()
        if not report_balance_detail:
            continue
        # 资产
        assets = {
            k: report_balance_detail[k] for k in [
                'monetaryFunds',
                'settleExcessReserve',
                'lendFund',
                'tradeFinancialAssetNotFvtpl',
                'fundFinancing',
                'urrReinsuranceReceivables',
                'tradeFinancialAsset',
                'appointedFvtplFinancialAsset',
                'derivativeFinancialAsset',
                'noteAccountsReceivable',
                'notesReceivable',
                'accountsReceivable',
                'financeReceivables',
                'prepayments',
                'premiumReceivable',
                'reinsuranceReceivables',
                'reinsuranceContractReserveReceivable',
                'totalOtherReceivables',
                'interestReceivable',
                'dividendReceivable',
                'otherReceivables',
                'exportRefundReceivable',
                'subsidyReceivable',
                'internalReceivables',
                'buyResaleFinancialAsset',
                'amortizedCostFinancialAsset',
                'fvtoicFinancialAsset',
                'inventory',
                'contractAssets',
                'holdForSaleAsset',
                'noncurrentAssetDueWithinOneYear',
                'otherCurrentAssets',
                'currentAssetOther',
                'currentAssetBalance',
                'totalCurrentAssets',
                'loanAdvance',
                'creditorInvestment',
                'amortizedCostNonCurrentFinancialAsset',
                'otherCreditInvestments',
                'fvtoicNonCurrentFinancialAsset',
                'availableForSaleFinancialAsset',
                'holdMaturityInvestment',
                'longTermReceivables',
                'longTermEquityInvestment',
                'otherEquityInvestments',
                'otherNoncurrentFinancialAssets',
                'investmentRealEstate',
                'fixedAsset',
                'constructionInProgress',
                'useRightAsset',
                'projectMaterials',
                'fixedAssetDisposal',
                'productiveBiologyAsset',
                'oilAndGasAsset',
                'intangibleAsset',
                'developmentExpense',
                'goodwill',
                'longTermPrepaidExpense',
                'deferredTaxAssets',
                'otherNoncurrentAssets',
                'noncurrentAssetOther',
                'noncurrentAssetBalance',
                'totalNoncurrentAssets',
                'assetOther',
                'assetBalance',
                'totalAssets',
                'customerDeposit',
                'customerCreditDeposit',
                'customerExcessReserve',
                'creditExcessReserve',
                'financialSecurity',
                'receivables',
                'refundDepositPay',
                'tradeSeatFee',
                'otherAssets',
                'ocrReinsuranceReceivables',
                'reinsuranceContractReceivable',
                'reinsuranceLifeInsuranceReserveReceivable',
                'reinsuranceHealthInsuranceReserveReceivable',
                'insuredPledgeLoan',
                'creditorPlanInvestment',
                'timeDeposits',
                'investmentReceivable',
                'refundCapitalDeposit',
                'independentAccountAsset',
                'cashAndDepositsWithCentralBank',
                'depositWithFinancialInstitutions',
                'preciousMetal',
                'investmentSubsidiary',
                'investmentInJointVentures',
                'pendingMortgageAsset',
                'mortgageAssetImpairment',
                'netPendingMortgageAsset',
            ] if k in report_balance_detail
        }
        if assets:
            doc[ReportBalance.Field.assets] = assets

        # 负债
        liabilities = {
            k: report_balance_detail[k] for k in [
                'shortLoan',
                'loanFromCentralBank',
                'acceptDepositsFromFinancialInstitutions',
                'borrowFund',
                'tradeFinancialLiabilityNotFvtpl',
                'fvtplFinancialLiability',
                'tradeFinancialLiability',
                'appointedFvtplFinancialLiability',
                'derivativeFinancialLiability',
                'noteAccountsPayable',
                'notePayable',
                'accountsPayable',
                'advancesReceivables',
                'contractLiability',
                'sellRepurchaseFinancialAsset',
                'feeCommissionPayable',
                'staffSalaryPayable',
                'taxesPayable',
                'totalOtherPayables',
                'interestPayable',
                'dividendPayable',
                'otherPayables',
                'internalPayables',
                'predictCurrentLiabilities',
                'insuranceContractReserve',
                'agentTradeSecurities',
                'agentUnderwriteSecurities',
                'amortizedCostFinancialLiability',
                'shortTermBondPayable',
                'holdForSaleLiabilities',
                'noncurrentLiabilitiesDueWithinOneYear',
                'otherCurrentLiabilities',
                'currentLiabilitiesOther',
                'currentLiabilitiesBalance',
                'totalCurrentLiabilities',
                'longTermLoan',
                'amortizedCostNonCurrentFinancialLiability',
                'bondsPayable',
                'preferredSharesPayable',
                'perpetualBondsPayable',
                'leaseLiabilities',
                'longTermPayables',
                'longTermStaffSalaryPayable',
                'specialPayable',
                'predictLiability',
                'deferIncome',
                'deferredTaxLiabilities',
                'otherNoncurrentLiabilities',
                'noncurrentLiabilitiesOther',
                'noncurrentLiabilitiesBalance',
                'totalNoncurrentLiabilities',
                'liabilitiesOther',
                'liabilitiesBalance',
                'totalLiabilities',
                'pledgeLoan',
                'shortTermFinancingPayable',
                'creditAgentSecurities',
                'otherLiabilities',
                'interbankAndFinancialInstitutionsDeposits',
                'refundDepositReceived',
                'acceptDeposits',
                'advancesReceived',
                'advancePremium',
                'compensatePayable',
                'policyBonusPayable',
                'insuredDepositInvestment',
                'unexpiredLiabilityReserve',
                'unpaidClaimReserve',
                'lifeInsuranceReserve',
                'healthInsuranceReserve',
                'subBondPayable',
                'independentAccountLiability',
                'outwardRemit',
                'depositCertificateAndNotePayable',
                'depositCertificate',
            ] if k in report_balance_detail
        }
        if liabilities:
            doc[ReportBalance.Field.liabilities] = liabilities

        # 所有者权益(或股东权益)
        owner_equity = {
            k: report_balance_detail[k] for k in [
                'shareCapital',
                'otherEquityTools',
                'preferredShares',
                'otherEquityToolsBond',
                'otherEquityOther',
                'capitalReserve',
                'otherComprehensiveIncome',
                'specialReserve',
                'surplusReserve',
                'generalRiskReserve',
                'unconfirmedInvestmentLoss',
                'unassignedProfit',
                'assignCashDividend',
                'convertDifference',
                'parentEquityOther',
                'parentEquityBalance',
                'totalParentEquity',
                'minorityEquity',
                'equityOther',
                'equityBalance',
                'totalEquity',
                'liabilitiesEquityOther',
                'liabilitiesEquityBalance',
                'totalLiabilitiesEquity',
                'auditOpinionDomestic',
                'auditOpinionOverseas',
                'treasuryShares',
                'tradeRiskReserve',
                'investmentRevaluationReserve',
                'hedgeReserve',
                'adviceAssignDividend',
            ] if k in report_balance_detail
        }
        if owner_equity:
            doc[ReportBalance.Field.ownerEquity] = owner_equity

        new_docs.append(doc)

    return new_docs


def logic_report_balance_search(keyword, keyword_type, page_index, page_size):
    """
    搜索上市企业财报资产负债逻辑
    Args:
        keyword:
        keyword_type:
        page_index:
        page_size:

    Returns:
    """
    # 验证查询参数
    try:
        assert keyword
        assert keyword_type in [
            ReportBalance.Field.name,
            ReportBalance.Field.nameId,
            ReportBalance.Field.socialCreditCode,
            ReportBalance.Field.reportStockCode,
        ]
    except AssertionError:
        return 0, Error.PARAMS_ERROR, None

    # 验证翻页参数
    try:
        assert page_index > 0 and page_size <= MAX_PAGE_SIZE
    except (AssertionError, TypeError):
        return 0, Error.PARAMS_ERROR, None

    # nameId转换
    try:
        if keyword_type == ReportBalance.Field.nameId:
            keyword = la_id_to_name_id(keyword)
    except:
        return 0, Error.PARAMS_ERROR, None

    fields = [
        ReportBalance.Field.reportStockCode,
        ReportBalance.Field.shortName,
        ReportBalance.Field.reportDate,
        ReportBalance.Field.reportName,
        'reportBalanceDetail',
    ]
    search_query = {
        keyword_type: keyword,
        'reportBalanceDetail': {'$exists': True}
    }
    sort_query = [
        (ReportBalance.Field.reportStockCode, 1),
        (ReportBalance.Field.reportDate, -1),
    ]
    total, result_list = common_report_search(ReportBalance, search_query, sort_query, page_index, page_size, fields)
    result_list = cal_report_balance(result_list)
    if result_list:
        return 1, None, {
            'dataList': result_list,
            'dataCount': len(result_list),
            'dataTotal': total
        }
    return 0, Error.GET_DATA_FAIL, None


def logic_report_balance_scan(page_index, page_size):
    """
        遍历上市企业财报资产负债逻辑
        Args:
            page_index:
            page_size:

        Returns:
        """
    # 验证翻页参数
    try:
        assert page_index > 0 and page_size <= MAX_PAGE_SIZE
    except (AssertionError, TypeError):
        return 0, Error.PARAMS_ERROR, None
    fields = [
        ReportBalance.Field.reportStockCode,
        ReportBalance.Field.shortName,
        ReportBalance.Field.reportDate,
        ReportBalance.Field.reportName,
        'reportBalanceDetail',
    ]
    search_query = {
        'reportBalanceDetail': {'$exists': True}
    }
    sort_query = [
        (ReportBalance.Field.reportStockCode, 1),
        (ReportBalance.Field.reportDate, -1),
    ]
    total, result_list = common_report_search(ReportBalance, search_query, sort_query, page_index, page_size, fields)
    result_list = cal_report_balance(result_list)
    if result_list:
        return 1, None, {
            'dataList': result_list,
            'dataCount': len(result_list),
            'dataTotal': total
        }
    return 0, Error.GET_DATA_FAIL, None
