from http import HTTPStatus

from flask import Blueprint, request

from apps.extensions.flask import jsonify
from apps.logic.api_limit import limiter
from apps.logic.industrial_merchants.enterprise_events import logic_enterprise_query, logic_event_query
from apps.logic.permission import sign_auth

api  = Blueprint('enterprise_events', __name__, url_prefix='/enterprise_events')


@api.route('/enterprise_query')
@limiter.limit("50 per second")
@sign_auth
def enterprise_query():
    """
    企业查询接口
    Returns:

    """
    match_keyword = request.args.get('matchKeyword')
    keyword_type = request.args.get('keywordType', default='name')
    event_type = request.args.get('eventType')

    code, error, result, req_info = logic_enterprise_query(match_keyword, keyword_type, event_type)
    if code != 1:
        return jsonify(stat=0, **error), HTTPStatus.BAD_REQUEST
    return jsonify(stat=1, data=result, reqInfo=req_info), HTTPStatus.OK


@api.route('/event_query')
@limiter.limit("50 per second")
@sign_auth
def event_query():
    """
    事件查询接口
    Returns:

    """
    event_type = request.args.get('eventType')
    event_date_start = request.args.get('eventDateStart')
    event_date_end = request.args.get('eventDateEnd')
    page_index = request.args.get('pageIndex', default=1, type=int)
    page_size = request.args.get('pageSize', default=10, type=int)

    code, error, result, req_info = logic_event_query(event_type, event_date_start, event_date_end, page_index, page_size)
    if code != 1:
        return jsonify(stat=0, **error), HTTPStatus.BAD_REQUEST
    return jsonify(stat=1, data=result, reqInfo=req_info), HTTPStatus.OK
