#!/usr/bin/env python
# -*- coding:utf-8 -*-
"""
    report_income.py
    ~~~~~~~~~~~~~~~~~~~~~~~
    

    
    :author: MartinFang
    :copyright: (c) 2024, Tungee
    :date created: 2024-09-12, 19:54:00
    :python version: 3.7
"""

from apps.model.base import Base


class ReportIncome(Base):
    """
    上市企业财报利润表
    * `_id` (str)
    * `name` (str) - 企业名
    * `nameId` (str) - 企业id
    * `socialCreditCode` (str) - 统一社会信用代码
    * `reportStockCode` (str) - 股票代码
    * `shortName` (str) - 股票代码
    * `reportDate` (str) 报告期
    * `reportName` (str) - 财报名称
    * `operatingIncome` (dict) - 营业收入
        * `totalOperateIncome` (float) **营业总收入**
        * `operateIncome` (float) 营业收入
        * `interestIncome` (float) 利息收入
        * `earnedPremium` (float) 已赚保费
        * `feeCommissionIncome` (float) 手续费及佣金收入
        * `otherBusinessIncome` (float) 其他业务收入
        * `toiOther` (float) 营业总收入其他项目
        * `totalOperateCost` (float) **营业总成本**
        * `operateCost` (float) 营业成本
        * `interestExpense` (float) 利息支出
        * `feeCommissionExpense` (float) 手续费及佣金支出
        * `researchExpense` (float) 研发费用
        * `surrenderValue` (float) 退保金
        * `netCompensateExpense` (float) 赔付支出净额
        * `netContractReserve` (float) 提取保险合同准备金净额
        * `policyBonusExpense` (float) 保单红利支出
        * `reinsuranceExpense` (float) 分保费用
        * `otherBusinessCost` (float) 其他业务成本
        * `operateTaxAdd` (float) 营业税金及附加
        * `saleExpense` (float) 销售费用
        * `manageExpense` (float) 管理费用
        * `financeExpense` (float) 财务费用
        * `feeInterestExpense` (float) 其中:利息费用
        * `feeInterestIncome` (float) 其中:利息收入
        * `assetImpairmentLoss` (float) 资产减值损失
        * `creditImpairmentLoss` (float) 信用减值损失
        * `totalOperatingCostOther` (float) 营业总成本其他项目
        * `feeCommissionNetIncome` (float) 手续费及佣金净收入
        * `agentSecurityNetIncome` (float) 其中:代理买卖证券业务净收入
        * `securityUnderwriteNetIncome` (float) 其中:证券承销业务净收入
        * `assetManageNetIncome` (float) 其中:受托客户资产管理业务净收入
        * `financeAdviserNetIncome` (float) 其中:财务顾问净收入
        * `recommendNetIncome` (float) 其中:保荐业务净收入
        * `fundManageNetIncome` (float) 其中:基金管理业务净收入
        * `fundSaleNetIncome` (float) 其中:基金销售业务净收入
        * `brokerNetIncome` (float) 其中:证券经纪业务净收入
        * `commissionNetIncomeOther` (float) 其中:手续费及佣金净收入其他项目
        * `interestNetIncome` (float) 利息净收入
        * `operateIncomeOther` (float) 营业收入其他项目
        * `operateIncomeBalance` (float) 营业收入平衡项目
        * `operateExpense` (float) **营业支出**
        * `businessManageExpense` (float) 业务及管理费
        * `operateExpenseOther` (float) 营业支出其他项目
        * `operateExpenseBalance` (float) 营业支出平衡项目
        * `insuranceIncome` (float) 其中:保险业务收入
        * `reinsuranceIncome` (float) 保险业务收入-分保费收入
        * `reinsurancePremium` (float) 分出保费
        * `extractUnexpiredReserve` (float) 提取未到期责任准备金
        * `earnedPremiumBalance` (float) 其中:已赚保费平衡项目
        * `bankInterestNetIncome` (float) 银行业务利息净收入
        * `bankInterestIncome` (float) 其中:银行业务利息收入
        * `bankInterestExpense` (float) 其中:银行业务利息支出
        * `uninsuranceCNI` (float) 非保险业务手续费及佣金净收入
        * `uninsuranceCI` (float) 其中:非保险业务手续费及佣金收入
        * `uninsuranceCE` (float) 其中:非保险业务手续费及佣金支出
        * `fairValueChange` (float) 公允价值变动损益
        * `afaFairValueChange` (float) 其中:可供出售金融资产公允价值变动损益
        * `compensateExpense` (float) 赔付支出
        * `amortizeCompensateExpense` (float) 减:摊回赔付支出
        * `extractInsuranceReserve` (float) 提取保险责任准备金
        * `amortizeInsuranceReserve` (float) 减:摊回保险责任准备金
        * `amortizeReinsuranceExpense` (float) 减:摊回分保费用
        * `effectNetProfitBalance` (float) 影响净利润的平衡项目
    * `otherOperatingIncome` (dict) - 其他经营收益
        * `fairValueChangeIncome` (float) 加:公允价值变动收益
        * `investIncome` (float) 加:投资收益
        * `investJointIncome` (float) 其中:对联营企业和合营企业的投资收益
        * `netExposureIncome` (float) 净敞口套期收益
        * `exchangeIncome` (float) 汇兑收益
        * `assetDisposalIncome` (float) 资产处置收益
        * `assetImpairmentIncome` (float) 资产减值损失(新)
        * `creditImpairmentIncome` (float) 信用减值损失(新)
        * `otherIncome` (float) 其他收益
        * `operateProfitOther` (float) 营业利润其他项目
        * `operateProfitBalance` (float) 营业利润平衡项目
        * `operateProfit` (float) **营业利润**
        * `nonbusinessIncome` (float) 加:营业外收入
        * `noncurrentDisposalIncome` (float) 其中:非流动资产处置利得
        * `nonbusinessExpense` (float) 减:营业外支出
        * `noncurrentDisposalLoss` (float) 其中:非流动资产处置净损失
        * `effectTPOther` (float) 加:影响利润总额的其他项目
        * `totalProfitBalance` (float) 利润总额平衡项目
        * `totalProfit` (float) **利润总额**
        * `incomeTax` (float) 减:所得税
        * `effectNetProfitOther` (float) 加:影响净利润的其他项目
        * `unconfirmedInvestmentLoss` (float) 未确认投资损失
        * `netProfit` (float) **净利润**
        * `preCombineProfit` (float) 其中:被合并方在合并前实现利润
        * `continuedNetProfit` (float) 持续经营净利润
        * `discontinuedNetProfit` (float) 终止经营净利润
        * `parentNetProfit` (float) 归属于母公司股东的净利润
        * `minorityInterest` (float) 少数股东损益
        * `deductParentNetProfit` (float) 扣除非经常性损益后的净利润
        * `netProfitOther` (float) 净利润其他项目
        * `netProfitBalance` (float) 净利润差额(合计平衡项目)
    * `earningsPerShare` (dict) - 每股收益
        * `basicEPS` (float) 基本每股收益
        * `dilutedEPS` (float) 稀释每股收益
        * `otherComprehensiveIncome` (float) **其他综合收益**
        * `parentOCI` (float) 归属于母公司股东的其他综合收益
        * `minorityOCI` (float) 归属于少数股东的其他综合收益
        * `totalComprehensiveIncome` (float) **综合收益总额**
        * `parentTCI` (float) 归属于母公司股东的综合收益总额
        * `minorityTCI` (float) 归属于少数股东的综合收益总额
        * `opinionType` (string) 审计意见(境内)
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
        operatingIncome = 'operatingIncome'
        otherOperatingIncome = 'otherOperatingIncome'
        earningsPerShare = 'earningsPerShare'
