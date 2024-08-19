"""
Daas相关接口
"""
from http import HTTPStatus
from flask import request

from . import api
from ..extensions import logger
from ..extensions.flask import jsonify
from ..logic.api_limit import limiter
from ..logic.permission import sign_auth
from ..logic.demo import get_demo_result
from ..logic.daas import logic_search_stock_report

from ..constants.error_code import DAAS_ERROR


class Error:
    UNKNOWN_ERROR = {
        "err": DAAS_ERROR + 1,
        "msg": "未知错误"
    }
    PARAMS_ERROR = {
        "err": DAAS_ERROR + 2,
        "msg": "参数有误"
    }
    GET_DATA_FAIL = {
        "err": DAAS_ERROR + 3,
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


@api.route('daas/search_stock_report', methods=['POST'])
@sign_auth
def search_stock_report():
    """
    ## 搜索上市公司财报内部接口

        GET `/internal_api/daas/search_stock_report`

    Params:
    * `keyword`
    * `keywordType`

    Returns:
    * `value`

    ---
    """

    keyword = request.form.get('keyword')
    keyword_type = request.form.get('keywordType', default='name')
    result = {
        'a': 11111111
    }
    # code, fail_type, result = logic_search_stock_report(keyword, keyword_type)
    # if code != 1:
    #     if fail_type == 2:
    #         return jsonify(stat=0, **Error.PARAMS_ERROR), HTTPStatus.BAD_REQUEST
    #     elif fail_type == 3:
    #         return jsonify(stat=0, **Error.GET_DATA_FAIL), HTTPStatus.BAD_REQUEST
    #     else:
    #         return jsonify(stat=0, **Error.UNKNOWN_ERROR), HTTPStatus.BAD_REQUEST
    return jsonify(stat=1, value=result), HTTPStatus.OK
