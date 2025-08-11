from http import HTTPStatus
from flask import Blueprint, request

from apps.logic.api_limit import limiter
from apps.logic.industrial_merchants.research_report import logic_research_report_search, logic_research_report_details
from apps.logic.permission import sign_auth
from apps.extensions.flask import jsonify


api = Blueprint('research_report', __name__, url_prefix='/research_report')


@api.route('/search', methods=["POST"])
@limiter.limit("50 per second")
@sign_auth
def research_report_search():
    """
    研究报告列表页查询
    """
    page_index = request.form.get('pageIndex', default=1, type=int)
    page_size = request.form.get('pageSize', default=10, type=int)

    query_field = {
        'rpKeyword': request.form.get('rpKeyword', default=''),
        'rpOrgName': request.form.get('rpOrgName', default=''),
        'rpCalIndustryList': request.form.get('rpCalIndustryList', default=''),
        'rpType': request.form.get('rpType', default=''),
        'rpPublishDate': (
            request.form.get('rpPublishDateStart', default=""),
            request.form.get('rpPublishDateEnd', default=""),
        ),
    }
    
    code, error, result = logic_research_report_search(query_field, page_index, page_size)

    if code != 1:
        return jsonify(stat=0, **error), HTTPStatus.BAD_REQUEST
    return jsonify(stat=1, data=result), HTTPStatus.OK


@api.route('/research_report_details/<report_id>')
@limiter.limit("50 per second")
@sign_auth
def research_report_details(report_id):
    """研报详情页
    Args:
        report_id:

    Returns:

    """
    code, error, result, req_info = logic_research_report_details(report_id)
    if code != 1:
        return jsonify(stat=0, **error), HTTPStatus.BAD_REQUEST
    return jsonify(stat=1, data=result, reqInfo=req_info), HTTPStatus.OK
