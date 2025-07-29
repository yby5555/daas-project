#!/usr/bin/env python
# -*- coding:utf-8 -*-
"""
    ip.py
    ~~~~~~~~~~~~~~~~~~~~~~~
    Description of this file
    
    :author: yatming
    :copyright: (c) 2025, Tungee
    :date created: 2025/7/18
    :python version: 3.6

"""

from http import HTTPStatus

from flask import Blueprint, request

from apps.api_internal import Error
from apps.extensions.flask import jsonify
from apps.logic.api_limit import limiter

from apps.logic.permission import sign_auth
from apps.logic.website.website_detail import logic_get_website_ip_list, logic_get_ip_stat_result

api = Blueprint('ip-api', __name__, url_prefix='/ip')


# full_url_prefix: /internal_api/daas/website/ip


@api.route("/info", methods=["GET"])
@sign_auth
@limiter.limit('10/second')
def get_website_ip_info():
    """
    ## IP信息详情

        GET `/internal_api/daas/website/ip/info`

    Params:
    * `_id` (str)


    """
    params = request.args.to_dict()

    _id = params.get("_id")
    ip_region_type = params.get("ipRegionType")
    ip_region = params.get("ipRegion")
    ip_cloud_service_label = params.get("ipCloudServiceLabel")
    ip_cloud_service_type = params.get("ipCloudServiceType")
    page_index = params.get("pageIndex", "0")
    page_size = params.get("pageSize", "10")
    try:
        page_index = int(page_index)
        page_size = int(page_size)
    except:
        return jsonify(stat=0, **Error.PARAMS_ERROR), HTTPStatus.BAD_REQUEST
    code, error, result = logic_get_website_ip_list(_id, ip_region_type, ip_region, ip_cloud_service_label,
                                                    ip_cloud_service_type, page_index, page_size)

    if code != 1:
        return jsonify(stat=0, **error), HTTPStatus.BAD_REQUEST
    return jsonify(stat=1, data=result), HTTPStatus.OK


@api.route('/distribution', methods=["GET"])
@sign_auth
@limiter.limit('10/second')
def get_website_ip_distribution():
    """
    ## IP分布信息

        GET `/internal_api/daas/website/ip/distribution`

    Params:
    * `_id`
    """
    _id = request.args.get("_id")
    code, error, result = logic_get_ip_stat_result(_id)

    if code != 1:
        return jsonify(stat=0, **error), HTTPStatus.BAD_REQUEST
    return jsonify(stat=1, data=result), HTTPStatus.OK
