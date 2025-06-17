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
)

api = Blueprint('recruiting', __name__, url_prefix='/recruiting')


@limiter.limit("10 per second")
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
        'recruiting_name': request.form.get("recruitingName", None, type=str),
        'recruiting_desc': request.form.get("recruitingDesc", None, type=str),
        'rec_source_in': request.form.get("recSourceIn", None, type=str),
        'rec_source_nin': request.form.get("recSourceNin", None, type=str),
        'recruiting_education': request.form.get("recruitingEducation", None, type=str),
        'recruiting_type': request.form.get("recruitingType", None, type=str),
        'recruiting_count_min': request.form.get("recruitingCountMin", None, type=int),
        'recruiting_count_max': request.form.get("recruitingCountMax", None, type=int),
        'working_salary_min': request.form.get("workingSalaryMin", None, type=int),
        'working_salary_max': request.form.get("workingSalaryMax", None, type=int),
        'working_seniority_min': request.form.get("workingSeniorityMin", None, type=int),
        'working_seniority_max': request.form.get("workingSeniorityMax", None, type=int),
        'rec_pub_time_start': request.form.get("recPubTimeStart", None, type=str),
        'rec_pub_time_end': request.form.get("recPubTimeEnd", None, type=str),
        'recruiting_district': request.form.get("recruitingDistrict", None, type=str),
        'working_address': request.form.get("workingAddress", None, type=str),
    }
    code, error, result, req_info = logic_enterprise_recruiting_advance_search(conf, keyword_type, match_keyword, page_index, page_size)
    if code != 1:
        return jsonify(stat=0, **error), HTTPStatus.BAD_REQUEST
    return jsonify(stat=1, data=result, reqInfo=req_info), HTTPStatus.OK