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
    logic_economic_overview, logic_infrastructure, logic_population, logic_financial_data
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
    match_keyword = request.args.get('matchKeyword')
    keyword_type = request.args.get('keywordType', default='province')

    code, error, result, data_version = logic_industrial_development(match_keyword, keyword_type)
    if code != 1:
        return jsonify(stat=0, **error), HTTPStatus.BAD_REQUEST
    return jsonify(stat=1, data=result, dataVersion=data_version), HTTPStatus.OK


@api.route('/economic_overview')
@limiter.limit("50 per second")
@sign_auth
def economic_overview():
    """经济概况"""
    match_keyword = request.args.get('matchKeyword')
    keyword_type = request.args.get('keywordType', default='province')

    code, error, result, data_version = logic_economic_overview(match_keyword, keyword_type)
    if code != 1:
        return jsonify(stat=0, **error), HTTPStatus.BAD_REQUEST
    return jsonify(stat=1, data=result, dataVersion=data_version), HTTPStatus.OK


@api.route('/infrastructure')
@limiter.limit("50 per second")
@sign_auth
def infrastructure():
    """基础建设"""
    match_keyword = request.args.get('matchKeyword')
    keyword_type = request.args.get('keywordType', default='province')

    code, error, result, data_version = logic_infrastructure(match_keyword, keyword_type)
    if code != 1:
        return jsonify(stat=0, **error), HTTPStatus.BAD_REQUEST
    return jsonify(stat=1, data=result, dataVersion=data_version), HTTPStatus.OK


@api.route('/population')
@limiter.limit("50 per second")
@sign_auth
def population():
    """人口数据"""
    match_keyword = request.args.get('matchKeyword')
    keyword_type = request.args.get('keywordType', default='province')

    code, error, result, data_version = logic_population(match_keyword, keyword_type)
    if code != 1:
        return jsonify(stat=0, **error), HTTPStatus.BAD_REQUEST
    return jsonify(stat=1, data=result, dataVersion=data_version), HTTPStatus.OK


@api.route('/financial_data')
@limiter.limit("50 per second")
@sign_auth
def financial_data():
    """金融数据"""
    match_keyword = request.args.get('matchKeyword')
    keyword_type = request.args.get('keywordType', default='province')

    code, error, result, data_version = logic_financial_data(match_keyword, keyword_type)
    if code != 1:
        return jsonify(stat=0, **error), HTTPStatus.BAD_REQUEST
    return jsonify(stat=1, data=result, dataVersion=data_version), HTTPStatus.OK
