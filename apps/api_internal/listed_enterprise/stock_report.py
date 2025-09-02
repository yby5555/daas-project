#!/usr/bin/env python
# -*- coding:utf-8 -*-
"""
    listed_enterprise.py
    ~~~~~~~~~~~~~~~~~~~~~~~
    

    
    :author: MartinFang
    :copyright: (c) 2024, Tungee
    :date created: 2024-08-29, 10:34:09
    :python version: 3.7
"""

from http import HTTPStatus
from flask import Blueprint, request

from apps.api_internal import Error
from apps.extensions import logger
from apps.extensions.flask import jsonify
from apps.logic.api_limit import limiter
from apps.logic.permission import sign_auth
from apps.logic.listed_enterprise.stock_report import (
    logic_report_main_data_search,
    logic_report_main_data_scan,
    logic_report_balance_search,
    logic_report_balance_scan,
    logic_report_income_search,
    logic_report_income_scan,
    logic_report_cashflow_search,
    logic_report_cashflow_scan,
    logic_report_main_business_analysis_search,
    logic_report_main_business_analysis_scan,
)

api = Blueprint('stock_report', __name__, url_prefix='/stock_report')


@api.route('/report_main_data_search', methods=['GET'])
@limiter.limit("50 per second")
@sign_auth
def report_main_data_search():
    """
    ## 搜索上市公司财报主要指标

        GET `/internal_api/daas/listed_enterprise/stock_report/report_main_data_search`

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
    code, error, result = logic_report_main_data_search(keyword, keyword_type, page_index, page_size)
    if code != 1:
        return jsonify(stat=0, **error), HTTPStatus.BAD_REQUEST
    return jsonify(stat=1, data=result), HTTPStatus.OK


@api.route('/report_main_data_scan', methods=['GET'])
@limiter.limit("50 per second")
@sign_auth
def report_main_data_scan():
    """
    ## 遍历上市公司财报主要指标

        GET `/internal_api/daas/listed_enterprise/stock_report/report_main_data_scan`

    Params:
    * `pageIndex`
    * `pageSize`

    Returns:
    * `value`

    ---
    """
    page_index = request.args.get('pageIndex', default=1, type=int)
    page_size = request.args.get('pageSize', default=10, type=int)
    code, error, result = logic_report_main_data_scan(page_index, page_size)
    if code != 1:
        return jsonify(stat=0, **error), HTTPStatus.BAD_REQUEST
    return jsonify(stat=1, data=result), HTTPStatus.OK


@api.route('/report_balance_search', methods=['GET'])
@limiter.limit("50 per second")
@sign_auth
def report_balance_search():
    """
    ## 搜索上市公司财报资产负债

        GET `/internal_api/daas/listed_enterprise/stock_report/report_balance_search`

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
    code, error, result = logic_report_balance_search(keyword, keyword_type, page_index, page_size)
    if code != 1:
        return jsonify(stat=0, **error), HTTPStatus.BAD_REQUEST
    return jsonify(stat=1, data=result), HTTPStatus.OK


@api.route('/report_balance_scan', methods=['GET'])
@limiter.limit("50 per second")
@sign_auth
def report_balance_scan():
    """
    ## 遍历上市公司财报资产负债

        GET `/internal_api/daas/listed_enterprise/stock_report/report_balance_scan`

    Params:
    * `pageIndex`
    * `pageSize`

    Returns:
    * `value`

    ---
    """
    page_index = request.args.get('pageIndex', default=1, type=int)
    page_size = request.args.get('pageSize', default=10, type=int)
    code, error, result = logic_report_balance_scan(page_index, page_size)
    if code != 1:
        return jsonify(stat=0, **error), HTTPStatus.BAD_REQUEST
    return jsonify(stat=1, data=result), HTTPStatus.OK


@api.route('/report_income_search', methods=['GET'])
@limiter.limit("50 per second")
@sign_auth
def report_income_search():
    """
    ## 搜索上市公司财报利润

        GET `/internal_api/daas/listed_enterprise/stock_report/report_income_search`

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
    code, error, result = logic_report_income_search(keyword, keyword_type, page_index, page_size)
    if code != 1:
        return jsonify(stat=0, **error), HTTPStatus.BAD_REQUEST
    return jsonify(stat=1, data=result), HTTPStatus.OK


@api.route('/report_income_scan', methods=['GET'])
@limiter.limit("50 per second")
@sign_auth
def report_income_scan():
    """
    ## 遍历上市公司财报利润

        GET `/internal_api/daas/listed_enterprise/stock_report/report_income_scan`

    Params:
    * `pageIndex`
    * `pageSize`

    Returns:
    * `value`

    ---
    """
    page_index = request.args.get('pageIndex', default=1, type=int)
    page_size = request.args.get('pageSize', default=10, type=int)
    code, error, result = logic_report_income_scan(page_index, page_size)
    if code != 1:
        return jsonify(stat=0, **error), HTTPStatus.BAD_REQUEST
    return jsonify(stat=1, data=result), HTTPStatus.OK


@api.route('/report_cashflow_search', methods=['GET'])
@limiter.limit("50 per second")
@sign_auth
def report_cashflow_search():
    """
    ## 搜索上市公司财报现金流量

        GET `/internal_api/daas/listed_enterprise/stock_report/report_cashflow_search`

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
    code, error, result = logic_report_cashflow_search(keyword, keyword_type, page_index, page_size)
    if code != 1:
        return jsonify(stat=0, **error), HTTPStatus.BAD_REQUEST
    return jsonify(stat=1, data=result), HTTPStatus.OK


@api.route('/report_cashflow_scan', methods=['GET'])
@limiter.limit("50 per second")
@sign_auth
def report_cashflow_scan():
    """
    ## 遍历上市公司财报现金流量

        GET `/internal_api/daas/listed_enterprise/stock_report/report_cashflow_scan`

    Params:
    * `pageIndex`
    * `pageSize`

    Returns:
    * `value`

    ---
    """
    page_index = request.args.get('pageIndex', default=1, type=int)
    page_size = request.args.get('pageSize', default=10, type=int)
    code, error, result = logic_report_cashflow_scan(page_index, page_size)
    if code != 1:
        return jsonify(stat=0, **error), HTTPStatus.BAD_REQUEST
    return jsonify(stat=1, data=result), HTTPStatus.OK


@api.route('/report_main_business_analysis_search', methods=['GET'])
@limiter.limit("50 per second")
@sign_auth
def report_main_business_analysis_search():
    """
    ## 搜索上市公司财报主营构成分析

        GET `/internal_api/daas/listed_enterprise/stock_report/report_main_business_analysis_search`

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
    code, error, result = logic_report_main_business_analysis_search(keyword, keyword_type, page_index, page_size)
    if code != 1:
        return jsonify(stat=0, **error), HTTPStatus.BAD_REQUEST
    return jsonify(stat=1, data=result), HTTPStatus.OK


@api.route('/report_main_business_analysis_scan', methods=['GET'])
@limiter.limit("50 per second")
@sign_auth
def report_main_business_analysis_scan():
    """
    ## 遍历上市公司财报主营构成分析

        GET `/internal_api/daas/listed_enterprise/stock_report/report_main_business_analysis_scan`

    Params:
    * `pageIndex`
    * `pageSize`

    Returns:
    * `value`

    ---
    """
    page_index = request.args.get('pageIndex', default=1, type=int)
    page_size = request.args.get('pageSize', default=10, type=int)
    code, error, result = logic_report_main_business_analysis_scan(page_index, page_size)
    if code != 1:
        return jsonify(stat=0, **error), HTTPStatus.BAD_REQUEST
    return jsonify(stat=1, data=result), HTTPStatus.OK
