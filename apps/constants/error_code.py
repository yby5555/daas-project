#!/usr/bin/env python
# -*- coding:utf-8 -*-
"""
    error_code.py
    ~~~~~~~~~~~~~~~~~~~~~~~
    

    
    :author: MartinFang
    :copyright: (c) 2024, Tungee
    :date created: 2024-08-16, 21:38:27
    :python version: 3.7
"""

DAAS_ERROR = 10000


class Error:
    UNKNOWN_ERROR = {
        "err": DAAS_ERROR + 1,
        "msg": "未知错误"
    }
    PARAMS_ERROR = {
        "err": DAAS_ERROR + 2,
        "msg": "参数有误"
    }
    GET_DATA_FAIL = {
        "err": DAAS_ERROR + 3,
        "msg": "获取数据失败"
    }
