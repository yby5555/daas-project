#!/usr/bin/env python
# -*- coding:utf-8 -*-
"""
    application.py
    ~~~~~~~~~~~~~~~~~~~~~~~
    Description of this file
    
    :author: yatming
    :copyright: (c) 2025, Tungee
    :date created: 2025/7/9
    :python version: 3.6

"""
from apps.model.base import Base
from apps.configs import cluster_configs
from apps.datasource.es import Connector, es_client


class Application(Base):
    """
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

    COL_NAME = 'daas_app'
    index = cluster_configs.get("es.application_index")

    es_connector = Connector(es_client, index)

    class Field(object):
        _id = "_id"
        appSoftImageLinks = 'appSoftImageLinks'
        appStatus = 'appStatus'
        appIcon = 'appIcon'
        appRankings = 'appRankings'
        appUrl = 'appUrl'
        nameId = 'nameId'
        name = 'name'
        homepage = 'homepage'
        socialCreditCode = 'socialCreditCode'
        legalRepresentative = 'legalRepresentative'
        foundTime = 'foundTime'
        addressValue = 'addressValue'
        appSize = 'appSize'
        appRate = 'appRate'
        appRateCount = 'appRateCount'
        appClass = 'appClass'
        appUpgradeTime = 'appUpgradeTime'
        appDownload = 'appDownload'
        appDownloadCount = 'appDownloadCount'
        appDesc = 'appDesc'
        appBrief = 'appBrief'
        appPublishRegion = 'appPublishRegion'
        appOS = 'appOS'
        appCopyright = 'appCopyright'
        appPublishTime = 'appPublishTime'
        appVersionHistory = 'appVersionHistory'
        appRecommendCount = 'appRecommendCount'
        appName = 'appName'
        address = 'address'
        appSlogan = 'appSlogan'
