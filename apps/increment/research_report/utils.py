# -*- coding: utf-8 -*-
"""
    utils.py
    ~~~~~~~
    
    
    
    :author: YangYongKeng
    :copyright: (c) 2026, Tungee
    :date created: 2026-01-06
    :python version: 3.8
"""
import re

from apps.increment.research_report.constant import INDUSTRY_KEYWORD_MAP, TITLE_INDUSTRY_MAP, TYPE_KEYWORD_MAP


def map_title_industry(title: str):
    """
    通过标题补充行业
    :param title:
    :return:
    """
    for industry, keywords in TITLE_INDUSTRY_MAP.items():
        if re.search(r'|'.join(keywords), title):
            return industry
        

def match_report_industry(industry, industry_list):
    """
    匹配配置中的研报行业
    :param industry:
    :param industry_list:
    :return:
    """
    result = []

    # 合并行业原始字段
    industry_list = industry_list or []
    if industry:
        industry_list.append(industry)
    industry_str = ','.join(industry_list)

    for match_industry, keywords in INDUSTRY_KEYWORD_MAP.items():
        if re.search(r'|'.join(keywords), industry_str):
            result.append(match_industry)

    return result if result else ['其他']


def map_report_type(title: str, source: str):
    """
    匹配报告类型
    :param title:
    :param source:
    :return:
    """
    report_type = '其他'
    for match_type, keywords in TYPE_KEYWORD_MAP.items():
        if re.search(r'|'.join(keywords), title):
            report_type = match_type

    # 特殊处理
    if source == '100ec' and report_type == '其他':
        report_type = '市场分析'
    return report_type
