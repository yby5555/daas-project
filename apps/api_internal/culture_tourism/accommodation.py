# -*- coding: utf-8 -*-
"""
    accommodation.py
    ~~~~~~~
    
    
    
    :author: YangYongKeng
    :copyright: (c) 2025, Tungee
    :date created: 2025-09-11
    :python version: 3.8
"""
from http import HTTPStatus

from flask import Blueprint
from flask import request

from apps.extensions.flask import jsonify
from apps.logic.api_limit import limiter
from apps.logic.culture_tourism.accommodation import logic_accommodation_search
from apps.logic.permission import sign_auth
from apps.utils.common import validate_pagination_params

api = Blueprint('accommodation', __name__, url_prefix='/accommodation')


@api.route('/search', methods=["POST"])
@validate_pagination_params
@sign_auth
@limiter.limit("50 per second")
def accommodation_search():
    """
    餐饮民宿查询
    """
    code, error, result, req_info = logic_accommodation_search(request.form)

    if code != 1:
        return jsonify(stat=0, **error), HTTPStatus.BAD_REQUEST
    return jsonify(stat=1, data=result), HTTPStatus.OK
