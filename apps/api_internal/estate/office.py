#!/usr/bin/env python
# -*- coding:utf-8 -*-
"""
    office.py
    ~~~~~~~~~~~~~~~~~~~~~~~
    

    
    :author: MartinFang
    :copyright: (c) 2025, Tungee
    :date created: 2025-01-06, 21:25:23
    :python version: 3.7
"""

from http import HTTPStatus
from flask import Blueprint, request

from apps.api_internal import Error
from apps.extensions import logger
from apps.logic.api_limit import limiter
from apps.extensions.flask import jsonify
from apps.logic.permission import sign_auth
from apps.logic.estate.office import (
    logic_office_search,
    logic_enterprise_office_stats,
    logic_settle_in_enterprise, logic_enterprise_office_province_stats
)

api = Blueprint('office', __name__, url_prefix='/office')


@limiter.limit("50 per second")
@api.route('/office_search', methods=['GET'])
@sign_auth
def office_search():
    """
    ## 办公地址检索

        GET `/internal_api/daas/estate/office/office_search`

    Params:
    * `matchKeyword`
    * `keywordType`
    * `address`
    * `pageIndex`
    * `pageSize`

    Returns:
    * `value`

    ---
    """
    keyword = request.args.get('matchKeyword')
    keyword_type = request.args.get('keywordType', default='name')
    address = request.args.get('address')
    office_tag = request.args.get('officeTag')
    page_index = request.args.get('pageIndex', default=1, type=int)
    page_size = request.args.get('pageSize', default=10, type=int)
    code, error, result, req_info = logic_office_search(keyword, keyword_type, address, office_tag, page_index, page_size)
    if code != 1:
        return jsonify(stat=0, **error), HTTPStatus.BAD_REQUEST
    return jsonify(stat=1, data=result, reqInfo=req_info), HTTPStatus.OK


@limiter.limit("50 per second")
@api.route('/enterprise_office_stats', methods=['GET'])
@sign_auth
def enterprise_office_stats():
    """
    ## 企业办公地址统计

        GET `/internal_api/daas/estate/office/enterprise_office_stats`

    Params:
    * `matchKeyword`
    * `keywordType`
    * `pageIndex`
    * `pageSize`

    Returns:
    * `value`

    ---
    """
    keyword = request.args.get('matchKeyword')
    keyword_type = request.args.get('keywordType', default='name')
    page_index = request.args.get('pageIndex', default=1, type=int)
    page_size = request.args.get('pageSize', default=10, type=int)
    code, error, result, req_info = logic_enterprise_office_stats(keyword, keyword_type, page_index, page_size)
    if code != 1:
        return jsonify(stat=0, **error), HTTPStatus.BAD_REQUEST
    return jsonify(stat=1, data=result, reqInfo=req_info), HTTPStatus.OK


@limiter.limit("50 per second")
@api.route('/enterprise_office_province_stats', methods=['GET'])
@sign_auth
def enterprise_office_province_stats():
    """
    ## 企业办公地址统计

        GET `/internal_api/daas/estate/office/enterprise_office_province_stats`

    Params:
    * `matchKeyword`
    * `keywordType`
    * `pageIndex`
    * `pageSize`

    Returns:
    * `value`

    ---
    """
    keyword = request.args.get('matchKeyword')
    keyword_type = request.args.get('keywordType', default='name')
    page_index = request.args.get('pageIndex', default=1, type=int)
    page_size = request.args.get('pageSize', default=10, type=int)
    code, error, result, req_info = logic_enterprise_office_province_stats(keyword, keyword_type, page_index, page_size)
    if code != 1:
        return jsonify(stat=0, **error), HTTPStatus.BAD_REQUEST
    return jsonify(stat=1, data=result, reqInfo=req_info), HTTPStatus.OK


@limiter.limit("50 per second")
@api.route('/settle_in_enterprise', methods=['GET'])
@sign_auth
def settle_in_enterprise():
    """
    ## 入驻企业

        GET `/internal_api/daas/estate/office/settle_in_enterprise`

    Params:
    * `matchKeyword`
    * `keywordType`
    * `pageIndex`
    * `pageSize`

    Returns:
    * `value`

    ---
    """
    keyword = request.args.get('matchKeyword')
    page_index = request.args.get('pageIndex', default=1, type=int)
    page_size = request.args.get('pageSize', default=10, type=int)
    code, error, result = logic_settle_in_enterprise(keyword, page_index, page_size)
    if code != 1:
        return jsonify(stat=0, **error), HTTPStatus.BAD_REQUEST
    return jsonify(stat=1, data=result), HTTPStatus.OK
