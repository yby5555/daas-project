# -*- coding: utf-8 -*-
"""
    __init__.py
    ~~~~~~~
    
    
    
    :author: YangYongKeng
    :copyright: (c) 2025, Tungee
    :date created: 2025-12-30
    :python version: 3.8
"""
from flask import Blueprint

enterprise_search_api = Blueprint('enterprise_search', __name__, url_prefix='/daas/enterprise_search')

from . import advance_search
enterprise_search_api.register_blueprint(advance_search.api)

