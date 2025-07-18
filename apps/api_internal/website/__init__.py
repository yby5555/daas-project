#!/usr/bin/env python
# -*- coding:utf-8 -*-
"""
    __init__.py.py
    ~~~~~~~~~~~~~~~~~~~~~~~
    网站大数据 - api层
    
    :author: yatming
    :copyright: (c) 2025, Tungee
    :date created: 2025/7/18
    :python version: 3.6

"""
from flask import Blueprint

website_api = Blueprint('website', __name__, url_prefix='/daas/website')

from . import ip
website_api.register_blueprint(ip.api)

from . import website
website_api.register_blueprint(website.api)
