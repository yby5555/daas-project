#!/usr/bin/env python
# -*- coding:utf-8 -*-
"""
    stock_report.py
    ~~~~~~~~~~~~~~~~~~~~~~~
    

    
    :author: MartinFang
    :copyright: (c) 2024, Tungee
    :date created: 2024-08-19, 11:59:24
    :python version: 3.7
"""

from .base import Base


class StockReport(Base):
    """
    * `_id` (str)
    * `name` (str) - 企业名
    * `nameId` (str) - 企业id
    * `regNumber` (str) - 注册号
    * `socialCreditCode` (str) - 统一社会信用代码
    * `reportName` (str) - 财报名称
    * `reportStockCode` (str) - 股票代码
    * `shortName` (str) - 股票代码
    * `listPlate` (str) - 上市板块
    * `listExchange` (str) - 上市交易所
    * `listDate` (str) - 上市日期
    * `delistDate` (str) - 终止上市日期
    * `listStatus` (str) - 上市状态
    * `reportDate` (str) 报告期
    * `reportMainDataBasic` (dict) - 主要指标
        * `basicEPS` (float) 每股收益
        * `totalAssetReturnW` (float) 总资产收益率
        * `roeWeighted` (float) 净资产收益率
        * `assetLiability` (float) 资产负债率
        * `currentRatio` (float) 流动比率
        * `quickRatio` (float) 速动比率
        * `totalAssetTurnover` (float) 资产周转率
        * `inventoryTurnover` (float) 存货周转率
        * `receivablesDays` (int) 应收账周转天数
        * `totalAssetsYoY` (float) 总资产增长率
        * `totalEquityYoY` (float) 股东权益合计增长率
        * `basicEpsYoY` (float) 每股收益增长率
        * `netCashToSales` (float) 收现率
        * `netCashToRevenue` (float) 净现比
        * `netCashFlow` (float) 现金流净额
    * `reportMainDataDetail` (dict) - 主要指标_详情表
        * `basicEPS` (float) 基本每股收益(元)
        * `nonDeductEPS` (float) 扣非每股收益(元)
        * `dilutedEPS` (float) 稀释每股收益(元)
        * `netAssetPerShare` (float) 每股净资产(元)
        * `publicFundPerShare` (float) 每股公积金(元)
        * `undistributedProfit` (float) 每股未分配利润(元)
        * `operatingCashPerShare` (float) 每股经营现金流(元)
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
        * `roeWeighted` (float) 净资产收益率(加权)(%)
        * `ROEExcluding` (float) 净资产收益率(扣非/加权)(%)
        * `totalAssetReturnW` (float) 总资产收益率(加权)(%)
        * `grossMargin` (float) 毛利率(%)
        * `netProfitMargin` (float) 净利率(%)
        * `advancesToRevenue` (float) 预收账款/营业总收入
        * `netCashToSales` (float) 销售净现金流/营业总收入
        * `netCashToRevenue` (float) 经营净现金流/营业总收入
        * `actualTaxRate` (float) 实际税率(%)
        * `currentRatio` (float) 流动比率
        * `quickRatio` (float) 速动比率
        * `cashFlowRatio` (float) 现金流量比率
        * `assetLiability` (float) 资产负债率(%)
        * `equityMultiplier` (float) 权益系数
        * `debtEquityRatio` (float) 产权比率
        * `totalAssetDays` (int) 总资产周转天数(天)
        * `inventoryDays` (int) 存货周转天数(天)
        * `receivablesDays` (int) 应收账款周转天数(天)
        * `totalAssetTurnover` (float) 总资产周转率(次)
        * `inventoryTurnover` (float) 存货周转率(次)
        * `receivablesTurnover` (float) 应收账款周转率(次)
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
    * `reportBalanceBasic` (dict) - 资产负债表
        * `totalAssets` (float) 总资产（元）
        * `totalLiabilities` (float) 总负债（元）
        * `assetLiability` (float) 资产负债率（%）
    * `reportBalanceDetail` (dict) - 资产负债_详情表
        * `basicEPS` (float) 基本每股收益(元)
        * `nonDeductEPS` (float) 扣非每股收益(元)
        * `dilutedEPS` (float) 稀释每股收益(元)
        * `netAssetPerShare` (float) 每股净资产(元)
        * `publicFundPerShare` (float) 每股公积金(元)
        * `undistributedProfit` (float) 每股未分配利润(元)
        * `operatingCashPerShare` (float) 每股经营现金流(元)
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
        * `roeWeighted` (float) 净资产收益率(加权)(%)
        * `ROEExcluding` (float) 净资产收益率(扣非/加权)(%)
        * `totalAssetReturnW` (float) 总资产收益率(加权)(%)
        * `grossMargin` (float) 毛利率(%)
        * `netProfitMargin` (float) 净利率(%)
        * `advancesToRevenue` (float) 预收账款/营业总收入
        * `netCashToSales` (float) 销售净现金流/营业总收入
        * `netCashToRevenue` (float) 经营净现金流/营业总收入
        * `actualTaxRate` (float) 实际税率(%)
        * `currentRatio` (float) 流动比率
        * `quickRatio` (float) 速动比率
        * `cashFlowRatio` (float) 现金流量比率
        * `assetLiability` (float) 资产负债率(%)
        * `equityMultiplier` (float) 权益系数
        * `debtEquityRatio` (float) 产权比率
        * `totalAssetDays` (int) 总资产周转天数(天)
        * `inventoryDays` (int) 存货周转天数(天)
        * `receivablesDays` (int) 应收账款周转天数(天)
        * `totalAssetTurnover` (float) 总资产周转率(次)
        * `inventoryTurnover` (float) 存货周转率(次)
        * `receivablesTurnover` (float) 应收账款周转率(次)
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
    * `reportIncomeBasic` (dict) - 利润表
        * `totalOperateIncome` (float) 营业总收入（元）
        * `operateProfit` (float) 营业利润（元）
        * `netProfit` (float) 净利润（元）
        * `researchInvestmentRatio` (float) 研发投入占比（%）
    * `reportIncomeDetail` (dict) - 利润表_详情表
        * `basicEPS` (float) 基本每股收益(元)
        * `nonDeductEPS` (float) 扣非每股收益(元)
        * `dilutedEPS` (float) 稀释每股收益(元)
        * `netAssetPerShare` (float) 每股净资产(元)
        * `publicFundPerShare` (float) 每股公积金(元)
        * `undistributedProfit` (float) 每股未分配利润(元)
        * `operatingCashPerShare` (float) 每股经营现金流(元)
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
        * `roeWeighted` (float) 净资产收益率(加权)(%)
        * `ROEExcluding` (float) 净资产收益率(扣非/加权)(%)
        * `totalAssetReturnW` (float) 总资产收益率(加权)(%)
        * `grossMargin` (float) 毛利率(%)
        * `netProfitMargin` (float) 净利率(%)
        * `advancesToRevenue` (float) 预收账款/营业总收入
        * `netCashToSales` (float) 销售净现金流/营业总收入
        * `netCashToRevenue` (float) 经营净现金流/营业总收入
        * `actualTaxRate` (float) 实际税率(%)
        * `currentRatio` (float) 流动比率
        * `quickRatio` (float) 速动比率
        * `cashFlowRatio` (float) 现金流量比率
        * `assetLiability` (float) 资产负债率(%)
        * `equityMultiplier` (float) 权益系数
        * `debtEquityRatio` (float) 产权比率
        * `totalAssetDays` (int) 总资产周转天数(天)
        * `inventoryDays` (int) 存货周转天数(天)
        * `receivablesDays` (int) 应收账款周转天数(天)
        * `totalAssetTurnover` (float) 总资产周转率(次)
        * `inventoryTurnover` (float) 存货周转率(次)
        * `receivablesTurnover` (float) 应收账款周转率(次)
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
    * `reportCashflowBasic` (dict) - 现金流量表
        * `netCashOperateNote` (float) 经营现金流净额（元）
        * `netCashInvest` (float) 投资现金流净额（元）
        * `netCashFinance` (float) 筹资现金流净额（元）
    * `reportCashflowDetail` (dict) - 现金流量_详情表
        * `basicEPS` (float) 基本每股收益(元)
        * `nonDeductEPS` (float) 扣非每股收益(元)
        * `dilutedEPS` (float) 稀释每股收益(元)
        * `netAssetPerShare` (float) 每股净资产(元)
        * `publicFundPerShare` (float) 每股公积金(元)
        * `undistributedProfit` (float) 每股未分配利润(元)
        * `operatingCashPerShare` (float) 每股经营现金流(元)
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
        * `roeWeighted` (float) 净资产收益率(加权)(%)
        * `ROEExcluding` (float) 净资产收益率(扣非/加权)(%)
        * `totalAssetReturnW` (float) 总资产收益率(加权)(%)
        * `grossMargin` (float) 毛利率(%)
        * `netProfitMargin` (float) 净利率(%)
        * `advancesToRevenue` (float) 预收账款/营业总收入
        * `netCashToSales` (float) 销售净现金流/营业总收入
        * `netCashToRevenue` (float) 经营净现金流/营业总收入
        * `actualTaxRate` (float) 实际税率(%)
        * `currentRatio` (float) 流动比率
        * `quickRatio` (float) 速动比率
        * `cashFlowRatio` (float) 现金流量比率
        * `assetLiability` (float) 资产负债率(%)
        * `equityMultiplier` (float) 权益系数
        * `debtEquityRatio` (float) 产权比率
        * `totalAssetDays` (int) 总资产周转天数(天)
        * `inventoryDays` (int) 存货周转天数(天)
        * `receivablesDays` (int) 应收账款周转天数(天)
        * `totalAssetTurnover` (float) 总资产周转率(次)
        * `inventoryTurnover` (float) 存货周转率(次)
        * `receivablesTurnover` (float) 应收账款周转率(次)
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
    * `reportMainBusinessAnalysis` (dict) - 主营构成分析表
        * `rank` (int) 序号
        * `mainOpType` (str) 主营构成分类
        * `itemName` (str) 主营构成
        * `mainBusinessIncome` (float) 主营收入(元)
        * `mainBusinessCost` (float) 主营成本(元)
        * `mainBusinessRProfit` (float) 主营利润(元)
        * `mbiRatio` (float) 收入比例
        * `mbcRatio` (float) 成本比例
        * `mbrRatio` (float) 利润比例
        * `grossRProfitRatio` (float) 毛利率(%)
    """
    COL_NAME = 'eastmoney_stock_report'

    class Field:
        _id = '_id'
        name = 'name'
        nameId = 'nameId'
        regNumber = 'regNumber'
        socialCreditCode = 'socialCreditCode'
        reportName = 'reportName'
        reportStockCode = 'reportStockCode'
        listPlate = 'listPlate'
        listExchange = 'listExchange'
        listDate = 'listDate'
        delistDate = 'delistDate'
        listStatus = 'listStatus'
        reportDate = 'reportDate'
        reportMainDataBasic = 'reportMainDataBasic'
        reportMainDataDetail = 'reportMainDataDetail'
        reportBalanceBasic = 'reportBalanceBasic'
        reportBalanceDetail = 'reportBalanceDetail'
        reportIncomeBasic = 'reportIncomeBasic'
        reportIncomeDetail = 'reportIncomeDetail'
        reportCashflowBasic = 'reportCashflowBasic'
        reportCashflowDetail = 'reportCashflowDetail'
        reportMainBusinessAnalysis = 'reportMainBusinessAnalysis'
