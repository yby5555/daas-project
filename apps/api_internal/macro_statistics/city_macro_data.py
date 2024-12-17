# -*- coding: utf-8 -*-
"""
    city_macro_data.py
    ~~~~~~~
    
    
    
    :author: YangYongKeng
    :copyright: (c) 2024, Tungee
    :date created: 2024-11-30
    :python version: 3.6
"""
from http import HTTPStatus

from flask import Blueprint, request

from apps.extensions.flask import jsonify
from apps.logic.api_limit import limiter
from apps.logic.macro_statistics.city_macro_data import logic_base_info, logic_industrial_development, \
    logic_economic_overview, logic_infrastructure
from apps.logic.permission import sign_auth

api = Blueprint('city_macro_data', __name__, url_prefix='/city_macro_data')


@api.route('/base_info')
@limiter.limit("50 per second")
@sign_auth
def base_info():
    """城市基础信息"""
    province = request.args.get('province')
    city = request.args.get('city')

    code, error, result = logic_base_info(province, city)
    if code != 1:
        return jsonify(stat=0, **error), HTTPStatus.BAD_REQUEST
    return jsonify(stat=1, data=result), HTTPStatus.OK


@api.route('/industrial_development')
@limiter.limit("50 per second")
@sign_auth
def industrial_development():
    """产业发展"""
    province = request.args.get('province')
    city = request.args.get('city')

    code, error, result = logic_industrial_development(province, city)
    if code != 1:
        return jsonify(stat=0, **error), HTTPStatus.BAD_REQUEST
    return jsonify(stat=1, data=result), HTTPStatus.OK


@api.route('/economic_overview')
@limiter.limit("50 per second")
@sign_auth
def economic_overview():
    """经济概况"""
    province = request.args.get('province')
    city = request.args.get('city')
    year = request.args.get('year', type=int)
    page_index = request.args.get('pageIndex', default=1, type=int)
    page_size = request.args.get('pageSize', default=10, type=int)

    code, error, result = logic_economic_overview(province, city, year, page_index, page_size)
    if code != 1:
        return jsonify(stat=0, **error), HTTPStatus.BAD_REQUEST
    return jsonify(stat=1, data=result), HTTPStatus.OK


@api.route('/infrastructure')
@limiter.limit("50 per second")
@sign_auth
def infrastructure():
    """基础医疗教育"""
    province = request.args.get('province')
    city = request.args.get('city')
    year = request.args.get('year', type=int)
    page_index = request.args.get('pageIndex', default=1, type=int)
    page_size = request.args.get('pageSize', default=10, type=int)

    code, error, result = logic_infrastructure(province, city, year, page_index, page_size)
    if code != 1:
        return jsonify(stat=0, **error), HTTPStatus.BAD_REQUEST
    return jsonify(stat=1, data=result), HTTPStatus.OK
