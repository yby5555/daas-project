#!/usr/bin/env python
# -*- coding:utf-8 -*-
"""
    __init__.py.py
    ~~~~~~~~~~~~~~~~~~~~~~~
    资讯大数据模块
    
    :author: yatming
    :copyright: (c) 2025, Tungee
    :date created: 2025/9/29
    :python version: 3.6

"""
from flask import Blueprint

news_api = Blueprint('news', __name__, url_prefix='/daas/news')

from . import (
    news,
)
