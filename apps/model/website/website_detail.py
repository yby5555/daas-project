#!/usr/bin/env python
# -*- coding:utf-8 -*-
"""
    website_detail.py
    ~~~~~~~~~~~~~~~~~~~~~~~
    Description of this file
    
    :author: yatming
    :copyright: (c) 2025, Tungee
    :date created: 2025/7/23
    :python version: 3.6

"""
from apps.model.base import Base
from apps.configs import cluster_configs
from apps.datasource.es import Connector, es_client


class WebsiteDetail(Base):
    """
    """

    COL_NAME = 'daas_website'
    index = cluster_configs.get("es.website_index")

    es_connector = Connector(es_client, index)

    class Field(object):
        _id = "_id"
        nameId = 'nameId'
        siteName = 'siteName'
        domain = 'domain'
        siteIcon = 'siteIcon'
        siteIconLink = 'siteIconLink'
        siteDesc = 'siteDesc'
        siteSeoFlow = 'siteSeoFlow'
        siteSeoFlowScale = 'siteSeoFlowScale'
        isMainDomain = 'isMainDomain'
        mainDomainId = 'mainDomainId'
        sitePublishDate = 'sitePublishDate'
        subSiteNumber = 'subSiteNumber'
        lastTraffic = 'lastTraffic'
        sdIpList = 'sdIpList'
        cdnNumber = 'cdnNumber'
        cdnList = 'cdnList'
        sdCnames = 'sdCnames'
        mainDomain = 'mainDomain'
        mainDomainIcon = 'mainDomainIcon'
        isAccessible = 'isAccessible'
        filingAuditTime = 'filingAuditTime'
        websiteRecord = 'websiteRecord'
        filingEntity = 'filingEntity'
        icpEntityRecord = 'icpEntityRecord'
