#!/usr/bin/env python
# -*- coding:utf-8 -*-
"""
    recruiting.py
    ~~~~~~~~~~~~~~~~~~~~~~~
    

    
    :author: MartinFang
    :copyright: (c) 2025, Tungee
    :date created: 2025-06-16, 15:01:21
    :python version: 3.7
"""

from http import HTTPStatus
from flask import Blueprint, request

from apps.api_internal import Error
from apps.extensions import logger
from apps.logic.api_limit import limiter
from apps.extensions.flask import jsonify
from apps.logic.permission import sign_auth
from apps.logic.enterprise.recruiting import (
    logic_enterprise_recruiting_advance_search,
    logic_recruiting_advance_search,
    logic_recruiting_detail
)

api = Blueprint('recruiting', __name__, url_prefix='/recruiting')


@limiter.limit("50 per second")
@api.route('/enterprise_recruiting_advance_search', methods=['POST'])
@sign_auth
def enterprise_recruiting_advance_search():
    """
    ## 企业招聘高筛

        POST `/internal_api/daas/enterprise/recruiting/enterprise_recruiting_advance_search`

    Params:
    * `matchKeyword`
    * `keywordType`
    * `recruitingName`
    * `recruitingDesc`
    * `recSourceIn`
    * `recSourceNin`
    * `recruitingEducation`
    * `recruitingType`
    * `recruitingCountMin`
    * `recruitingCountMax`
    * `workingSalaryMin`
    * `workingSalaryMax`
    * `workingSeniorityMin`
    * `workingSeniorityMax`
    * `recPubTimeStart`
    * `recPubTimeEnd`
    * `recruitingDistrict`
    * `workingAddress`
    * `pageIndex`
    * `pageSize`

    Returns:
    * `value`

    ---
    """
    keyword_type = request.form.get('keywordType', 'name', type=str)
    match_keyword = request.form.get('matchKeyword', None, type=str)
    page_index = request.form.get('pageIndex', 1, type=int)
    page_size = request.form.get('pageSize', 10, type=int)
    conf = {
        keyword_type: match_keyword,
        'recruitingName': request.form.get("recruitingName", None, type=str),
        'recruitingDesc': request.form.get("recruitingDesc", None, type=str),
        'recSourceIn': request.form.get("recSourceIn", None, type=str),
        'recSourceNin': request.form.get("recSourceNin", None, type=str),
        'recruitingEducation': request.form.get("recruitingEducation", None, type=str),
        'recruitingType': request.form.get("recruitingType", None, type=str),
        'recruitingCountMin': request.form.get("recruitingCountMin", None, type=int),
        'recruitingCountMax': request.form.get("recruitingCountMax", None, type=int),
        'workingSalaryMin': request.form.get("workingSalaryMin", None, type=int),
        'workingSalaryMax': request.form.get("workingSalaryMax", None, type=int),
        'workingSeniorityMin': request.form.get("workingSeniorityMin", None, type=int),
        'workingSeniorityMax': request.form.get("workingSeniorityMax", None, type=int),
        'recPubTimeStart': request.form.get("recPubTimeStart", None, type=str),
        'recPubTimeEnd': request.form.get("recPubTimeEnd", None, type=str),
        'recruitingDistrict': request.form.get("recruitingDistrict", None, type=str),
        'workingAddress': request.form.get("workingAddress", None, type=str),
    }
    code, error, result, req_info = logic_enterprise_recruiting_advance_search(conf, keyword_type, match_keyword, page_index, page_size)
    if code != 1:
        return jsonify(stat=0, **error), HTTPStatus.BAD_REQUEST
    return jsonify(stat=1, data=result, reqInfo=req_info), HTTPStatus.OK


@limiter.limit("10 per second")
@api.route('/recruiting_advance_search', methods=['POST'])
@sign_auth
def recruiting_advance_search():
    """
    ## 招聘高筛

        POST `/internal_api/daas/enterprise/recruiting/recruiting_advance_search`

    Params:
    * `matchKeyword`
    * `keywordType`
    * `name`
    * `recruitingEducation`
    * `recruitingType`
    * `recruitingCountMin`
    * `recruitingCountMax`
    * `workingSalaryMin`
    * `workingSalaryMax`
    * `workingSeniorityMin`
    * `workingSeniorityMax`
    * `recPubTimeStart`
    * `recPubTimeEnd`
    * `pageIndex`
    * `pageSize`

    Returns:
    * `value`

    ---
    """
    keyword_type = request.form.get('keywordType', None, type=str)
    match_keyword = request.form.get('matchKeyword', None, type=str)
    page_index = request.form.get('pageIndex', 1, type=int)
    page_size = request.form.get('pageSize', 10, type=int)
    conf = {
        'nameShort': request.form.get("nameShort", None, type=str),
        'recruitingEducation': request.form.get("recruitingEducation", None, type=str),
        'recruitingType': request.form.get("recruitingType", None, type=str),
        'recruitingCountMin': request.form.get("recruitingCountMin", None, type=int),
        'recruitingCountMax': request.form.get("recruitingCountMax", None, type=int),
        'workingSalaryMin': request.form.get("workingSalaryMin", None, type=int),
        'workingSalaryMax': request.form.get("workingSalaryMax", None, type=int),
        'workingSeniorityMin': request.form.get("workingSeniorityMin", None, type=int),
        'workingSeniorityMax': request.form.get("workingSeniorityMax", None, type=int),
        'recPubTimeStart': request.form.get("recPubTimeStart", None, type=str),
        'recPubTimeEnd': request.form.get("recPubTimeEnd", None, type=str),
    }
    code, error, result = logic_recruiting_advance_search(conf, keyword_type, match_keyword, page_index, page_size)
    if code != 1:
        return jsonify(stat=0, **error), HTTPStatus.BAD_REQUEST
    return jsonify(stat=1, data=result), HTTPStatus.OK


@limiter.limit("100 per second")
@api.route('/recruiting_detail', methods=['GET'])
@sign_auth
def recruiting_detail():
    """
    ## 招聘详情

        GET `/internal_api/daas/enterprise/recruiting/recruiting_detail`

    Params:
    * `_id`

    Returns:
    * `value`

    ---
    """
    _id = request.args.get('_id', None, type=str)
    code, error, result, req_info = logic_recruiting_detail(_id)
    if code != 1:
        return jsonify(stat=0, **error), HTTPStatus.BAD_REQUEST
    return jsonify(stat=1, data=result, reqInfo=req_info), HTTPStatus.OK
