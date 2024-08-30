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
from flask import request

from . import api
from .. import Error
from ...extensions import logger
from ...extensions.flask import jsonify
from ...logic.permission import sign_auth
from ...logic.listed_enterprise.listed_enterprise import (
    logic_report_main_data_search,
    logic_report_main_data_scan
)


@api.route('/stock_report/report_main_data_search', methods=['GET'])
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
    page_index = request.args.get('pageIndex', default=1)
    page_size = request.args.get('pageSize', default=10)
    try:
        page_index = int(page_index)
        page_size = int(page_size)
    except:
        return jsonify(stat=0, **Error.PARAMS_ERROR), HTTPStatus.BAD_REQUEST
    code, fail_type, result = logic_report_main_data_search(keyword, keyword_type, page_index, page_size)
    if code != 1:
        if fail_type == 2:
            return jsonify(stat=0, **Error.PARAMS_ERROR), HTTPStatus.BAD_REQUEST
        elif fail_type == 3:
            return jsonify(stat=0, **Error.GET_DATA_FAIL), HTTPStatus.BAD_REQUEST
        else:
            return jsonify(stat=0, **Error.UNKNOWN_ERROR), HTTPStatus.BAD_REQUEST
    return jsonify(stat=1, data=result), HTTPStatus.OK


@api.route('/stock_report/report_main_data_scan', methods=['GET'])
@sign_auth
def report_main_data_search():
    """
    ## 搜索上市公司财报主要指标

        GET `/internal_api/daas/listed_enterprise/stock_report/report_main_data_scan`

    Params:
    * `pageIndex`
    * `pageSize`

    Returns:
    * `value`

    ---
    """

    keyword = request.args.get('matchKeyword')
    keyword_type = request.args.get('keywordType', default='name')
    page_index = request.args.get('pageIndex', default=1)
    page_size = request.args.get('pageSize', default=10)
    try:
        page_index = int(page_index)
        page_size = int(page_size)
    except:
        return jsonify(stat=0, **Error.PARAMS_ERROR), HTTPStatus.BAD_REQUEST
    code, fail_type, result = logic_report_main_data_scan(keyword, keyword_type, page_index, page_size)
    if code != 1:
        if fail_type == 2:
            return jsonify(stat=0, **Error.PARAMS_ERROR), HTTPStatus.BAD_REQUEST
        elif fail_type == 3:
            return jsonify(stat=0, **Error.GET_DATA_FAIL), HTTPStatus.BAD_REQUEST
        else:
            return jsonify(stat=0, **Error.UNKNOWN_ERROR), HTTPStatus.BAD_REQUEST
    return jsonify(stat=1, data=result), HTTPStatus.OK
