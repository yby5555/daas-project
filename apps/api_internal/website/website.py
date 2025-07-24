#!/usr/bin/env python
# -*- coding:utf-8 -*-
"""
    website.py
    ~~~~~~~~~~~~~~~~~~~~~~~
    Description of this file
    
    :author: yatming
    :copyright: (c) 2025, Tungee
    :date created: 2025/7/18
    :python version: 3.6

"""
from http import HTTPStatus

from flask import Blueprint, request

from apps.extensions.flask import jsonify
from apps.logic.api_limit import limiter

from apps.logic.permission import sign_auth
from apps.logic.website.website_detail import (
    logic_get_website_detail,
    logic_get_website_overview,
    logic_get_website_cname_list,
    logic_search_website
)

api = Blueprint('website-api', __name__, url_prefix='/site')


# full_url_prefix: /internal_api/daas/website/site

@api.route('/cname', methods=['GET'])
@sign_auth
@limiter.limit('10/second')
def get_website_cname():
    """
    ## cname信息

        GET `/internal_api/daas/website/site/cname`

    Params:
    * `_id`
    * `isSubDomain`
    """

    params = request.args.to_dict()
    _id = params.get("_id")
    is_sub_domain = params.get("isSubDomain")
    if is_sub_domain is not None:
        is_sub_domain = int(is_sub_domain)
    code, error, data = logic_get_website_cname_list(_id, is_sub_domain)

    if code != 1:
        return jsonify(stat=0, **error), HTTPStatus.BAD_REQUEST
    return jsonify(stat=1, data=data), HTTPStatus.OK


@api.route('/overview', methods=["GET"])
@sign_auth
@limiter.limit('50/second')
def get_website_overview():
    """
    ## 网站概况

        GET `/internal_api/daas/website/site/overview`

    Params:
    * `_id`
    """
    _id = request.args.get("_id")
    code, error, data = logic_get_website_overview(_id)
    if code != 1:
        return jsonify(stat=0, **error), HTTPStatus.BAD_REQUEST
    return jsonify(stat=1, data=data), HTTPStatus.OK


@api.route('/detail', methods=["GET"])
@sign_auth
@limiter.limit('50/second')
def get_website_detail():
    """
    ## 网站详情

        GET `/internal_api/daas/website/site/detail`

    Params:
    * `_id`
    """

    _id = request.args.get("_id")
    code, error, data = logic_get_website_detail(_id)
    if code != 1:
        return jsonify(stat=0, **error), HTTPStatus.BAD_REQUEST
    return jsonify(stat=1, data=data), HTTPStatus.OK


@api.route('/search', methods=["POST"])
@sign_auth
@limiter.limit('10/second')
def get_website_search_list():
    """
    ## 网站搜索

        POST `/internal_api/daas/website/site/search`

    Params:
    * `_id`
    """
    params = request.form.to_dict()
    code, error, data = logic_search_website(params)
    if code != 1:
        return jsonify(stat=0, **error), HTTPStatus.BAD_REQUEST
    return jsonify(stat=1, data=data), HTTPStatus.OK

