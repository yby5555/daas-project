#!/usr/bin/env python
# -*- coding:utf-8 -*-
"""
    utils.py
    ~~~~~~~~~~~~~~~~~~~~~~~
    Description of this file
    
    :author: yatming
    :copyright: (c) 2025, Tungee
    :date created: 2025/8/11
    :python version: 3.6

"""
from apps.model.enterprise.recruiting import Recruiting


def fill_min_and_max(doc):
    """
    填充最大最小值
    """
    min_max_mapping = {
        Recruiting.Field.recruitingCount: {'min': 1, 'max': 999},  # 招聘数量
        Recruiting.Field.workingSalary: {'min': 1, 'max': 999999},  # 薪水
        Recruiting.Field.workingSeniority: {'min': 0, 'max': 99},  # 工作经验
        Recruiting.Field.recruitingAgeRequest: {'min': 1, 'max': 99},  # 年龄要求
    }

    for key in min_max_mapping:
        if doc.get(key) and type(doc[key]) == dict:
            if doc[key].get('max') != None and doc[key].get('min') != None:
                pass

            # 有max无min
            elif doc[key].get('max') != None and doc[key].get('min') == None:
                doc[key]['min'] = min_max_mapping[key]['min']

            # 有min无max
            elif doc[key].get('min') != None and doc[key].get('max') == None:
                doc[key]['max'] = min_max_mapping[key]['max']

            else:
                doc[key] = {
                    'min': min_max_mapping[key]['min'],
                    'max': min_max_mapping[key]['min'],
                }

        # 空
        else:
            doc[key] = {
                'min': min_max_mapping[key]['min'],
                'max': min_max_mapping[key]['min'],
            }


def handle_recruiting(doc):
    """
    处理招聘数据
    Args:
        doc:

    Returns:
    """
    # 填充最大最小值
    fill_min_and_max(doc)

    # 填充职业类型
    if Recruiting.Field.recruitingType not in doc:
        doc[Recruiting.Field.recruitingType] = '全职'

    # 填充学历
    if Recruiting.Field.recruitingEducation not in doc:
        doc[Recruiting.Field.recruitingEducation] = '不限'

    return doc
