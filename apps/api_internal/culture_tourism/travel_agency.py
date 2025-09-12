# -*- coding: utf-8 -*-
"""
    travel_agency.py
    ~~~~~~~
    
    
    
    :author: YangYongKeng
    :copyright: (c) 2025, Tungee
    :date created: 2025-09-12
    :python version: 3.8
"""
from http import HTTPStatus

from flask import Blueprint
from flask import request

from apps.extensions.flask import jsonify
from apps.logic.api_limit import limiter
from apps.logic.culture_tourism.travel_agency import logic_travel_agency_search
from apps.logic.permission import sign_auth
from apps.utils.common import validate_pagination_params

api = Blueprint('travel_agency', __name__, url_prefix='/travel_agency')


@api.route('/search', methods=["POST"])
@validate_pagination_params
@sign_auth
@limiter.limit("50 per second")
def travel_agency_search():
    """
    出境游查询
    """
    code, error, result, req_info = logic_travel_agency_search(request.form)

    if code != 1:
        return jsonify(stat=0, **error), HTTPStatus.BAD_REQUEST
    return jsonify(stat=1, data=result), HTTPStatus.OK
