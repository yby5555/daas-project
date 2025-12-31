# -*- coding: utf-8 -*-
"""
    enterprise_search.py
    ~~~~~~~
    
    
    
    :author: YangYongKeng
    :copyright: (c) 2025, Tungee
    :date created: 2025-12-20
    :python version: 3.8
"""

from http import HTTPStatus
from flask import Blueprint, request

from apps.api_internal import Error
from apps.constants.common import ES_MAX_PAGE_SIZE
from apps.extensions import logger
from apps.logic.api_limit import limiter
from apps.extensions.flask import jsonify
from apps.logic.enterprise_search.advance_search import logic_advance_search
from apps.logic.permission import sign_auth


api = Blueprint('advance_search', __name__)


@api.route('/advance_search', methods=["POST"])
@sign_auth
@limiter.limit("50 per second")
def advance_search():
    """高级筛选语法查询接口

    POST `/internal_api/daas/enterprise_search/advance_search`

    Params:
    * `start` (int) - 起始位置
    * `end` (int) - 截止位置
    * `filter` (str) - 筛选条件
    * `fields` (str) - 返回字段

    """
    start = request.form.get('start', type=int, default=0)
    end = request.form.get('end', type=int, default=10)
    filter_condition = request.form.get('filter')
    fields = request.form.get('fields', default='[]')

    code, error, result, req_info = logic_advance_search(filter_condition, fields, start, end)

    if code != 1:
        return jsonify(stat=0, **error), HTTPStatus.BAD_REQUEST
    return jsonify(stat=1, data=result, reqInof=req_info), HTTPStatus.OK
