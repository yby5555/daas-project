#!/usr/bin/env python
# -*- coding:utf-8 -*-
"""
    estate.py
    ~~~~~~~~~~~~~~~~~~~~~~~
    

    
    :author: MartinFang
    :copyright: (c) 2024, Tungee
    :date created: 2024-12-30, 15:27:29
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
    logic_estate_search,
    logic_estate_basic,
    logic_estate_coords,
    logic_estate_enterprise_distribution,
    logic_estate_enterprise_settle_in_stats,
    logic_estate_yearbook
)

api = Blueprint('estate', __name__, url_prefix='/estate')


@limiter.limit("50 per second")
@api.route('/estate_search', methods=['GET'])
@sign_auth
def estate_search():
    """
    ## 楼盘检索

        GET `/internal_api/daas/estate/estate/estate_search`

    Params:
    * `matchKeyword`
    * `address`
    * `estatePropertyType`
    * `pageIndex`
    * `pageSize`

    Returns:
    * `value`

    ---
    """
    keyword = request.args.get('matchKeyword')
    address = request.args.get('address')
    property_type = request.args.get('estatePropertyType')
    page_index = request.args.get('pageIndex', default=1, type=int)
    page_size = request.args.get('pageSize', default=10, type=int)
    code, error, result = logic_estate_search(keyword, address, property_type, page_index, page_size)
    if code != 1:
        return jsonify(stat=0, **error), HTTPStatus.BAD_REQUEST
    return jsonify(stat=1, data=result), HTTPStatus.OK


@limiter.limit("50 per second")
@api.route('/estate_basic', methods=['GET'])
@sign_auth
def estate_basic():
    """
    ## 楼盘检索

        GET `/internal_api/daas/estate/estate/estate_basic`

    Params:
    * `matchKeyword`

    Returns:
    * `value`

    ---
    """
    keyword = request.args.get('matchKeyword')
    code, error, result = logic_estate_basic(keyword)
    if code != 1:
        return jsonify(stat=0, **error), HTTPStatus.BAD_REQUEST
    return jsonify(stat=1, data=result), HTTPStatus.OK


@limiter.limit("50 per second")
@api.route('/estate_coords', methods=['GET'])
@sign_auth
def estate_coords():
    """
    ## 楼盘检索

        GET `/internal_api/daas/estate/estate/estate_coords`

    Params:
    * `matchKeyword`

    Returns:
    * `value`

    ---
    """
    keyword = request.args.get('matchKeyword')
    code, error, result = logic_estate_coords(keyword)
    if code != 1:
        return jsonify(stat=0, **error), HTTPStatus.BAD_REQUEST
    return jsonify(stat=1, data=result), HTTPStatus.OK


@limiter.limit("50 per second")
@api.route('/estate_enterprise_distribution', methods=['GET'])
@sign_auth
def estate_enterprise_distribution():
    """
    ## 楼盘入驻企业分布

        GET `/internal_api/daas/estate/estate/estate_enterprise_distribution`

    Params:
    * `matchKeyword`

    Returns:
    * `value`

    ---
    """
    keyword = request.args.get('matchKeyword')
    code, error, result = logic_estate_enterprise_distribution(keyword)
    if code != 1:
        return jsonify(stat=0, **error), HTTPStatus.BAD_REQUEST
    return jsonify(stat=1, data=result), HTTPStatus.OK


@limiter.limit("50 per second")
@api.route('/estate_enterprise_settle_in_stats', methods=['GET'])
@sign_auth
def estate_enterprise_settle_in_stats():
    """
    ## 楼盘入驻企业统计

        GET `/internal_api/daas/estate/estate/estate_enterprise_settle_in_stats`

    Params:
    * `matchKeyword`

    Returns:
    * `value`

    ---
    """
    keyword = request.args.get('matchKeyword')
    code, error, result = logic_estate_enterprise_settle_in_stats(keyword)
    if code != 1:
        return jsonify(stat=0, **error), HTTPStatus.BAD_REQUEST
    return jsonify(stat=1, data=result), HTTPStatus.OK


@limiter.limit("50 per second")
@api.route('/estate_yearbook', methods=['GET'])
@sign_auth
def estate_yearbook():
    """
    ## 楼盘年鉴

        GET `/internal_api/daas/estate/estate/estate_yearbook`

    Params:
    * `matchKeyword`

    Returns:
    * `value`

    ---
    """
    keyword = request.args.get('matchKeyword')
    code, error, result = logic_estate_yearbook(keyword)
    if code != 1:
        return jsonify(stat=0, **error), HTTPStatus.BAD_REQUEST
    return jsonify(stat=1, data=result), HTTPStatus.OK