#!/usr/bin/env python
# -*- coding:utf-8 -*-
"""
    strategic_emerging_industry.py
    ~~~~~~~~~~~~~~~~~~~~~~~
    

    
    :author: MartinFang
    :copyright: (c) 2025, Tungee
    :date created: 2025-04-10, 01:45:38
    :python version: 3.7
"""

from http import HTTPStatus
from flask import Blueprint, request

from apps.logic.api_limit import limiter
from apps.extensions.flask import jsonify
from apps.logic.permission import sign_auth
from apps.logic.industrial_merchants.strategic_emerging_industry import (
    logic_strategic_emerging_industry_basic_info,
    logic_strategic_emerging_industry_search,
)
api = Blueprint('strategic_emerging_industry', __name__, url_prefix='/strategic_emerging_industry')


@limiter.limit("10 per second")
@api.route('/strategic_emerging_industry_basic_info', methods=['GET'])
@sign_auth
def strategic_emerging_industry_basic_info():
    """
    ## 战新基础数据

        GET `/internal_api/daas/industrial_merchants/strategic_emerging_industry/strategic_emerging_industry_basic_info`

    Returns:
    * `value`

    ---
    """
    industry_id = request.args.get('industryId')
    region = request.args.get('region')
    code, error, result = logic_strategic_emerging_industry_basic_info(industry_id, region)
    if code != 1:
        return jsonify(stat=0, **error), HTTPStatus.BAD_REQUEST
    return jsonify(stat=1, data=result), HTTPStatus.OK


@limiter.limit("50 per second")
@api.route('/strategic_emerging_industry_search', methods=['GET'])
@sign_auth
def strategic_emerging_industry_search():
    """
    ## 战新新兴产业检索

        GET `/internal_api/daas/industrial_merchants/strategic_emerging_industry/strategic_emerging_industry_search`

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
    code, error, result = logic_strategic_emerging_industry_search(industry_id, region, page_index, page_size)
    if code != 1:
        return jsonify(stat=0, **error), HTTPStatus.BAD_REQUEST
    return jsonify(stat=1, data=result), HTTPStatus.OK