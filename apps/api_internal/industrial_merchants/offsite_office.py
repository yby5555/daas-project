from http import HTTPStatus

from flask import Blueprint, request

from apps.extensions.flask import jsonify
from apps.logic.api_limit import limiter
from apps.logic.industrial_merchants.offsite_office import logic_offsite_office_group_pagination, \
    logic_offsite_office_group_search
from apps.logic.permission import sign_auth

api = Blueprint('offsite_office', __name__, url_prefix='/offsite_office')


@api.route('')
@limiter.limit("50 per second")
@sign_auth
def offsite_office_group():
    """
    异地办公查询
    Returns:

    """
    selection_type = request.args.get('selectionType', type=int)
    designated_area = request.args.get('designatedArea')
    page_index = request.args.get('pageIndex', default=1, type=int)
    page_size = request.args.get('pageSize', default=10, type=int)

    code, error, result = logic_offsite_office_group_pagination(
        selection_type, designated_area, page_index, page_size
    )
    if code != 1:
        return jsonify(stat=0, **error), HTTPStatus.BAD_REQUEST
    return jsonify(stat=1, data=result), HTTPStatus.OK


@api.route('/search')
@limiter.limit("50 per second")
@sign_auth
def offsite_office_group_search():
    """
    异地办公企业搜索
    Returns:

    """
    keyword = request.args.get('matchKeyword')
    keyword_type = request.args.get('keywordType', default='name')

    code, error, result, req_info = logic_offsite_office_group_search(keyword, keyword_type)
    if code != 1:
        return jsonify(stat=0, **error), HTTPStatus.BAD_REQUEST
    return jsonify(stat=1, data=result, reqInfo=req_info), HTTPStatus.OK

