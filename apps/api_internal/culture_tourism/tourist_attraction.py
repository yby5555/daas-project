# -*- coding: utf-8 -*-
"""
    tourist_attraction.py
    ~~~~~~~
    
    
    
    :author: YangYongKeng
    :copyright: (c) 2025, Tungee
    :date created: 2025-09-11
    :python version: 3.8
"""
from http import HTTPStatus

from flask import Blueprint, request

from apps.extensions.flask import jsonify
from apps.logic.api_limit import limiter
from apps.logic.culture_tourism.tourist_attraction import logic_tourist_attraction_search, \
    logic_tourist_attraction_details
from apps.logic.permission import sign_auth
from apps.utils.common import validate_pagination_params

api = Blueprint('culture_tourism', __name__, url_prefix='/culture_tourism')


@api.route('/tourist_attraction/search', methods=["POST"])
@validate_pagination_params
@sign_auth
@limiter.limit("50 per second")
def tourist_attraction_search():
    """
    景区查询
    """
    code, error, result, req_info = logic_tourist_attraction_search(request.form)

    if code != 1:
        return jsonify(stat=0, **error), HTTPStatus.BAD_REQUEST
    return jsonify(stat=1, data=result), HTTPStatus.OK


@api.route('/tourist_attraction/<attraction_id>')
@sign_auth
@limiter.limit("50 per second")
def tourist_attraction_details(attraction_id):
    """
    景区详情
    Returns:
    """
    code, error, result, req_info = logic_tourist_attraction_details(attraction_id)

    if code != 1:
        return jsonify(stat=0, **error), HTTPStatus.BAD_REQUEST
    return jsonify(stat=1, data=result), HTTPStatus.OK