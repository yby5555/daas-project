#!/usr/bin/env python
# -*- coding:utf-8 -*-
"""
    daas.py
    ~~~~~~~~~~~~~~~~~~~~~~~
    

    
    :author: MartinFang
    :copyright: (c) 2024, Tungee
    :date created: 2024-08-08, 17:45:14
    :python version: 3.7
"""


from ..model.stock_report import StockReport
from ..utils.id_helper import la_id_to_name_id


def logic_search_stock_report_by_name(name):
    """
    通过企业名搜索上市业企业财报
    """
    cursor = StockReport.s_col.find({StockReport.Field.name: name})
    return list(cursor)


def logic_search_stock_report_by_name_id(name_id):
    """
    通过nameId搜索上市业企业财报
    """
    cursor = StockReport.s_col.find({StockReport.Field.nameId: la_id_to_name_id(name_id)})
    return list(cursor)


def logic_search_stock_report_by_reg_number(reg_number):
    """
    通过注册号搜索上市业企业财报
    """
    cursor = StockReport.s_col.find({StockReport.Field.regNumber: reg_number})
    return list(cursor)


def logic_search_stock_report_by_social_credit_code(social_credit_code):
    """
    通过企业社会信用代码搜索上市业企业财报
    """
    cursor = StockReport.s_col.find({StockReport.Field.socialCreditCode: social_credit_code})
    return list(cursor)


def logic_search_stock_report_by_report_stock_code(report_stock_code):
    """
    通过公司股票代码搜索上市业企业财报
    """
    cursor = StockReport.s_col.find({StockReport.Field.reportStockCode: report_stock_code})
    return list(cursor)


def logic_search_stock_report(keyword, keyword_type):
    """
    搜索上市企业财报逻辑
    Args:
        keyword:
        keyword_type:

    Returns:

    """
    func_mapping = {
        StockReport.Field.name: logic_search_stock_report_by_name,
        StockReport.Field.nameId: logic_search_stock_report_by_name_id,
        StockReport.Field.regNumber: logic_search_stock_report_by_reg_number,
        StockReport.Field.socialCreditCode: logic_search_stock_report_by_social_credit_code,
        StockReport.Field.reportStockCode: logic_search_stock_report_by_report_stock_code,
    }
    if keyword_type not in func_mapping:
        return 0, 2, None
    result = func_mapping[keyword_type](keyword)
    if result:
        return 1, None, {
            'reportList': result,
            'reportCount': len(result)
        }
    return 0, 3, None

