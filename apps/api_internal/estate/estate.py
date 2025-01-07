#!/usr/bin/env python
# -*- coding:utf-8 -*-
"""
    estate.py
    ~~~~~~~~~~~~~~~~~~~~~~~
    

    
    :author: MartinFang
    :copyright: (c) 2024, Tungee
    :date created: 2024-12-30, 15:27:29
    :python version: 3.7
"""

from http import HTTPStatus
from flask import Blueprint, request

from apps.api_internal import Error
from apps.extensions import logger
from apps.logic.api_limit import limiter
from apps.extensions.flask import jsonify
from apps.logic.permission import sign_auth
from apps.logic.estate.estate import (
    logic_estate_search,
)

api = Blueprint('estate', __name__, url_prefix='/estate')


@limiter.limit("50 per second")
@api.route('/estate_search', methods=['GET'])
@sign_auth
def estate_search():
    """
    ## 楼盘检索

        GET `/internal_api/daas/estate/estate/estate_search`

    Params:
    * `matchKeyword`
    * `address`
    * `estatePropertyType`
    * `pageIndex`
    * `pageSize`

    Returns:
    * `value`

    ---
    """
    keyword = request.args.get('matchKeyword')
    address = request.args.get('address')
    property_type = request.args.get('estatePropertyType')
    page_index = request.args.get('pageIndex', default=1, type=int)
    page_size = request.args.get('pageSize', default=10, type=int)
    code, error, result = logic_estate_search(keyword, address, property_type, page_index, page_size)
    if code != 1:
        return jsonify(stat=0, **error), HTTPStatus.BAD_REQUEST
    return jsonify(stat=1, data=result), HTTPStatus.OK
