# -*- coding: utf-8 -*-
"""
    agricultural_statistics.py
    ~~~~~~~



    :author: YBY
    :copyright: (c) 2025, Tungee
    :date created: 2025-11-24
    :python version: 3.8
"""
from http import HTTPStatus

from flask import Blueprint, request

from apps.extensions.flask import jsonify
from apps.logic.api_limit import limiter
from apps.logic.permission import sign_auth
from apps.logic.agricultural.agricultural_statistics import (
    logic_agricultural_index_search,
    logic_agricultural_report_index,
    logic_agricultural_product_search,
    logic_agricultural_report_detail,
    logic_agricultural_last_month_price,
    logic_agricultural_detail_market_list,
    logic_agricultural_detail_market_history,
    logic_agricultural_product_path,
    logic_agricultural_product_detail
)


api = Blueprint('agricultural_statistics', __name__, url_prefix='/agricultural_statistics')


@api.route('/index_search', methods=["GET"])
@sign_auth
@limiter.limit("50 per second")
def agricultural_index_search():
    """
    农业指数查询

        GET `/internal_api/daas/agricultural/agricultural_statistics/index_search`
    """
    publish_time = request.args.get('publishTime', default='', type=str)
    code, error, result = logic_agricultural_index_search(publish_time)

    if code != 1:
        return jsonify(stat=0, **error), HTTPStatus.BAD_REQUEST
    return jsonify(stat=1, data=result), HTTPStatus.OK


@api.route('/report_index', methods=["GET"])
@sign_auth
@limiter.limit("50 per second")
def agricultural_report_index():
    """
    农业报告查询

        GET `/internal_api/daas/agricultural/agricultural_statistics/report_index`
    """
    report_type = request.args.get('report_type', default='', type=str)
    size = request.args.get('size', default=0, type=int)
    code, error, result = logic_agricultural_report_index(report_type, size)

    if code != 1:
        return jsonify(stat=0, **error), HTTPStatus.BAD_REQUEST
    return jsonify(stat=1, data=result), HTTPStatus.OK


@api.route('/product_search', methods=["GET"])
@sign_auth
@limiter.limit("50 per second")
def agricultural_product_search():
    """
    农业产品查询

            GET `/internal_api/daas/agricultural/agricultural_statistics/product_search`
    """
    page_index = request.args.get('pageIndex', default=0, type=int)
    page_size = request.args.get('pageSize', default=0, type=int)
    product_name = request.args.get('productName', default='', type=str)
    code, error, result = logic_agricultural_product_search(page_index, page_size, product_name)
    if code != 1:
        return jsonify(stat=0, **error), HTTPStatus.BAD_REQUEST
    return jsonify(stat=1, data=result), HTTPStatus.OK


@api.route('/report_detail', methods=["GET"])
@sign_auth
@limiter.limit("50 per second")
def agricultural_report_detail():
    """
    农业报告详情信息查询

            GET `/internal_api/daas/agricultural/agricultural_statistics/report_detail`
    """
    report_id = request.args.get('reportId', default='', type=str)
    code, error, result = logic_agricultural_report_detail(report_id)
    if code != 1:
        return jsonify(stat=0, **error), HTTPStatus.BAD_REQUEST
    return jsonify(stat=1, data=result), HTTPStatus.OK


@api.route('/last_month_price', methods=["GET"])
@sign_auth
@limiter.limit("50 per second")
def agricultural_last_month_price():
    """
    农业近一个月价格走势

            GET `/internal_api/daas/agricultural/agricultural_statistics/last_month_price`
    """
    product_name = request.args.get('productName', default='', type=str)
    publish_time = request.args.get('publishTime', default='', type=str)
    code, error, result = logic_agricultural_last_month_price(product_name, publish_time)
    if code != 1:
        return jsonify(stat=0, **error), HTTPStatus.BAD_REQUEST
    return jsonify(stat=1, data=result), HTTPStatus.OK


@api.route('/detail_market_list', methods=["GET"])
@sign_auth
@limiter.limit("50 per second")
def agricultural_detail_market_list():
    """
    农业产品详情页 各市场详情信息

            GET `/internal_api/daas/agricultural/agricultural_statistics/detail_market_list`
    """
    product_name = request.args.get('productName', default='', type=str)
    origin = request.args.get('origin', default='', type=str)
    start_date = request.args.get('startDate', default='', type=str)
    end_date = request.args.get('endDate', default='', type=str)
    page_index = request.args.get('pageIndex', default=1, type=int)
    page_size = request.args.get('pageSize', default=5, type=int)
    code, error, result = logic_agricultural_detail_market_list(product_name, origin, start_date, end_date, page_index,
                                                                page_size)
    if code != 1:
        return jsonify(stat=0, **error), HTTPStatus.BAD_REQUEST
    return jsonify(stat=1, data=result), HTTPStatus.OK


@api.route('/detail_markets_history', methods=["GET"])
@sign_auth
@limiter.limit("50 per second")
def agricultural_detail_markets_history():
    """
    农业产品各市场历史信息

            GET `/internal_api/daas/agricultural/agricultural_statistics/detail_markets_history`
    """
    product_name = request.args.get('productName', default='', type=str)
    page_index = request.args.get('pageIndex', default=1, type=int)
    page_size = request.args.get('pageSize', default=5, type=int)
    code, error, result = logic_agricultural_detail_market_history(product_name, page_index, page_size)
    if code != 1:
        return jsonify(stat=0, **error), HTTPStatus.BAD_REQUEST
    return jsonify(stat=1, data=result), HTTPStatus.OK


@api.route('/product_path', methods=["GET"])
@sign_auth
@limiter.limit("50 per second")
def agricultural_product_path():
    """
    农业产品列表页查询

        GET `/internal_api/daas/agricultural/agricultural_statistics/product_path`
    """
    page_index = request.args.get('pageIndex', default=0, type=int)
    page_size = request.args.get('pageSize', default=0, type=int)
    code, error, result = logic_agricultural_product_path(page_index, page_size)

    if code != 1:
        return jsonify(stat=0, **error), HTTPStatus.BAD_REQUEST
    return jsonify(stat=1, data=result), HTTPStatus.OK


@api.route('/product_detail', methods=["GET"])
@sign_auth
@limiter.limit("50 per second")
def agricultural_product_detail():
    """
    农业产品详情页

        GET `/internal_api/daas/agricultural/agricultural_statistics/product_detail`
    """
    product_id = request.args.get('productId', default='', type=str)
    code, error, result = logic_agricultural_product_detail(product_id)

    if code != 1:
        return jsonify(stat=0, **error), HTTPStatus.BAD_REQUEST
    return jsonify(stat=1, data=result), HTTPStatus.OK
