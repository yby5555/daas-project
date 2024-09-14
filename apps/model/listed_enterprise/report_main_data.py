#!/usr/bin/env python
# -*- coding:utf-8 -*-
"""
    report_main_data.py
    ~~~~~~~~~~~~~~~~~~~~~~~
    

    
    :author: MartinFang
    :copyright: (c) 2024, Tungee
    :date created: 2024-08-29, 14:57:07
    :python version: 3.7
"""

from apps.model.base import Base


class ReportMainData(Base):
    """
    上市企业财报主要指标表
    * `_id` (str)
    * `name` (str) - 企业名
    * `nameId` (str) - 企业id
    * `socialCreditCode` (str) - 统一社会信用代码
    * `reportStockCode` (str) - 股票代码
    * `shortName` (str) - 股票代码
    * `reportDate` (str) 报告期
    * `reportName` (str) - 财报名称
    * `shareIndicators` (dict) - 每股指标
        * `basicEPS` (float) 基本每股收益(元)
        * `nonDeductEPS` (float) 扣非每股收益(元)
        * `dilutedEPS` (float) 稀释每股收益(元)
        * `netAssetPerShare` (float) 每股净资产(元)
        * `publicFundPerShare` (float) 每股公积金(元)
        * `undistributedProfit` (float) 每股未分配利润(元)
        * `operatingCashPerShare` (float) 每股经营现金流(元)
    * `growthIndicators` (dict) - 成长能力指标
        * `operatingRevenue` (float) 营业总收入(万元)
        * `grossProfit` (float) 毛利润(万元)
        * `netProfitAttrib` (float) 归属净利润(万元)
        * `nonDeductNetProfit` (float) 扣非净利润(万元)
        * `revenueYoY` (float) 营业总收入同比增长(%)
        * `netProfitYoY` (float) 归属净利润同比增长(%)
        * `nonDeductProfitYoY` (float) 扣非净利润同比增长(%)
        * `revenueRollingGrowth` (float) 营业总收入滚动环比增长(%)
        * `netProfitRollingGrowth` (float) 归属净利润滚动环比增长(%)
        * `nonDeductNetRolling` (float) 扣非净利润滚动环比增长(%)
    * `profitIndicators` (dict) - 盈利能力指标
        * `roeWeighted` (float) 净资产收益率(加权)(%)
        * `ROEExcluding` (float) 净资产收益率(扣非/加权)(%)
        * `totalAssetReturnW` (float) 总资产收益率(加权)(%)
        * `grossMargin` (float) 毛利率(%)
        * `netProfitMargin` (float) 净利率(%)
    * `earningsQuality` (dict) - 收益质量指标
        * `advancesToRevenue` (float) 预收账款/营业总收入
        * `netCashToSales` (float) 销售净现金流/营业总收入
        * `netCashToRevenue` (float) 经营净现金流/营业总收入
        * `actualTaxRate` (float) 实际税率(%)
    * `financialRisk` (dict) - 财务风险指标
        * `currentRatio` (float) 流动比率
        * `quickRatio` (float) 速动比率
        * `cashFlowRatio` (float) 现金流量比率
        * `assetLiability` (float) 资产负债率(%)
        * `equityMultiplier` (float) 权益系数
        * `debtEquityRatio` (float) 产权比率
    * `operationalCapacity` (dict) - 运营能力指标
        * `totalAssetDays` (float) 总资产周转天数(天)
        * `inventoryDays` (float) 存货周转天数(天)
        * `receivablesDays` (float) 应收账款周转天数(天)
        * `totalAssetTurnover` (float) 总资产周转率(次)
        * `inventoryTurnover` (float) 存货周转率(次)
        * `receivablesTurnover` (float) 应收账款周转率(次)
    * `specialIndicators` (dict) - 专项指标
        * `depositTotal` (float) 存款总额(万元)
        * `loanTotal` (float) 贷款总额(万元)
        * `loanDepositRatio` (float) 存贷款比例
        * `capitalAdequacy` (float) 资本充足率(%)
        * `coreCapitalRatio` (float) 核心资本充足率(%)
        * `nonPerformingRate` (float) 不良贷款率(%)
        * `loanCoverageRatio` (float) 不良贷款拨备覆盖率(%)
        * `capitalNet` (float) 资本净额(万元)
        * `totalInvestReturn` (float) 总投资收益率(%)
        * `netInvestReturn` (float) 净投资收益率(%)
        * `earnedPremium` (float) 已赚保费(万元)
        * `indemnityExpend` (float) 赔付支出(万元)
        * `surrenderRate` (float) 退保率(%)
        * `solvencyRatio` (float) 偿付能力充足率(%)
        * `netCapital` (float) 净资本(万元)
        * `netAsset` (float) 净资产(万元)
        * `netCapitalToAsset` (float) 净资本/净资产
        * `selfStockToNetAsset` (float) 自营股票规模/净资产
        * `selfFixedIncomeToAsset` (float) 自营固定收益类证券规模/净资产
        * `operationRiskProvision` (float) 营运风险准备(万元)
        * `brokerageProvision` (float) 经纪业务风险准备(万元)
        * `selfOperationProvision` (float) 证券自营业务风险准备(万元)
        * `underwritingProvision` (float) 证券承销业务风险准备(万元)
        * `marginFinancingProvision` (float) 融资融券业务风险准备(万元)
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
        shareIndicators = 'shareIndicators'
        growthIndicators = 'growthIndicators'
        profitIndicators = 'profitIndicators'
        earningsQuality = 'earningsQuality'
        financialRisk = 'financialRisk'
        operationalCapacity = 'operationalCapacity'
        specialIndicators = 'specialIndicators'
