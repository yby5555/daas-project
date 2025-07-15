#!/usr/bin/env python
# -*- coding:utf-8 -*-
"""
    app_data.py
    ~~~~~~~~~~~~~~~~~~~~~~~
    Description of this file
    
    :author: yatming
    :copyright: (c) 2025, Tungee
    :date created: 2025/7/5
    :python version: 3.6

"""
from http import HTTPStatus

from flask import Blueprint, request

from apps.extensions.flask import jsonify
from apps.logic.api_limit import limiter
from apps.logic.enterprise.application import (
    logic_get_application_by_name_id,
    logic_get_application_detail,
    logic_get_application_overview,
    logic_search_application,
)
from apps.logic.permission import sign_auth

api = Blueprint('app-api', __name__, url_prefix='/application')


@api.route('/search', methods=['POST'])
@sign_auth
@limiter.limit("50 per second")
def application_search():
    """
    ## 应用大数据 - 列表查询

        POST `/internal_api/daas/enterprise/application/search`

    Params:
    * `searchKeyword` (str)
    * `keywordType` (str)
        * `appName`
        * `appDesc`
        * `unified` - default
    * `appStatus` (int)
    * `appOS`
    * `appUpgradeTimeStart`
    * `appUpgradeTimeEnd`
    * `appPublishTimeStart`
    * `appPublishTimeEnd`
    * `appDownloadCountMin`
    * `appDownloadCountMax`
    * `appClass`
    * `pageIndex`
    * `pageSize`
    """
    params = request.form.to_dict()
    code, error, result = logic_search_application(params)
    if code != 1:
        return jsonify(stat=0, **error), HTTPStatus.BAD_REQUEST
    return jsonify(stat=1, data=result), HTTPStatus.OK


@api.route('/overview', methods=['GET'])
@sign_auth
@limiter.limit("50 per second")
def get_application_overview_info():
    """
    ## 应用大数据-详情页概览

        GET `/internal_api/daas/enterprise/application/overview`

    Params:
    * `_id` (str)

    Returns:
    * `appName` (string) - 应用名称
    * `appStatus` (int) - 应用状态
    * `appIcon` (string) - 应用图标
    * `appBrief` (string) - 应用简介
    * `appRate` (float) - 应用评分
    * `appRateCount` (int) - 应用评分人数
    * `appClass` (dict) - 应用分类
    * `appSize` (string) - 应用大小
    * `appUpgradeTime` (string) - 最近更新时间
    * `appRankings` (list of dict) - 应用排名
    * `appOS` (string) - 应用系统
    * `appPublishRegion` (list of string) - 发行地区
    * `appUrl` (string) - 应用链接
    """
    app_id = request.args.get("_id")
    code, error, result = logic_get_application_overview(app_id)
    if code != 1:
        return jsonify(stat=0, **error), HTTPStatus.BAD_REQUEST
    return jsonify(stat=1, data=result), HTTPStatus.OK


@api.route('/detail', methods=['GET'])
@sign_auth
@limiter.limit("50 per second")
def get_application_detail():
    """
    ## 应用大数据 - 应用信息

        GET `/internal_api/daas/enterprise/application/detail`

    Params:
    * `_id` (str)

    Returns:
    * `appSoftImageLinks` (list of string) - 应用产品图
    * `nameId` (string) - 企业id
    * `name` (string) - 企业名称
    * `homepage` (string) - 官网
    * `socialCreditCode` (string) - 统一社会信用代码
    * `legalRepresentative` (string) - 法人
    * `foundTime` (string) - 成立日期
    * `addressValue` (string) - 企业地址
    * `appSize` (int) - 应用大小
    * `appRate` (int) - 应用评分
    * `appRateCount` (int) - 应用评分人数
    * `appClass` (dict) - 应用分类
    * `appUpgradeTime` (string) - 最近更新时间
    * `appDownload` (dict) - 累计下载次数
    * `appDesc` (string) - 应用描述
    * `appBrief` (string) - 应用简介
    * `appPublishRegion` (string) - 发行地区
    * `appOS` (string) - 应用系统
    * `appCopyright` (string) - 应用版权
    * `appPublishTime` (string) - 首次上架时间
    * `appVersionHistory` (list of dict) - 应用版本记录
    """
    app_id = request.args.get("_id")
    code, error, data = logic_get_application_detail(app_id)
    if code != 1:
        return jsonify(stat=0, **error), HTTPStatus.BAD_REQUEST
    return jsonify(stat=1, data=data), HTTPStatus.OK


@api.route('/same-manufacturer-apps', methods=['GET'])
@sign_auth
@limiter.limit("50 per second")
def get_application_same_manufacturer_apps():
    """
    ## 应用大数据-同厂商应用

        GET `/internal_api/daas/enterprise/application/same-manufacturer-apps`

    Params:
    * `nameId` (str)

    Returns:
    * `data` (list of dict)
        * `appSoftImageLinks` (list of string) - 应用产品图
        * `nameId` (string) - 企业id
        * `name` (string) - 企业名称
        * `homepage` (string) - 官网
        * `socialCreditCode` (string) - 统一社会信用代码
        * `legalRepresentative` (string) - 法人
        * `foundTime` (string) - 成立日期
        * `addressValue` (string) - 企业地址
        * `appSize` (int) - 应用大小
        * `appRate` (int) - 应用评分
        * `appRateCount` (int) - 应用评分人数
        * `appClass` (dict) - 应用分类
        * `appUpgradeTime` (string) - 最近更新时间
        * `appDownload` (dict) - 累计下载次数
        * `appDesc` (string) - 应用描述
        * `appBrief` (string) - 应用简介
        * `appPublishRegion` (string) - 发行地区
        * `appOS` (string) - 应用系统
        * `appCopyright` (string) - 应用版权
        * `appPublishTime` (string) - 首次上架时间
        * `appVersionHistory` (list of dict) - 应用版本记录

    """
    name_id = request.args.get('nameId')
    code, error, result = logic_get_application_by_name_id(name_id)
    if code != 1:
        return jsonify(stat=0, **error), HTTPStatus.BAD_REQUEST
    return jsonify(stat=1, data=result), HTTPStatus.OK
