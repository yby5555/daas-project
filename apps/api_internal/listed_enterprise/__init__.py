#!/usr/bin/env python
# -*- coding:utf-8 -*-
"""
    __init__.py.py
    ~~~~~~~~~~~~~~~~~~~~~~~
    上市企业模块数据内部接口

    
    :author: MartinFang
    :copyright: (c) 2024, Tungee
    :date created: 2024-08-28, 20:30:37
    :python version: 3.7
"""

from flask import Blueprint


api = Blueprint("listed_enterprise", __name__, url_prefix='/daas/listed_enterprise')

from . import (
    stock_report
)

api.register_blueprint(stock_report.api)
