from http import HTTPStatus

from flask import Blueprint, request

from apps.extensions.flask import jsonify
from apps.logic.api_limit import limiter
from apps.logic.industrial_merchants.high_potential import logic_high_potential_group_pagination, \
    logic_high_potential_group_search
from apps.logic.permission import sign_auth

api = Blueprint('high_potential', __name__, url_prefix='/high_potential')


@api.route('/<potential_tag>')
@limiter.limit("50 per second")
@sign_auth
def high_potential_group(potential_tag):
    """高潜客群查询"""
    province = request.args.get('province')
    city = request.args.get('city')
    district = request.args.get('district')
    page_index = request.args.get('pageIndex', default=1, type=int)
    page_size = request.args.get('pageSize', default=10, type=int)

    code, error, result = logic_high_potential_group_pagination(
        potential_tag, province, city, district, page_index, page_size
    )
    if code != 1:
        return jsonify(stat=0, **error), HTTPStatus.BAD_REQUEST
    return jsonify(stat=1, data=result), HTTPStatus.OK


@api.route('/search')
@limiter.limit("50 per second")
@sign_auth
def high_potential_group_search():
    """高潜客群企业搜索"""
    keyword = request.args.get('matchKeyword')
    keyword_type = request.args.get('keywordType', default='name')

    code, error, result, req_info = logic_high_potential_group_search(keyword, keyword_type)
    if code != 1:
        return jsonify(stat=0, **error), HTTPStatus.BAD_REQUEST
    return jsonify(stat=1, data=result, reqInfo=req_info), HTTPStatus.OK

