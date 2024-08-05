"""
Daas相关接口
"""
from http import HTTPStatus
from flask import request

from . import api
from ..logic.permission import sign_auth
from ..logic.demo import get_demo_result
from ..extensions.flask import jsonify


@api.route('daas/test', methods=['GET'])
@sign_auth
def api_update_organization():
    """
    ## daas demo接口

        GET `/internal_api/data/test`

    Params:
    * `key`

    Returns:
    * `value`

    ---
    """
    key = request.args.get('key', default='test')
    result = get_demo_result(key)
    return jsonify(stat=1, value=result), HTTPStatus.OK
