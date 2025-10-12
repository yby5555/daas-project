#!/usr/bin/env python
# -*- coding:utf-8 -*-
"""
    mcp_tools.py
    ~~~~~~~~~~~~~~~~~~~~~~~
    

    
    :author: MartinFang
    :copyright: (c) 2025, Tungee
    :date created: 2025-10-12, 15:53:02
    :python version: 3.7
"""

from http import HTTPStatus
from flask import Blueprint, request

from apps.logic.api_limit import limiter
from apps.extensions.flask import jsonify
from apps.logic.permission import sign_auth
from apps.api_internal.auto_mcp import auto_mcp_api
from apps.logic.auto_mcp.mcp_tools import logic_search_mcp_tools


@limiter.limit("10 per second")
@auto_mcp_api.route('/search_mcp_tools', methods=['POST'])
@sign_auth
def search_mcp_tools():
    """
    ## 查找合适的mcp工具

    GET /internal_api/daas/auto-mcp/search_mcp_tools
    Params:
        * query (str) - 待拆分的语句
    Return:

    """
    query = request.form.get('query')
    code, error, result = logic_search_mcp_tools(query)
    if code != 1:
        return jsonify(stat=0, **error), HTTPStatus.BAD_REQUEST
    return jsonify(stat=1, data=result), HTTPStatus.OK
