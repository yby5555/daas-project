#!/usr/bin/env python
# -*- coding:utf-8 -*-
"""
    __init__.py.py
    ~~~~~~~~~~~~~~~~~~~~~~~
    

    
    :author: MartinFang
    :copyright: (c) 2025, Tungee
    :date created: 2025-10-11, 17:51:36
    :python version: 3.7
"""

from flask import Blueprint

auto_mcp_api = Blueprint('auto_mcp', __name__, url_prefix='/daas/auto_mcp')

from . import (
    mcp_tools,
)

