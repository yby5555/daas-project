# -*- coding: utf-8 -*-
"""
    info.py
    ~~~~~~~
    
    
    
    :author: YangYongKeng
    :copyright: (c) 2025, Tungee
    :date created: 2025-11-11
    :python version: 3.8
"""
from http import HTTPStatus

from flask import Blueprint, request

from apps.constants.common import ES_MAX_PAGE_SIZE
from apps.extensions.flask import jsonify
from apps.logic.api_limit import limiter
from apps.logic.medical.info import logic_medical_info_search, logic_medical_info_details
from apps.logic.permission import sign_auth
from apps.utils.common import validate_pagination_params

api = Blueprint('info', __name__, url_prefix='/info')


@api.route('/search', methods=["POST"])
@validate_pagination_params(max_page_size=ES_MAX_PAGE_SIZE)
@sign_auth
@limiter.limit("50 per second")
def medical_info_search():
    """
    资料查询
    """
    code, error, result, req_info = logic_medical_info_search(request.form)

    if code != 1:
        return jsonify(stat=0, **error), HTTPStatus.BAD_REQUEST
    return jsonify(stat=1, data=result), HTTPStatus.OK


@api.route('/details')
@sign_auth
@limiter.limit("50 per second")
def medical_info_details():
    """
    资料详情
    Returns:
    """
    medical_info_id = request.args.get('medical_info_id')
    medical_info_type = request.args.get('medical_info_type')
    code, error, result, req_info = logic_medical_info_details(medical_info_id, medical_info_type)

    if code != 1:
        return jsonify(stat=0, **error), HTTPStatus.BAD_REQUEST
    return jsonify(stat=1, data=result), HTTPStatus.OK