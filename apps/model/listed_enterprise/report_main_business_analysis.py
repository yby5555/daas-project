#!/usr/bin/env python
# -*- coding:utf-8 -*-
"""
    report_main_business_analysis.py
    ~~~~~~~~~~~~~~~~~~~~~~~
    

    
    :author: MartinFang
    :copyright: (c) 2024, Tungee
    :date created: 2024-09-13, 18:39:18
    :python version: 3.7
"""

from apps.model.base import Base


class ReportMainBusinessAnalysis(Base):
    """
    上市企业财报主营构成分析表
    * `_id` (str)
    * `name` (str) - 企业名
    * `nameId` (str) - 企业id
    * `socialCreditCode` (str) - 统一社会信用代码
    * `reportStockCode` (str) - 股票代码
    * `shortName` (str) - 股票代码
    * `reportDate` (str) 报告期
    * `reportName` (str) - 财报名称
    * `reportMainBusinessAnalysis` (list of dict) - 主营构成分析表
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
        socialCreditCode = 'socialCreditCode'
        reportStockCode = 'reportStockCode'
        shortName = 'shortName'
        reportDate = 'reportDate'
        reportName = 'reportName'
        reportMainBusinessAnalysis = 'reportMainBusinessAnalysis'
