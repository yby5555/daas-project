from http import HTTPStatus

from flask import Blueprint, request

from apps.extensions.flask import jsonify
from apps.logic.api_limit import limiter
from apps.logic.industrial_merchants.potential_relocation import logic_potential_relocation_pagination, \
    logic_potential_relocation_search
from apps.logic.permission import sign_auth

api = Blueprint('potential_relocation', __name__, url_prefix='/potential_relocation')


@api.route('')
@limiter.limit("50 per second")
@sign_auth
def potential_relocation():
    """潜在搬迁查询"""
    province = request.args.get('province')
    city = request.args.get('city')
    district = request.args.get('district')
    expand_type = request.args.get('expandType')
    page_index = request.args.get('pageIndex', default=1, type=int)
    page_size = request.args.get('pageSize', default=10, type=int)

    code, error, result = logic_potential_relocation_pagination(
        expand_type, province, city, district, page_index, page_size
    )
    if code != 1:
        return jsonify(stat=0, **error), HTTPStatus.BAD_REQUEST
    return jsonify(stat=1, data=result), HTTPStatus.OK


@api.route('/search')
@limiter.limit("50 per second")
@sign_auth
def potential_relocation_search():
    """潜在搬迁企业搜索"""
    keyword = request.args.get('matchKeyword')
    keyword_type = request.args.get('keywordType', default='name')

    code, error, result, req_info = logic_potential_relocation_search(keyword, keyword_type)
    if code != 1:
        return jsonify(stat=0, **error), HTTPStatus.BAD_REQUEST
    return jsonify(stat=1, data=result, reqInfo=req_info), HTTPStatus.OK

