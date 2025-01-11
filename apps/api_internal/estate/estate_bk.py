#!/usr/bin/env python
# -*- coding:utf-8 -*-
"""
    estate.py
    ~~~~~~~~~~~~~~~~~~~~~~~
    

    
    :author: MartinFang
    :copyright: (c) 2024, Tungee
    :date created: 2024-09-26, 11:53:23
    :python version: 3.7
"""
from http import HTTPStatus
from flask import Blueprint, request

from apps.api_internal import Error
from apps.extensions import logger
from apps.logic.api_limit import limiter
from apps.extensions.flask import jsonify
from apps.logic.permission import sign_auth
from apps.logic.estate.estate import (
    logic_estate_basic_name_search,
    logic_estate_basic_address_search,
    logic_estate_basic_enterprise_search,
    logic_estate_analysis_name_search,
    logic_estate_analysis_address_search,
)

api = Blueprint('estate', __name__, url_prefix='/estate')


@limiter.limit("50 per second")
@api.route('/estate_basic_name_search', methods=['GET'])
@sign_auth
def estate_basic_name_search():
    """
    ## 楼盘基础信息——楼盘名搜索

        GET `/internal_api/daas/estate/estate/estate_basic_name_search`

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
    keyword_type = request.args.get('keywordType')
    page_index = request.args.get('pageIndex', default=1, type=int)
    page_size = request.args.get('pageSize', default=10, type=int)
    code, error, result = logic_estate_basic_name_search(keyword, keyword_type, page_index, page_size)
    if code != 1:
        return jsonify(stat=0, **error), HTTPStatus.BAD_REQUEST
    return jsonify(stat=1, data=result), HTTPStatus.OK


@limiter.limit("50 per second")
@api.route('/estate_basic_address_search', methods=['GET'])
@sign_auth
def estate_basic_address_search():
    """
    ## 楼盘基础信息——地址搜索

        GET `/internal_api/daas/estate/estate/estate_basic_address_search`

    Params:
    * `pageIndex`
    * `pageSize`

    Returns:
    * `value`

    ---
    """

    keyword = request.args.get('matchKeyword')
    keyword_type = request.args.get('keywordType')
    page_index = request.args.get('pageIndex', default=1, type=int)
    page_size = request.args.get('pageSize', default=10, type=int)
    code, error, result = logic_estate_basic_address_search(keyword, keyword_type, page_index, page_size)
    if code != 1:
        return jsonify(stat=0, **error), HTTPStatus.BAD_REQUEST
    return jsonify(stat=1, data=result), HTTPStatus.OK


@limiter.limit("50 per second")
@api.route('/estate_basic_enterprise_search', methods=['GET'])
@sign_auth
def estate_basic_enterprise_search():
    """
    ## 楼盘基础信息——企业搜索

        GET `/internal_api/daas/estate/estate/estate_basic_enterprise_search`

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
    keyword_type = request.args.get('keywordType')
    page_index = request.args.get('pageIndex', default=1, type=int)
    page_size = request.args.get('pageSize', default=10, type=int)
    code, error, result = logic_estate_basic_enterprise_search(keyword, keyword_type, page_index, page_size)
    if code != 1:
        return jsonify(stat=0, **error), HTTPStatus.BAD_REQUEST
    return jsonify(stat=1, data=result), HTTPStatus.OK


@limiter.limit("50 per second")
@api.route('/estate_analysis_name_search', methods=['GET'])
@sign_auth
def estate_analysis_name_search():
    """
    ## 楼盘分析——楼盘名搜索

        GET `/internal_api/daas/estate/estate/estate_analysis_name_search`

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
    keyword_type = request.args.get('keywordType')
    page_index = request.args.get('pageIndex', default=1, type=int)
    page_size = request.args.get('pageSize', default=10, type=int)
    code, error, result = logic_estate_analysis_name_search(keyword, keyword_type, page_index, page_size)
    if code != 1:
        return jsonify(stat=0, **error), HTTPStatus.BAD_REQUEST
    return jsonify(stat=1, data=result), HTTPStatus.OK


@limiter.limit("50 per second")
@api.route('/estate_analysis_address_search', methods=['GET'])
@sign_auth
def estate_analysis_address_search():
    """
    ## 楼盘分析——地址搜索

        GET `/internal_api/daas/estate/estate/estate_analysis_address_search`

    Params:
    * `pageIndex`
    * `pageSize`

    Returns:
    * `value`

    ---
    """

    keyword = request.args.get('matchKeyword')
    keyword_type = request.args.get('keywordType')
    page_index = request.args.get('pageIndex', default=1, type=int)
    page_size = request.args.get('pageSize', default=10, type=int)
    code, error, result = logic_estate_analysis_address_search(keyword, keyword_type, page_index, page_size)
    if code != 1:
        return jsonify(stat=0, **error), HTTPStatus.BAD_REQUEST
    return jsonify(stat=1, data=result), HTTPStatus.OK
