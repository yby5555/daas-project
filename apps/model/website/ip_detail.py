#!/usr/bin/env python
# -*- coding:utf-8 -*-
"""
    ip_detail.py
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


class IpDetail(Base):
    """
    """

    COL_NAME = 'daas_ip'

    class Field(object):
        _id = "_id"
        domain = 'domain'
        domainType = 'domainType'
        isAccessible = 'isAccessible'
        sdIpList = 'sdIpList'
        lastTraffic = 'lastTraffic'
        websiteRecord = 'websiteRecord'
        siteIcon = 'siteIcon'
        siteName = 'siteName'
        ipRegion = 'ipRegion'
        ipCloudService = 'ipCloudService'
        ipCloudServiceLabel = 'ipCloudServiceLabel'
        ipCloudServiceType = 'ipCloudServiceType'
        firstCooperationDate = 'firstCooperationDate'
        lastCooperationDate = 'lastCooperationDate'
        isNowCooperating = 'isNowCooperating'
        ipLngAndLat = 'ipLngAndLat'
        ipCityCode = 'ipCityCode'
        ipIspCode = 'ipIspCode'
