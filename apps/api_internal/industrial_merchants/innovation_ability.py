# -*- coding: utf-8 -*-
"""
    innovation_ability.py
    ~~~~~~~



    :author: YangYongKeng
    :copyright: (c) 2024, Tungee
    :date created: 2024-11-14
    :python version: 3.6
"""
from http import HTTPStatus

from flask import Blueprint, request

from apps.extensions.flask import jsonify
from apps.logic.api_limit import limiter
from apps.logic.industrial_merchants.innovation_ability import logic_merchants_metrics_search, \
    logic_merchants_metrics_pagination, logic_technical_path, logic_technical_group, logic_technical_cooperation, \
    logic_technical_transfer, logic_technical_assigned
from apps.logic.permission import sign_auth

api = Blueprint('innovation_ability', __name__, url_prefix='/innovation_ability')


@api.route('/merchants_metrics/search')
@limiter.limit("50 per second")
@sign_auth
def merchants_metrics_search():
    """
    招商指标
    Returns:

    """
    keyword = request.args.get('matchKeyword')
    keyword_type = request.args.get('keywordType', default='name')

    code, error, result, req_info = logic_merchants_metrics_search(keyword, keyword_type)
    if code != 1:
        return jsonify(stat=0, **error), HTTPStatus.BAD_REQUEST
    return jsonify(stat=1, data=result, reqInfo=req_info), HTTPStatus.OK


@api.route('/merchants_metrics')
@limiter.limit("50 per second")
@sign_auth
def merchants_metrics():
    """
    招商维度指标
    Returns:

    """
    innovation_ability_grade = request.args.get('innovationAbilityGrade')
    invention_patent_grade = request.args.get('inventionPatentGrade')
    patent_growth_rate_grade = request.args.get('patentGrowthRateGrade')
    patent_layout_grade = request.args.get('patentLayoutGrade')
    tech_qualification_grade = request.args.get('techQualificationGrade')
    industrial_layout_grade = request.args.get('industrialLayoutGrade')
    industry_reputation_grade = request.args.get('industryReputationGrade')
    page_index = request.args.get('pageIndex', default=1, type=int)
    page_size = request.args.get('pageSize', default=10, type=int)

    code, error, result = logic_merchants_metrics_pagination(
        innovation_ability_grade,
        invention_patent_grade,
        patent_growth_rate_grade,
        patent_layout_grade,
        tech_qualification_grade,
        industrial_layout_grade,
        industry_reputation_grade,
        page_index, page_size
    )
    if code != 1:
        return jsonify(stat=0, **error), HTTPStatus.BAD_REQUEST
    return jsonify(stat=1, data=result), HTTPStatus.OK


@api.route('/technical_path')
@limiter.limit("50 per second")
@sign_auth
def technical_path():
    """
    技术路径
    Returns:

    """
    keyword = request.args.get('matchKeyword')
    keyword_type = request.args.get('keywordType', default='name')
    page_index = request.args.get('pageIndex', default=1, type=int)
    page_size = request.args.get('pageSize', default=10, type=int)

    code, error, result = logic_technical_path(
        keyword, keyword_type, page_index, page_size
    )
    if code != 1:
        return jsonify(stat=0, **error), HTTPStatus.BAD_REQUEST
    return jsonify(stat=1, data=result), HTTPStatus.OK


@api.route('/technical_group')
@limiter.limit("50 per second")
@sign_auth
def technical_group():
    """
    技术族群
    Returns:

    """
    keyword = request.args.get('matchKeyword')
    keyword_type = request.args.get('keywordType', default='name')
    page_index = request.args.get('pageIndex', default=1, type=int)
    page_size = request.args.get('pageSize', default=10, type=int)

    code, error, result = logic_technical_group(
        keyword, keyword_type, page_index, page_size
    )
    if code != 1:
        return jsonify(stat=0, **error), HTTPStatus.BAD_REQUEST
    return jsonify(stat=1, data=result), HTTPStatus.OK


@api.route('/technical_cooperation')
@limiter.limit("50 per second")
@sign_auth
def technical_cooperation():
    """
    技术合作
    Returns:

    """
    keyword = request.args.get('matchKeyword')
    keyword_type = request.args.get('keywordType', default='name')
    page_index = request.args.get('pageIndex', default=1, type=int)
    page_size = request.args.get('pageSize', default=10, type=int)

    code, error, result = logic_technical_cooperation(
        keyword, keyword_type, page_index, page_size
    )
    if code != 1:
        return jsonify(stat=0, **error), HTTPStatus.BAD_REQUEST
    return jsonify(stat=1, data=result), HTTPStatus.OK


@api.route('/technical_transfer')
@limiter.limit("50 per second")
@sign_auth
def technical_transfer():
    """
    技术转让
    Returns:

    """
    keyword = request.args.get('matchKeyword')
    keyword_type = request.args.get('keywordType', default='name')
    page_index = request.args.get('pageIndex', default=1, type=int)
    page_size = request.args.get('pageSize', default=10, type=int)

    code, error, result = logic_technical_transfer(
        keyword, keyword_type, page_index, page_size
    )
    if code != 1:
        return jsonify(stat=0, **error), HTTPStatus.BAD_REQUEST
    return jsonify(stat=1, data=result), HTTPStatus.OK


@api.route('/technical_assigned')
@limiter.limit("50 per second")
@sign_auth
def technical_assigned():
    """
    技术受让
    Returns:

    """
    keyword = request.args.get('matchKeyword')
    keyword_type = request.args.get('keywordType', default='name')
    page_index = request.args.get('pageIndex', default=1, type=int)
    page_size = request.args.get('pageSize', default=10, type=int)

    code, error, result = logic_technical_assigned(
        keyword, keyword_type, page_index, page_size
    )
    if code != 1:
        return jsonify(stat=0, **error), HTTPStatus.BAD_REQUEST
    return jsonify(stat=1, data=result), HTTPStatus.OK
