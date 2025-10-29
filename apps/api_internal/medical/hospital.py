# -*- coding: utf-8 -*-
"""
    hospital.py
    ~~~~~~~
    
    
    
    :author: YangYongKeng
    :copyright: (c) 2025, Tungee
    :date created: 2025-10-28
    :python version: 3.8
"""
from http import HTTPStatus

from flask import Blueprint, request

from apps.extensions.flask import jsonify
from apps.logic.api_limit import limiter
from apps.logic.medical.hospital import logic_hospital_search, logic_hospital_details
from apps.logic.permission import sign_auth
from apps.utils.common import validate_pagination_params

api = Blueprint('hospital', __name__, url_prefix='/hospital')


@api.route('/search', methods=["POST"])
@validate_pagination_params
@sign_auth
@limiter.limit("50 per second")
def hospital_search():
    """
    医院查询
    """
    code, error, result, req_info = logic_hospital_search(request.form)

    if code != 1:
        return jsonify(stat=0, **error), HTTPStatus.BAD_REQUEST
    return jsonify(stat=1, data=result), HTTPStatus.OK


@api.route('/<hospital_id>')
@sign_auth
@limiter.limit("50 per second")
def hospital_details(hospital_id):
    """
    医院详情
    Returns:
    """
    code, error, result, req_info = logic_hospital_details(hospital_id)

    if code != 1:
        return jsonify(stat=0, **error), HTTPStatus.BAD_REQUEST
    return jsonify(stat=1, data=result), HTTPStatus.OK