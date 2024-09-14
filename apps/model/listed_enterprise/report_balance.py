#!/usr/bin/env python
# -*- coding:utf-8 -*-
"""
    report_balance.py
    ~~~~~~~~~~~~~~~~~~~~~~~
    

    
    :author: MartinFang
    :copyright: (c) 2024, Tungee
    :date created: 2024-09-12, 14:30:13
    :python version: 3.7
"""

from apps.model.base import Base


class ReportBalance(Base):
    """
    上市企业财报资产负债表
    * `_id` (str)
    * `name` (str) - 企业名
    * `nameId` (str) - 企业id
    * `socialCreditCode` (str) - 统一社会信用代码
    * `reportStockCode` (str) - 股票代码
    * `shortName` (str) - 股票代码
    * `reportDate` (str) 报告期
    * `reportName` (str) - 财报名称
    * `assets` (dict) - 资产
        * `monetaryFunds` (float) 货币资金
        * `settleExcessReserve` (float) 结算备付金
        * `lendFund` (float) 拆出资金
        * `tradeFinancialAssetNotFvtpl` (float) 交易性金融资产
        * `fundFinancing` (float) 融出资金
        * `urrReinsuranceReceivables` (float) 以公允价值计量且其变动计入当期损益的金融资产
        * `tradeFinancialAsset` (float) 其中:交易性金融资产
        * `appointedFvtplFinancialAsset` (float) 其中:指定以公允价值计量且其变动计入当期损益的金融资产
        * `derivativeFinancialAsset` (float) 衍生金融资产
        * `noteAccountsReceivable` (float) 应收票据及应收账款
        * `notesReceivable` (float) 其中:应收票据
        * `accountsReceivable` (float) 其中:应收账款
        * `financeReceivables` (float) 应收款项融资
        * `prepayments` (float) 预付款项
        * `premiumReceivable` (float) 应收保费
        * `reinsuranceReceivables` (float) 应收分保账款
        * `reinsuranceContractReserveReceivable` (float) 应收分保合同准备金
        * `totalOtherReceivables` (float) 其他应收款合计
        * `interestReceivable` (float) 其中:应收利息
        * `dividendReceivable` (float) 其中:应收股利
        * `otherReceivables` (float) 其中:其他应收款
        * `exportRefundReceivable` (float) 应收出口退税
        * `subsidyReceivable` (float) 应收补贴款
        * `internalReceivables` (float) 内部应收款
        * `buyResaleFinancialAsset` (float) 买入返售金融资产
        * `amortizedCostFinancialAsset` (float) 以摊余成本计量的金融资产
        * `fvtoicFinancialAsset` (float) 以公允价值计量且其变动计入其他综合收益的金融资产
        * `inventory` (float) 存货
        * `contractAssets` (float) 合同资产
        * `holdForSaleAsset` (float) 持有待售资产
        * `noncurrentAssetDueWithinOneYear` (float) 一年内到期的非流动资产
        * `otherCurrentAssets` (float) 其他流动资产
        * `currentAssetOther` (float) 流动资产其他项目
        * `currentAssetBalance` (float) 流动资产平衡项目
        * `totalCurrentAssets` (float) **流动资产合计**
        * `loanAdvance` (float) 发放贷款及垫款
        * `creditorInvestment` (float) 债权投资
        * `amortizedCostNonCurrentFinancialAsset` (float) 以摊余成本计量的金融资产（非流动）
        * `otherCreditInvestments` (float) 其他债权投资
        * `fvtoicNonCurrentFinancialAsset` (float) 以公允价值计量且其变动计入其他综合收益的金融资产（非流动）
        * `availableForSaleFinancialAsset` (float) 可供出售金融资产
        * `holdMaturityInvestment` (float) 持有至到期投资
        * `longTermReceivables` (float) 长期应收款
        * `longTermEquityInvestment` (float) 长期股权投资
        * `otherEquityInvestments` (float) 其他权益工具投资
        * `otherNoncurrentFinancialAssets` (float) 其他非流动金融资产
        * `investmentRealEstate` (float) 投资性房地产
        * `fixedAsset` (float) 固定资产
        * `constructionInProgress` (float) 在建工程
        * `useRightAsset` (float) 使用权资产
        * `projectMaterials` (float) 工程物资
        * `fixedAssetDisposal` (float) 固定资产清理
        * `productiveBiologyAsset` (float) 生产性生物资产
        * `oilAndGasAsset` (float) 油气资产
        * `intangibleAsset` (float) 无形资产
        * `developmentExpense` (float) 开发支出
        * `goodwill` (float) 商誉
        * `longTermPrepaidExpense` (float) 长期待摊费用
        * `deferredTaxAssets` (float) 递延所得税资产
        * `otherNoncurrentAssets` (float) 其他非流动资产
        * `noncurrentAssetOther` (float) 非流动资产其他项目
        * `noncurrentAssetBalance` (float) 非流动资产平衡项目
        * `totalNoncurrentAssets` (float) **非流动资产合计**
        * `assetOther` (float) 资产其他项目
        * `assetBalance` (float) 资产平衡项目
        * `totalAssets` (float) **资产总计**
        * `customerDeposit` (float) 其中:客户资金存款
        * `customerCreditDeposit` (float) 其中:客户信用资金存款
        * `customerExcessReserve` (float) 其中:客户备付金
        * `creditExcessReserve` (float) 其中:信用备付金
        * `financialSecurity` (float) 融出证券
        * `receivables` (float) 应收款项
        * `refundDepositPay` (float) 存出保证金
        * `tradeSeatFee` (float) 其中:交易席位费
        * `otherAssets` (float) 其他资产
        * `ocrReinsuranceReceivables` (float) 其中:应收分保未到期责任准备金
        * `reinsuranceContractReceivable` (float) 其中:应收分保未决赔偿准备金
        * `reinsuranceLifeInsuranceReserveReceivable` (float) 其中:应收分保寿险责任准备金
        * `reinsuranceHealthInsuranceReserveReceivable` (float) 其中:应收分保长期健康险责任准备金
        * `insuredPledgeLoan` (float) 保户质押贷款
        * `creditorPlanInvestment` (float) 债权计划投资
        * `timeDeposits` (float) 定期存款
        * `investmentReceivable` (float) 应收款项类投资
        * `refundCapitalDeposit` (float) 存出资本保证金
        * `independentAccountAsset` (float) 独立账户资产
        * `cashAndDepositsWithCentralBank` (float) 现金及存放中央银行款项
        * `depositWithFinancialInstitutions` (float) 存放同业款项
        * `preciousMetal` (float) 贵金属
        * `investmentSubsidiary` (float) 对子公司的投资
        * `investmentInJointVentures` (float) 对联营和合营企业的投资
        * `pendingMortgageAsset` (float) 待处理抵债资产
        * `mortgageAssetImpairment` (float) 减:抵债资产减值准备
        * `netPendingMortgageAsset` (float) 待处理抵债资产净额
    * `liabilities` (dict) - 负债
        * `shortLoan` (float) 短期借款
        * `loanFromCentralBank` (float) 向中央银行借款
        * `acceptDepositsFromFinancialInstitutions` (float) 吸收存款及同业存放
        * `borrowFund` (float) 拆入资金
        * `tradeFinancialLiabilityNotFvtpl` (float) 交易性金融负债
        * `fvtplFinancialLiability` (float) 以公允价值计量且其变动计入当期损益的金融负债
        * `tradeFinancialLiability` (float) 其中:交易性金融负债
        * `appointedFvtplFinancialLiability` (float) 其中:指定以公允价值计量且其变动计入当期损益的金融负债
        * `derivativeFinancialLiability` (float) 衍生金融负债
        * `noteAccountsPayable` (float) 应付票据及应付账款
        * `notePayable` (float) 其中:应付票据
        * `accountsPayable` (float) 其中:应付账款
        * `advancesReceivables` (float) 预收款项
        * `contractLiability` (float) 合同负债
        * `sellRepurchaseFinancialAsset` (float) 卖出回购金融资产款
        * `feeCommissionPayable` (float) 应付手续费及佣金
        * `staffSalaryPayable` (float) 应付职工薪酬
        * `taxesPayable` (float) 应交税费
        * `totalOtherPayables` (float) 其他应付款合计
        * `interestPayable` (float) 其中:应付利息
        * `dividendPayable` (float) 其中:应付股利
        * `otherPayables` (float) 其中:其他应付款
        * `internalPayables` (float) 内部应付款
        * `predictCurrentLiabilities` (float) 预计流动负债
        * `insuranceContractReserve` (float) 保险合同准备金
        * `agentTradeSecurities` (float) 代理买卖证券款
        * `agentUnderwriteSecurities` (float) 代理承销证券款
        * `amortizedCostFinancialLiability` (float) 以摊余成本计量的金融负债
        * `shortTermBondPayable` (float) 应付短期债券
        * `holdForSaleLiabilities` (float) 持有待售负债
        * `noncurrentLiabilitiesDueWithinOneYear` (float) 一年内到期的非流动负债
        * `otherCurrentLiabilities` (float) 其他流动负债
        * `currentLiabilitiesOther` (float) 流动负债其他项目
        * `currentLiabilitiesBalance` (float) 流动负债平衡项目
        * `totalCurrentLiabilities` (float) **流动负债合计**
        * `longTermLoan` (float) 长期借款
        * `amortizedCostNonCurrentFinancialLiability` (float) 以摊余成本计量的金融负债（非流动）
        * `bondsPayable` (float) 应付债券
        * `preferredSharesPayable` (float) 其中:优先股(应付债券)
        * `perpetualBondsPayable` (float) 其中:永续债
        * `leaseLiabilities` (float) 租赁负债
        * `longTermPayables` (float) 长期应付款
        * `longTermStaffSalaryPayable` (float) 长期应付职工薪酬
        * `specialPayable` (float) 专项应付款
        * `predictLiability` (float) 预计负债
        * `deferIncome` (float) 递延收益
        * `deferredTaxLiabilities` (float) 递延所得税负债
        * `otherNoncurrentLiabilities` (float) 其他非流动负债
        * `noncurrentLiabilitiesOther` (float) 非流动负债其他项目
        * `noncurrentLiabilitiesBalance` (float) 非流动负债平衡项目
        * `totalNoncurrentLiabilities` (float) **非流动负债合计**
        * `liabilitiesOther` (float) 负债其他项目
        * `liabilitiesBalance` (float) 负债平衡项目
        * `totalLiabilities` (float) **负债合计**
        * `pledgeLoan` (float) 其中:质押借款
        * `shortTermFinancingPayable` (float) 应付短期融资款
        * `creditAgentSecurities` (float) 信用交易代理买卖证券款
        * `otherLiabilities` (float) 其他负债
        * `interbankAndFinancialInstitutionsDeposits` (float) 同业及其他金融机构存放款项
        * `refundDepositReceived` (float) 存入保证金
        * `acceptDeposits` (float) 吸收存款
        * `advancesReceived` (float) 预收账款
        * `advancePremium` (float) 预收保费
        * `compensatePayable` (float) 应付赔付款
        * `policyBonusPayable` (float) 应付保单红利
        * `insuredDepositInvestment` (float) 保户储金及投资款
        * `unexpiredLiabilityReserve` (float) 其中:未到期责任准备金
        * `unpaidClaimReserve` (float) 其中:未决赔款准备金
        * `lifeInsuranceReserve` (float) 其中:寿险责任准备金
        * `healthInsuranceReserve` (float) 其中:长期健康险责任准备金
        * `subBondPayable` (float) 其中:应付次级债
        * `independentAccountLiability` (float) 独立账户负债
        * `outwardRemit` (float) 汇出汇款
        * `depositCertificateAndNotePayable` (float) 存款证及应付票据
        * `depositCertificate` (float) 其中:存款证
    * `ownerEquity` (dict) - 所有者权益(或股东权益)
        * `shareCapital` (float) 实收资本（或股本）
        * `otherEquityTools` (float) 其他权益工具
        * `preferredShares` (float) 其中:优先股
        * `otherEquityToolsBond` (float) 其中:永续债
        * `otherEquityOther` (float) 资本公积
        * `capitalReserve` (float) 减:库存股
        * `otherComprehensiveIncome` (float) 其他综合收益
        * `specialReserve` (float) 专项储备
        * `surplusReserve` (float) 盈余公积
        * `generalRiskReserve` (float) 一般风险准备
        * `unconfirmedInvestmentLoss` (float) 未确定的投资损失
        * `unassignedProfit` (float) 未分配利润
        * `assignCashDividend` (float) 拟分配现金股利
        * `convertDifference` (float) 外币报表折算差额
        * `parentEquityOther` (float) 归属于母公司股东权益其他项目
        * `parentEquityBalance` (float) 归属于母公司股东权益平衡项目
        * `totalParentEquity` (float) **归属于母公司股东权益总计**
        * `minorityEquity` (float) 少数股东权益
        * `equityOther` (float) 股东权益其他项目
        * `equityBalance` (float) 股东权益平衡项目
        * `totalEquity` (float) **股东权益合计**
        * `liabilitiesEquityOther` (float) 负债和股东权益其他项目
        * `liabilitiesEquityBalance` (float) 负债及股东权益平衡项目
        * `totalLiabilitiesEquity` (float) **负债和股东权益总计**
        * `auditOpinionDomestic` (string) 审计意见(境内)
        * `auditOpinionOverseas` (string) 审计意见(境外)
        * `treasuryShares` (float) 减:库存股
        * `tradeRiskReserve` (float) 交易风险准备
        * `investmentRevaluationReserve` (float) 投资重估储备
        * `hedgeReserve` (float) 套期储备
        * `adviceAssignDividend` (float) 其中:建议分派股利
    """
    COL_NAME = 'eastmoney_stock_report'

    class Field:
        _id = '_id'
        name = 'name'
        nameId = 'nameId'
        socialCreditCode = 'socialCreditCode'
        reportStockCode = 'reportStockCode'
        shortName = 'shortName'
        reportDate = 'reportDate'
        reportName = 'reportName'
        assets = 'assets'
        liabilities = 'liabilities'
        ownerEquity = 'ownerEquity'
