"""
Daas相关接口
"""
from http import HTTPStatus
from flask import request

from . import api
from ..logic.permission import sign_auth
from ..logic.demo import get_demo_result
from ..extensions.flask import jsonify
from ..logic.api_limit import limiter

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
