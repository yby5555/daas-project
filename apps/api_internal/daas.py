"""
Daas相关接口
"""
from http import HTTPStatus
from flask import request

from . import api, ROLE_ERROR
from ..extensions import logger
from ..extensions.flask import jsonify
from ..logic.api_limit import limiter
from ..logic.permission import sign_auth
from ..logic.demo import get_demo_result
from ..logic.daas import logic_search_stock_report


class Error:
    UNKNOWN_ERROR = {
        "err": ROLE_ERROR + 1,
        "msg": "未知错误"
    }
    PARAMS_ERROR = {
        "err": ROLE_ERROR + 2,
        "msg": "参数有误"
    }
    GET_DATA_FAIL = {
        "err": ROLE_ERROR + 3,
        "msg": "获取数据失败"
    }


@limiter.limit("5 per day")
@api.route('daas/demo', methods=['GET'])
@sign_auth
def api_update_organization():
    """
    ## daas demo接口

        GET `/internal_api/data/demo`

    Params:
    * `key`

    Returns:
    * `value`

    ---
    """

    key = request.args.get('key', default='demo')
    result = get_demo_result(key)
    return jsonify(stat=1, value=result), HTTPStatus.OK


@api.route('daas/search_stock_report', methods=['GET'])
@sign_auth
def search_stock_report():
    """
    ## 搜索上市公司财报内部接口（仅供南威使用）

        GET `/internal_api/daas/search_stock_report`

    Params:
    * `matchKeyword`
    * `keywordType`

    Returns:
    * `value`

    ---
    """

    keyword = request.args.get('matchKeyword')
    keyword_type = request.args.get('keywordType', default='name')
    code, fail_type, result = logic_search_stock_report(keyword, keyword_type)
    if code != 1:
        if fail_type == 2:
            return jsonify(stat=0, **Error.PARAMS_ERROR), HTTPStatus.BAD_REQUEST
        elif fail_type == 3:
            return jsonify(stat=0, **Error.GET_DATA_FAIL), HTTPStatus.BAD_REQUEST
        else:
            return jsonify(stat=0, **Error.UNKNOWN_ERROR), HTTPStatus.BAD_REQUEST
    return jsonify(stat=1, data=result), HTTPStatus.OK
