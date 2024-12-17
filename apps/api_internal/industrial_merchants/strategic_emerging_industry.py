from http import HTTPStatus

from flask import Blueprint, request, make_response

from apps.extensions.flask import jsonify
from apps.logic.api_limit import limiter
from apps.logic.industrial_merchants.strategic_emerging_industry import logic_strategic_emerging_industry_search, \
    logic_strategic_emerging_industry_pagination
from apps.logic.permission import sign_auth

api = Blueprint('strategic_emerging_industry', __name__, url_prefix='/strategic_emerging_industry')


@api.route('/search')
@limiter.limit("50 per second")
@sign_auth
def strategic_emerging_industry_search():
    """战略新兴产业企业查询"""
    keyword = request.args.get('matchKeyword')
    keyword_type = request.args.get('keywordType', default='name')

    code, error, result = logic_strategic_emerging_industry_search(keyword, keyword_type)
    if code != 1:
        return jsonify(stat=0, **error), HTTPStatus.BAD_REQUEST
    return jsonify(stat=1, data=result), HTTPStatus.OK


@api.route('')
@limiter.limit("50 per second")
@sign_auth
def strategic_emerging_industry():
    """战略新兴产业领域、一级产业查询"""
    domain = request.args.get('domain')
    first = request.args.get('first')
    page_index = request.args.get('pageIndex', default=1, type=int)
    page_size = request.args.get('pageSize', default=10, type=int)

    code, error, result = logic_strategic_emerging_industry_pagination(domain, first, page_index, page_size)
    if code != 1:
        return jsonify(stat=0, **error), HTTPStatus.BAD_REQUEST
    return jsonify(stat=1, data=result), HTTPStatus.OK
