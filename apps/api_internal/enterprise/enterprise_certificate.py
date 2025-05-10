#!/usr/bin/env python
# -*- coding:utf-8 -*-
"""
    enterprise_certificate.py
    ~~~~~~~~~~~~~~~~~~~~~~~
    

    
    :author: MartinFang
    :copyright: (c) 2025, Tungee
    :date created: 2025-04-24, 22:39:13
    :python version: 3.7
"""

from http import HTTPStatus
from flask import Blueprint, request

from apps.api_internal import Error
from apps.extensions import logger
from apps.logic.api_limit import limiter
from apps.extensions.flask import jsonify
from apps.logic.permission import sign_auth
from apps.logic.enterprise.enterprise_certificate import (
    logic_enterprise_certificate_detail,
    logic_enterprise_certificate_advance_search
)

api = Blueprint('enterprise_certificate', __name__, url_prefix='/enterprise_certificate')


@limiter.limit("10 per second")
@api.route('/enterprise_certificate_advance_search', methods=['POST'])
@sign_auth
def enterprise_certificate_advance_search():
    """
    ## 企业证书详情

        GET `/internal_api/daas/enterprise/enterprise_certificate/enterprise_certificate_advance_search`

    Params:
    * `certType`
    * `certId`
    * `certAuthority`
    * `name`
    * `address`
    * `certPublishTimeStart`
    * `certPublishTimeEnd`
    * `certExpireTimeStart`
    * `certExpireTimeEnd`
    * `pageIndex`
    * `pageSize`

    Returns:
    * `value`

    ---
    """
    page_index = request.form.get('pageIndex', 1, type=int)
    page_size = request.form.get('pageSize', 10, type=int)
    conf = {
        'match_keyword': request.form.get("matchKeyword", None, type=str),
        'cert_type': request.form.get("certType", None, type=str),
        'cert_status': request.form.get("certStatus", None, type=str),
        'cert_id': request.form.get("certId", None, type=str),
        'cert_authority': request.form.get("certAuthority", None, type=str),
        'name': request.form.get("name", None, type=str),
        'address': request.form.get("address", None, type=str),
        'cert_publish_time_start': request.form.get("certPublishTimeStart", None, type=str),
        'cert_publish_time_end': request.form.get("certPublishTimeEnd", None, type=str),
        'cert_expire_time_start': request.form.get("certExpireTimeStart", None, type=str),
        'cert_expire_time_end': request.form.get("certExpireTimeEnd", None, type=str),
    }
    code, error, result = logic_enterprise_certificate_advance_search(conf, page_index, page_size)
    if code != 1:
        return jsonify(stat=0, **error), HTTPStatus.BAD_REQUEST
    return jsonify(stat=1, data=result), HTTPStatus.OK


@limiter.limit("50 per second")
@api.route('/enterprise_certificate_detail', methods=['GET'])
@sign_auth
def enterprise_certificate_detail():
    """
    ## 企业证书详情

        GET `/internal_api/daas/enterprise/enterprise_certificate/enterprise_certificate_detail`

    Params:
    * `certId`

    Returns:
    * `value`

    ---
    """
    cert_id = request.args.get('certId')
    code, error, result = logic_enterprise_certificate_detail(cert_id)
    if code != 1:
        return jsonify(stat=0, **error), HTTPStatus.BAD_REQUEST
    return jsonify(stat=1, data=result), HTTPStatus.OK