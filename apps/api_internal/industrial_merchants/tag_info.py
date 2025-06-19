from http import HTTPStatus

from flask import Blueprint, request, make_response

from apps.extensions.flask import jsonify
from apps.logic.api_limit import limiter
from apps.logic.industrial_merchants.tag_info import (
    logic_micro_enterprise, logic_ranking_list_search, logic_ranking_list_pagination,
    logic_qualification_search, logic_qualification_pagination,
    logic_enterprise_scale_pagination, logic_enterprise_scale_search,
    logic_merchants_tags_pagination, logic_merchants_tags_search, logic_enterprise_qualification_search
)
from apps.logic.permission import sign_auth
from apps.model.industrial_merchants.daas_enterprise import DaasEnterprise

api = Blueprint('tag_info', __name__, url_prefix='/tag_info')


@api.route('/ranking_list/search')
@limiter.limit("50 per second")
@sign_auth
def ranking_list_search():
    """企业榜单查询"""
    keyword = request.args.get('matchKeyword')
    keyword_type = request.args.get('keywordType', default='name')
    page_index = request.args.get('pageIndex', default=1, type=int)
    page_size = request.args.get('pageSize', default=10, type=int)

    code, error, result = logic_ranking_list_search(keyword, keyword_type, page_index, page_size)
    if code != 1:
        return jsonify(stat=0, **error), HTTPStatus.BAD_REQUEST
    return jsonify(stat=1, data=result), HTTPStatus.OK


@api.route('/ranking_list')
@limiter.limit("50 per second")
@sign_auth
def ranking_list():
    """榜单类型&年份查询"""
    rank_list_type = request.args.get('rankingListType')
    rank_list_year = request.args.get('rankingListYear', type=int)
    page_index = request.args.get('pageIndex', default=1, type=int)
    page_size = request.args.get('pageSize', default=10, type=int)

    code, error, result = logic_ranking_list_pagination(rank_list_type, rank_list_year, page_index, page_size)
    if code != 1:
        return jsonify(stat=0, **error), HTTPStatus.BAD_REQUEST
    return jsonify(stat=1, data=result), HTTPStatus.OK


@api.route('/qualification/search')
@limiter.limit("50 per second")
@sign_auth
def qualification_search():
    """企业资质"""
    keyword = request.args.get('matchKeyword')
    keyword_type = request.args.get('keywordType', default='name')
    page_index = request.args.get('pageIndex', default=1, type=int)
    page_size = request.args.get('pageSize', default=10, type=int)

    code, error, result = logic_qualification_search(keyword, keyword_type, page_index, page_size)
    if code != 1:
        return jsonify(stat=0, **error), HTTPStatus.BAD_REQUEST
    return jsonify(stat=1, data=result), HTTPStatus.OK


@api.route('/qualification')
@limiter.limit("50 per second")
@sign_auth
def qualification():
    """企业资质"""
    qualification_class = request.args.get('qualificationClasses')
    qualification_type = request.args.get('qualificationType')
    publish_year = request.args.get('publishYear', type=int)
    page_index = request.args.get('pageIndex', default=1, type=int)
    page_size = request.args.get('pageSize', default=10, type=int)

    code, error, result = logic_qualification_pagination(qualification_class, qualification_type, publish_year,
                                                         page_index, page_size)
    if code != 1:
        return jsonify(stat=0, **error), HTTPStatus.BAD_REQUEST
    return jsonify(stat=1, data=result), HTTPStatus.OK


@api.route('/enterprise_qualification/search')
@limiter.limit("50 per second")
@sign_auth
def enterprise_qualification_search():
    """
    企业榜单资质
    Returns:

    """
    keyword = request.args.get('matchKeyword')
    keyword_type = request.args.get('keywordType', default='name')

    code, error, result, req_info = logic_enterprise_qualification_search(keyword, keyword_type)
    if code != 1:
        return jsonify(stat=0, **error), HTTPStatus.BAD_REQUEST
    return jsonify(stat=1, data=result, reqInfo=req_info), HTTPStatus.OK


@api.route('/enterprise_scale')
@limiter.limit("50 per second")
@sign_auth
def enterprise_scale():
    """企业规模"""
    enterprise_size = request.args.get(DaasEnterprise.Field.enterpriseSize)
    is_industry = request.args.get(DaasEnterprise.Field.isAboveScaleIndustry, type=int)
    is_service = request.args.get(DaasEnterprise.Field.isAboveScaleService, type=int)
    is_wholesale_retail = request.args.get(DaasEnterprise.Field.isAboveScaleWholesaleRetail, type=int)
    is_acmd_catering = request.args.get(DaasEnterprise.Field.isAboveScaleAccommodationCatering, type=int)
    page_index = request.args.get('pageIndex', default=1, type=int)
    page_size = request.args.get('pageSize', default=10, type=int)

    code, error, result = logic_enterprise_scale_pagination(enterprise_size, is_industry, is_service,
                                                            is_wholesale_retail, is_acmd_catering, page_index,
                                                            page_size)
    if code != 1:
        return jsonify(stat=0, **error), HTTPStatus.BAD_REQUEST
    return jsonify(stat=1, data=result), HTTPStatus.OK


@api.route('/enterprise_scale/search')
@limiter.limit("50 per second")
@sign_auth
def enterprise_scale_search():
    """企业规模"""
    keyword = request.args.get('matchKeyword')
    keyword_type = request.args.get('keywordType', default='name')

    code, error, result, req_info = logic_enterprise_scale_search(keyword, keyword_type)
    if code != 1:
        return jsonify(stat=0, **error), HTTPStatus.BAD_REQUEST
    return jsonify(stat=1, data=result, reqInfo=req_info), HTTPStatus.OK


@api.route('/merchants_tags/<string:tag>')
@limiter.limit("50 per second")
@sign_auth
def merchants_tags(tag):
    """商机指标"""
    page_index = request.args.get('pageIndex', default=1, type=int)
    page_size = request.args.get('pageSize', default=10, type=int)

    code, error, result = logic_merchants_tags_pagination(tag, page_index, page_size)
    if code != 1:
        return jsonify(stat=0, **error), HTTPStatus.BAD_REQUEST
    return jsonify(stat=1, data=result), HTTPStatus.OK


@api.route('/merchants_tags/search')
@limiter.limit("50 per second")
@sign_auth
def merchants_tags_search():
    """企业商机指标搜索"""
    keyword = request.args.get('matchKeyword')
    keyword_type = request.args.get('keywordType', default='name')

    code, error, result, req_info = logic_merchants_tags_search(keyword, keyword_type)
    if code != 1:
        return jsonify(stat=0, **error), HTTPStatus.BAD_REQUEST
    return jsonify(stat=1, data=result, reqInfo=req_info), HTTPStatus.OK


@api.route('/micro_enterprise')
@limiter.limit("50 per second")
@sign_auth
def micro_enterprise():
    """小微企业"""
    keyword = request.args.get('matchKeyword')
    keyword_type = request.args.get('keywordType', default='name')

    code, error, result, req_info = logic_micro_enterprise(keyword, keyword_type)
    if code != 1:
        return jsonify(stat=0, **error), HTTPStatus.BAD_REQUEST
    return jsonify(stat=1, data=result, reqInfo=req_info), HTTPStatus.OK
