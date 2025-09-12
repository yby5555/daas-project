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
from apps.model.listed_enterprise.report_income import ReportIncome
from apps.model.listed_enterprise.report_cashflow import ReportCashflow
from apps.model.listed_enterprise.report_main_business_analysis import ReportMainBusinessAnalysis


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
    if sort_query:
        sort_query.append(('_id', 1))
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


def cal_report_income(docs):
    """
    上市企业财报利润处理逻辑
    Args:
        docs:

    Returns:
    """
    if not docs:
        return None
    new_docs = []
    for doc in docs:
        report_income_detail = doc.pop('reportIncomeDetail') or dict()
        if not report_income_detail:
            continue
        # 营业收入
        operating_income = {
            k: report_income_detail[k] for k in [
                'totalOperateIncome',
                'operateIncome',
                'interestIncome',
                'earnedPremium',
                'feeCommissionIncome',
                'otherBusinessIncome',
                'toiOther',
                'totalOperateCost',
                'operateCost',
                'interestExpense',
                'feeCommissionExpense',
                'researchExpense',
                'surrenderValue',
                'netCompensateExpense',
                'netContractReserve',
                'policyBonusExpense',
                'reinsuranceExpense',
                'otherBusinessCost',
                'operateTaxAdd',
                'saleExpense',
                'manageExpense',
                'financeExpense',
                'feeInterestExpense',
                'feeInterestIncome',
                'assetImpairmentLoss',
                'creditImpairmentLoss',
                'totalOperatingCostOther',
                'feeCommissionNetIncome',
                'agentSecurityNetIncome',
                'securityUnderwriteNetIncome',
                'assetManageNetIncome',
                'financeAdviserNetIncome',
                'recommendNetIncome',
                'fundManageNetIncome',
                'fundSaleNetIncome',
                'brokerNetIncome',
                'commissionNetIncomeOther',
                'interestNetIncome',
                'operateIncomeOther',
                'operateIncomeBalance',
                'operateExpense',
                'businessManageExpense',
                'operateExpenseOther',
                'operateExpenseBalance',
                'insuranceIncome',
                'reinsuranceIncome',
                'reinsurancePremium',
                'extractUnexpiredReserve',
                'earnedPremiumBalance',
                'bankInterestNetIncome',
                'bankInterestIncome',
                'bankInterestExpense',
                'uninsuranceCNI',
                'uninsuranceCI',
                'uninsuranceCE',
                'fairValueChange',
                'afaFairValueChange',
                'compensateExpense',
                'amortizeCompensateExpense',
                'extractInsuranceReserve',
                'amortizeInsuranceReserve',
                'amortizeReinsuranceExpense',
                'effectNetProfitBalance',
            ] if k in report_income_detail
        }
        if operating_income:
            doc[ReportIncome.Field.operatingIncome] = operating_income

        # 其他经营收益
        other_operating_income = {
            k: report_income_detail[k] for k in [
                'fairValueChangeIncome',
                'investIncome',
                'investJointIncome',
                'netExposureIncome',
                'exchangeIncome',
                'assetDisposalIncome',
                'assetImpairmentIncome',
                'creditImpairmentIncome',
                'otherIncome',
                'operateProfitOther',
                'operateProfitBalance',
                'operateProfit',
                'nonbusinessIncome',
                'noncurrentDisposalIncome',
                'nonbusinessExpense',
                'noncurrentDisposalLoss',
                'effectTPOther',
                'totalProfitBalance',
                'totalProfit',
                'incomeTax',
                'effectNetProfitOther',
                'unconfirmedInvestmentLoss',
                'netProfit',
                'preCombineProfit',
                'continuedNetProfit',
                'discontinuedNetProfit',
                'parentNetProfit',
                'minorityInterest',
                'deductParentNetProfit',
                'netProfitOther',
                'netProfitBalance',
            ] if k in report_income_detail
        }
        if other_operating_income:
            doc[ReportIncome.Field.otherOperatingIncome] = other_operating_income

        # 每股收益
        earnings_per_share = {
            k: report_income_detail[k] for k in [
                'basicEPS',
                'dilutedEPS',
                'otherComprehensiveIncome',
                'parentOCI',
                'minorityOCI',
                'totalComprehensiveIncome',
                'parentTCI',
                'minorityTCI',
                'opinionType',

            ] if k in report_income_detail
        }
        if earnings_per_share:
            doc[ReportIncome.Field.earningsPerShare] = earnings_per_share

        new_docs.append(doc)

    return new_docs


def logic_report_income_search(keyword, keyword_type, page_index, page_size):
    """
    搜索上市企业财报利润逻辑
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
            ReportIncome.Field.name,
            ReportIncome.Field.nameId,
            ReportIncome.Field.socialCreditCode,
            ReportIncome.Field.reportStockCode,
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
        if keyword_type == ReportIncome.Field.nameId:
            keyword = la_id_to_name_id(keyword)
    except:
        return 0, Error.PARAMS_ERROR, None

    fields = [
        ReportIncome.Field.reportStockCode,
        ReportIncome.Field.shortName,
        ReportIncome.Field.reportDate,
        ReportIncome.Field.reportName,
        'reportIncomeDetail',
    ]
    search_query = {
        keyword_type: keyword,
        'reportIncomeDetail': {'$exists': True}
    }
    sort_query = [
        (ReportIncome.Field.reportStockCode, 1),
        (ReportIncome.Field.reportDate, -1),
    ]
    total, result_list = common_report_search(ReportIncome, search_query, sort_query, page_index, page_size, fields)
    result_list = cal_report_income(result_list)
    if result_list:
        return 1, None, {
            'dataList': result_list,
            'dataCount': len(result_list),
            'dataTotal': total
        }
    return 0, Error.GET_DATA_FAIL, None


def logic_report_income_scan(page_index, page_size):
    """
        遍历上市企业财报利润逻辑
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
        ReportIncome.Field.reportStockCode,
        ReportIncome.Field.shortName,
        ReportIncome.Field.reportDate,
        ReportIncome.Field.reportName,
        'reportIncomeDetail',
    ]
    search_query = {
        'reportIncomeDetail': {'$exists': True}
    }
    sort_query = [
        (ReportIncome.Field.reportStockCode, 1),
        (ReportIncome.Field.reportDate, -1),
    ]
    total, result_list = common_report_search(ReportIncome, search_query, sort_query, page_index, page_size, fields)
    result_list = cal_report_income(result_list)
    if result_list:
        return 1, None, {
            'dataList': result_list,
            'dataCount': len(result_list),
            'dataTotal': total
        }
    return 0, Error.GET_DATA_FAIL, None


def cal_report_cashflow(docs):
    """
    上市企业财报现金流处理逻辑
    Args:
        docs:

    Returns:
    """
    if not docs:
        return None
    new_docs = []
    for doc in docs:
        report_cashflow_detail = doc.pop('reportCashflowDetail') or dict()
        if not report_cashflow_detail:
            continue
        # 经营活动产生的现金流量
        operating_cashflow = {
            k: report_cashflow_detail[k] for k in [
                'salesServices',
                'depInterbkAdd',
                'loanPbcAdd',
                'ofiBfAdd',
                'recvOrigPrem',
                'recvReins',
                'insInvAdd',
                'tfaAdd',
                'intComRecv',
                'borrowFundAdd',
                'loanAdvRed',
                'repoBusAdd',
                'taxRefundRecv',
                'receiveOtherOperate',
                'opInFlowOth',
                'opInFlowBal',
                'totalOpInFlow',
                'buyServices',
                'loanAdvAdd',
                'pbcInterbkAdd',
                'origCompPay',
                'intComPay',
                'payPolicyBonus',
                'staffPay',
                'allTaxPay',
                'payOthOperate',
                'operateOutflowOther',
                'opOutFlowBal',
                'opOutFlow',
                'opNetCashOth',
                'operateNetCashBalance',
                'netCashOperate',
                'otherFinToolAdd',
                'underwriteSec',
                'receiveAgentTrade',
                'buyResaleRecv',
                'agncyUW',
                'tradeSettleAdd',
                'dirInvAdd',
                'buyResalePay',
                'tfaRed',
                'otherFinToolRed',
                'borrowFundReduce',
                'tradeSettleRed',
                'directInvestRed',
                'lendFundAdd',
                'repoBizRed',
                'payAgentTrade',
                'tradeFinAssetRecv',
                'bankSecLendAdd',
                'pbcInterbankRed',
                'bankSecRepoAdd',
                'bankSecResaleRed',
                'payReins',
                'bankSecurityLendReduce',
                'bankSecResaleAdd',
                'bankSecRepoRed',
                'insuredInvestRed',
                'tradeFinAssetPay',
                'depositIofiOther',
                'custDepAdd',
                'iofiAdd',
                'pbcIofiRed',
                'depPbcRed',
                'depIofiRed',
                'borrowRepoAdd',
                'sellRepoAdd',
                'lendResaleRed',
                'lendFundRed',
                'buyResaleRed',
                'netCd',
                'tradeFinLiabAdd',
                'recvInterest',
                'commRecv',
                'mortgAssetDisposal',
                'writeOffLoanWdr',
                'loanPbcRed',
                'pbcIofiAdd',
                'depPbcAdd',
                'depositIofiAdd',
                'interbkOthRed',
                'cdIssRed',
                'lendResAdd',
                'resaleBuyAdd',
                'borrowRepoRed',
                'sellRepoRed',
                'tradeFinAssetAdd',
                'tradeFinLiabReduce',
                'interestPayCash',
                'commPay',
                'finLeaseBuy',
                'accRecAdd',
                'recvDivdndProfit',
                'disposalSubsidiaryJoint',
            ] if k in report_cashflow_detail
        }
        if operating_cashflow:
            doc[ReportCashflow.Field.operatingCashflow] = operating_cashflow

        # 投资活动产生的现金流量
        investing_cashflow = {
            k: report_cashflow_detail[k] for k in [
                'withdrawInvest',
                'invInc',
                'disposalLongAsset',
                'disposalSubsidiary',
                'pledTDReduce',
                'othInvRecv',
                'investInflowOther',
                'invInFlowBal',
                'totalInvestInflow',
                'consLongAsset',
                'investPayCash',
                'pledLoanAdd',
                'obtainSubsidiaryOther',
                'pledTDAdd',
                'othInvPay',
                'investOutflowOther',
                'investOutflowBalance',
                'totalInvOutFlow',
                'investNetCashOther',
                'invNetCashBal',
                'netCashInv',
                'acceptInvestCash',
                'subsidiaryInvest',
                'loanCashRecv',
                'bondIss',
                'otherFinRecv',
                'financeInflowOther',
                'finInFlowBal',
                'totalFinInflow',
                'debtCashPay',
                'assignDividendProfit',
                'subsidiaryDividend',
                'buySubsidiaryEq',
                'payOtherFinance',
                'subCashRed',
                'finOutFlowOth',
                'financeOutflowBalance',
                'totalFinOutFlow',
                'finNetCashOth',
                'financeNetCashBal',
                'netCashFinance',
                'rateChangeEffect',
                'cceAddOth',
                'cceAddBal',
                'cceAdd',
                'begCce',
                'endCceOther',
                'endCceBal',
                'endCce',
                'disAFSAdd',
                'disposalAfaReduce',
                'insPl',
                'subOthPur',
                'disposalSubsidiaryOut',
            ] if k in report_cashflow_detail
        }
        if investing_cashflow:
            doc[ReportCashflow.Field.investingCashflow] = investing_cashflow

        # 筹资活动产生的现金流量
        financing_cashflow = {
            k: report_cashflow_detail[k] for k in [
                'recvSellRepo',
                'sellRepoPay',
                'subBndIss',
                'othBondIss',
                'issueCd',
                'receiveAddEquity',
                'bondIntPay',
                'issueSharesExpense',
            ] if k in report_cashflow_detail
        }
        if financing_cashflow:
            doc[ReportCashflow.Field.financingCashflow] = financing_cashflow

        # 补充资料
        supplementary_info = {
            k: report_cashflow_detail[k] for k in [
                'netProfit',
                'minorInterest',
                'assImp',
                'faIrDep',
                'oilGasBioDepr',
                'irDepr',
                'iaAmortize',
                'lpeAmortize',
                'defIncAmor',
                'prepaidExpReduce',
                'accExpAdd',
                'disposalLongAssetLoss',
                'fasScrapLoss',
                'fairValueLoss',
                'finExpense',
                'invLoss',
                'defTax',
                'dtAssetRed',
                'dtLiabAdd',
                'predictLiabAdd',
                'inventoryRed',
                'opRecvRed',
                'operatePayableAdd',
                'otherValues',
                'opNetCashOthNote',
                'opNetCashBalNote',
                'netCashOperateNote',
                'debtToCap',
                'convertBond1Year',
                'finLeaseObt',
                'uninvolveInvestFinOther',
                'endCash',
                'beginCash',
                'endCashEq',
                'beginCashEq',
                'cceAddOtherNote',
                'cceBalNote',
                'cceAddNote',
                'opinionType',
                'solOpTy',
                'iaLpeAmor',
                'longAssAmor',
                'exchLoss',
                'tradeFinAssetRed',
                'afaRed',
                'fbOperateNetCashOther',
                'fbOperateNetCashBalance',
                'fbNetCashOperate',
                'stkCceAddOth',
                'fbCceAddBal',
                'stkCceAdd',
                'predLiabProv',
                'extractInsuranceReserve',
                'extractUnexpireRes',
                'fixAssDepr',
                'finAssetRed',
                'insOpNetCashOth',
                'fbOpNetCashBal',
                'fbNetCashOp',
                'fbCceAddOth',
                'fbCceAddBalance',
                'fbCceAdd',
                'invImpProv',
                'invImpairTrans',
                'loanImpairProv',
                'othAssImp',
                'receiveWriteoff',
                'bondInterestExpense',
                'loanRed',
                'depositAdd',
                'lendAdd',
                'finLiabAdd',
            ] if k in report_cashflow_detail
        }
        if supplementary_info:
            doc[ReportCashflow.Field.supplementaryInfo] = supplementary_info

        new_docs.append(doc)

    return new_docs


def logic_report_cashflow_search(keyword, keyword_type, page_index, page_size):
    """
    搜索上市企业财报现金流量逻辑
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
            ReportCashflow.Field.name,
            ReportCashflow.Field.nameId,
            ReportCashflow.Field.socialCreditCode,
            ReportCashflow.Field.reportStockCode,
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
        if keyword_type == ReportCashflow.Field.nameId:
            keyword = la_id_to_name_id(keyword)
    except:
        return 0, Error.PARAMS_ERROR, None

    fields = [
        ReportCashflow.Field.reportStockCode,
        ReportCashflow.Field.shortName,
        ReportCashflow.Field.reportDate,
        ReportCashflow.Field.reportName,
        'reportCashflowDetail',
    ]
    search_query = {
        keyword_type: keyword,
        'reportCashflowDetail': {'$exists': True}
    }
    sort_query = [
        (ReportCashflow.Field.reportStockCode, 1),
        (ReportCashflow.Field.reportDate, -1),
    ]
    total, result_list = common_report_search(ReportCashflow, search_query, sort_query, page_index, page_size, fields)
    result_list = cal_report_cashflow(result_list)
    if result_list:
        return 1, None, {
            'dataList': result_list,
            'dataCount': len(result_list),
            'dataTotal': total
        }
    return 0, Error.GET_DATA_FAIL, None


def logic_report_cashflow_scan(page_index, page_size):
    """
        遍历上市企业财报现金流量逻辑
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
        ReportCashflow.Field.reportStockCode,
        ReportCashflow.Field.shortName,
        ReportCashflow.Field.reportDate,
        ReportCashflow.Field.reportName,
        'reportCashflowDetail',
    ]
    search_query = {
        'reportCashflowDetail': {'$exists': True}
    }
    sort_query = [
        (ReportCashflow.Field.reportStockCode, 1),
        (ReportCashflow.Field.reportDate, -1),
    ]
    total, result_list = common_report_search(ReportCashflow, search_query, sort_query, page_index, page_size, fields)
    result_list = cal_report_cashflow(result_list)
    if result_list:
        return 1, None, {
            'dataList': result_list,
            'dataCount': len(result_list),
            'dataTotal': total
        }
    return 0, Error.GET_DATA_FAIL, None


def logic_report_main_business_analysis_search(keyword, keyword_type, page_index, page_size):
    """
    搜索上市企业财报主营构成分析逻辑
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
            ReportMainBusinessAnalysis.Field.name,
            ReportMainBusinessAnalysis.Field.nameId,
            ReportMainBusinessAnalysis.Field.socialCreditCode,
            ReportMainBusinessAnalysis.Field.reportStockCode,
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
        if keyword_type == ReportMainBusinessAnalysis.Field.nameId:
            keyword = la_id_to_name_id(keyword)
    except:
        return 0, Error.PARAMS_ERROR, None

    fields = [
        ReportMainBusinessAnalysis.Field.reportStockCode,
        ReportMainBusinessAnalysis.Field.shortName,
        ReportMainBusinessAnalysis.Field.reportDate,
        ReportMainBusinessAnalysis.Field.reportName,
        'reportMainBusinessAnalysis',
    ]
    search_query = {
        keyword_type: keyword,
        'reportMainBusinessAnalysis': {'$exists': True}
    }
    sort_query = [
        (ReportMainBusinessAnalysis.Field.reportStockCode, 1),
        (ReportMainBusinessAnalysis.Field.reportDate, -1),
    ]
    total, result_list = common_report_search(ReportMainBusinessAnalysis, search_query, sort_query, page_index, page_size, fields)
    if result_list:
        return 1, None, {
            'dataList': result_list,
            'dataCount': len(result_list),
            'dataTotal': total
        }
    return 0, Error.GET_DATA_FAIL, None


def logic_report_main_business_analysis_scan(page_index, page_size):
    """
        遍历上市企业财报主营构成分析逻辑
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
        ReportMainBusinessAnalysis.Field.reportStockCode,
        ReportMainBusinessAnalysis.Field.shortName,
        ReportMainBusinessAnalysis.Field.reportDate,
        ReportMainBusinessAnalysis.Field.reportName,
        ReportMainBusinessAnalysis.Field.reportMainBusinessAnalysis,
    ]
    search_query = {
        ReportMainBusinessAnalysis.Field.reportMainBusinessAnalysis: {'$exists': True}
    }
    sort_query = [
        (ReportMainBusinessAnalysis.Field.reportStockCode, 1),
        (ReportMainBusinessAnalysis.Field.reportDate, -1),
    ]
    total, result_list = common_report_search(ReportMainBusinessAnalysis, search_query, sort_query, page_index, page_size, fields)
    if result_list:
        return 1, None, {
            'dataList': result_list,
            'dataCount': len(result_list),
            'dataTotal': total
        }
    return 0, Error.GET_DATA_FAIL, None
