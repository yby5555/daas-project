#!/usr/bin/env python
# -*- coding:utf-8 -*-
"""
    industry_chain.py
    ~~~~~~~~~~~~~~~~~~~~~~~
    

    
    :author: MartinFang
    :copyright: (c) 2025, Tungee
    :date created: 2025-04-10, 15:58:08
    :python version: 3.7
"""


from http import HTTPStatus
from flask import Blueprint, request

from apps.logic.api_limit import limiter
from apps.extensions.flask import jsonify
from apps.logic.permission import sign_auth
from apps.logic.industrial_merchants.industry_chain import (
    logic_industry_chain_basic_info,
    logic_industry_chain_search,
)
api = Blueprint('industry_chain', __name__, url_prefix='/industry_chain')


@limiter.limit("10 per second")
@api.route('/industry_chain_basic_info', methods=['GET'])
@sign_auth
def industry_chain_basic_info():
    """
    ## 产业链基础数据

        GET `/internal_api/daas/industrial_merchants/industry_chain/industry_chain_basic_info`

    Returns:
    * `value`

    ---
    """
    industry_id = request.args.get('industryId')
    region = request.args.get('region')
    code, error, result = logic_industry_chain_basic_info(industry_id, region)
    if code != 1:
        return jsonify(stat=0, **error), HTTPStatus.BAD_REQUEST
    return jsonify(stat=1, data=result), HTTPStatus.OK


@limiter.limit("50 per second")
@api.route('/industry_chain_search', methods=['GET'])
@sign_auth
def industry_chain_search():
    """
    ## 产业链检索

        GET `/internal_api/daas/industrial_merchants/industry_chain/industry_chain_search`

    Params:
    * `industryId`
    * `region`

    Returns:
    * `value`

    ---
    """
    industry_id = request.args.get('industryId')
    region = request.args.get('region')
    page_index = request.args.get('pageIndex', default=1, type=int)
    page_size = request.args.get('pageSize', default=10, type=int)
    code, error, result = logic_industry_chain_search(industry_id, region, page_index, page_size)
    if code != 1:
        return jsonify(stat=0, **error), HTTPStatus.BAD_REQUEST
    return jsonify(stat=1, data=result), HTTPStatus.OK
