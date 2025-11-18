# -*- coding: utf-8 -*-
"""
    estate_data.py
    ~~~~~~~
    
    楼宇大数据接口
    
    :author: YangYongKeng
    :copyright: (c) 2025, Tungee
    :date created: 2025-10-16
    :python version: 3.8
"""
from http import HTTPStatus

from flask import Blueprint, request

from apps.extensions.flask import jsonify
from apps.logic.api_limit import limiter
from apps.logic.estate.estate_data import logic_estate_list, logic_estate_details, logic_estate_analysis, \
    logic_estate_enterprise, logic_estate_yearbook, logic_estate_type_stats, logic_estate_theme_stats, \
    logic_estate_yearbook_stats
from apps.logic.permission import sign_auth
from apps.utils.common import validate_pagination_params

api = Blueprint('estate_data', __name__, url_prefix='/estate_data')


@api.route('/estate_type_stats')
@sign_auth
@limiter.limit("50 per second")
def estate_type_stats():
    """
    楼宇大数据首页-类型统计

    Returns:

    """

    code, error, result, req_info = logic_estate_type_stats()
    if code != 1:
        return jsonify(stat=0, **error), HTTPStatus.BAD_REQUEST
    return jsonify(stat=1, data=result), HTTPStatus.OK


@api.route('/estate_theme_stats')
@sign_auth
@limiter.limit("50 per second")
def estate_theme_stats():
    """
    楼宇大数据首页-产业主题统计

    Returns:

    """

    code, error, result, req_info = logic_estate_theme_stats()
    if code != 1:
        return jsonify(stat=0, **error), HTTPStatus.BAD_REQUEST
    return jsonify(stat=1, data=result), HTTPStatus.OK


@api.route('/estate_list', methods=['POST'])
@validate_pagination_params
@sign_auth
@limiter.limit("50 per second")
def estate_list():
    """
    楼宇大数据列表页查询
    Returns:

    """
    keyword = request.form.get('keyword', default='')
    address = request.form.get('estateAddress', default='')
    property_type = request.form.get('estatePropertyType', default='')
    industry_theme = request.form.get('estateThemeList', default='')
    page_index = request.form.get('pageIndex', default=1, type=int)
    page_size = request.form.get('pageSize', default=10, type=int)

    code, error, result, req_info = logic_estate_list(keyword, address, property_type, industry_theme, page_index, page_size)

    if code != 1:
        return jsonify(stat=0, **error), HTTPStatus.BAD_REQUEST
    return jsonify(stat=1, data=result), HTTPStatus.OK


@api.route('/estate_details/<estate_id>')
@sign_auth
@limiter.limit("50 per second")
def estate_details(estate_id):
    """
    楼宇大数据详情页-楼宇信息

    Args:
        estate_id:

    Returns:

    """
    code, error, result, req_info = logic_estate_details(estate_id)
    if code != 1:
        return jsonify(stat=0, **error), HTTPStatus.BAD_REQUEST
    return jsonify(stat=1, data=result), HTTPStatus.OK



@api.route('/estate_analysis/<estate_id>')
@sign_auth
@limiter.limit("50 per second")
def estate_analysis(estate_id):
    """
    楼宇大数据详情页-楼宇分析

    Args:
        estate_id:

    Returns:

    """
    code, error, result, req_info = logic_estate_analysis(estate_id)
    if code != 1:
        return jsonify(stat=0, **error), HTTPStatus.BAD_REQUEST
    return jsonify(stat=1, data=result), HTTPStatus.OK


@api.route('/estate_enterprise/<estate_id>', methods=['POST'])
@sign_auth
@limiter.limit("50 per second")
def estate_enterprise(estate_id):
    """
    楼宇大数据-办公企业

    form_data:
        settleType:

    Args:
        estate_id:

    Returns:

    """
    code, error, result, req_info = logic_estate_enterprise(estate_id, request.form)
    if code != 1:
        return jsonify(stat=0, **error), HTTPStatus.BAD_REQUEST
    return jsonify(stat=1, data=result), HTTPStatus.OK


@api.route('/estate_yearbook/<estate_id>', methods=['POST'])
@sign_auth
@limiter.limit("50 per second")
def estate_yearbook(estate_id):
    """
    楼宇大数据-楼宇年鉴

    form_data:
        settleType:

    Args:
        estate_id:

    Returns:

    """
    code, error, result, req_info = logic_estate_yearbook(estate_id, request.form)
    if code != 1:
        return jsonify(stat=0, **error), HTTPStatus.BAD_REQUEST
    return jsonify(stat=1, data=result), HTTPStatus.OK


@api.route('/estate_yearbook_stats/<estate_id>')
@sign_auth
@limiter.limit("50 per second")
def estate_yearbook_stats(estate_id):
    """
    楼宇大数据-楼宇年鉴

    form_data:
        settleType:

    Args:
        estate_id:

    Returns:

    """
    code, error, result, req_info = logic_estate_yearbook_stats(estate_id, request.args)
    if code != 1:
        return jsonify(stat=0, **error), HTTPStatus.BAD_REQUEST
    return jsonify(stat=1, data=result), HTTPStatus.OK
