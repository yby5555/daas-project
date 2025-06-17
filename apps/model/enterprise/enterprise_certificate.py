#!/usr/bin/env python
# -*- coding:utf-8 -*-
"""
    enterprise_certificate.py
    ~~~~~~~~~~~~~~~~~~~~~~~
    

    
    :author: MartinFang
    :copyright: (c) 2025, Tungee
    :date created: 2025-04-24, 22:39:31
    :python version: 3.7
"""

from apps.model.base import Base
from apps.configs import cluster_configs
from apps.datasource.es import Connector, es_client


class EnterpriseCertificate(Base):
    """
    企业证书
    # =================企业数据=================
    * `nameId` (str) - 企业id
    * `name` (str) - 企业名
    * `socialCreditCode` (str) - 统一社会信用代码
    * `regNumber` (str) - 注册号
    * `addressValue` (str) - 具体地址
    * `address` (dict) - 地址
        * `province` (str) 省
        * `city` (str) 市
        * `district` (str) 区
        * `value` (str)
    * `address.province` (str) - 省（es筛选）
    * `address.city` (str) - 市（es筛选）
    * `legalRepresentative` (str) - 法定代表人
    * `regCapital` (str) - 注册资本
    * `enterpriseType` (str) - 企业类型
    * `certEnterpriseList` (list of dict) - 关联企业列表
        * `name` (str) 省
        * `nameId` (str) 市

    # =================证书数据=================
    * `_id` (str) - 证书id
    * `certId` (str) - 证书编号
    * `certCategory` (str) - 资质分类(高筛里面的一级类目)
    * `certType` (str) - 资质类别
    * `certStatus` (str) - 证书状态
    * `certAuthority` (str) - 发证机构
    * `certPublishTime` (str) - 发证日期
    * `certExpireTime` (str) - 截止日期
    * `certNameList` (list of str) - 证书名
    * `certAgentInfoList` (list of dict) - 认证委托人基本信息列表
    * `certAlterInfoList` (list of dict) - 证书变化历史轨迹
    * `certAmbassadornList` (list of dict) - 授权代表基本信息
    * `certBasicInfoList` (list of dict) - 证书信息
    * `certAuthorityInfoList` (list of dict) - 发证机构信息
    * `certEnterpriseInfoList` (list of dict) - 证书企业基本信息
    * `certManufacturerInfoList` (list of dict) - 制造商基本信息
    * `certOrgInfoList` (list of dict) - 获证组织基本信息
    * `certProductTypeAndLabList` (list of dict) - 产品类型及实验室信息
    * `certProducterInfoList` (list of dict) - 生产企业基本信息
    * `certRectificationInfoList` (list of dict) - 证书整改信息
    * `certSelfDeclarationInfoList` (list of dict) - 自我声明信息
    * `certSelfDeclarationOrgInfoList` (list of dict) - 自我声明组织基本信息
    * `certSelfDeclarationProductList` (list of dict) - 自我声明产品
    """

    COL_NAME = 'daas_enterprise_certificate'
    index = cluster_configs.get("es.enterprise_certificate_index")

    es_connector = Connector(es_client, index)

    class Field:
        _id = '_id'
        nameId = 'nameId'
        name = 'name'
        socialCreditCode = 'socialCreditCode'
        regNumber = 'regNumber'
        addressValue = 'addressValue'
        address = 'address'
        address_province = 'address.province'
        address_city = 'address.city'
        legalRepresentative = 'legalRepresentative'
        regCapital = 'regCapital'
        enterpriseType = 'enterpriseType'
        certEnterpriseList = 'certEnterpriseList'
        certId = 'certId'
        certCategory = 'certCategory'
        certType = 'certType'
        certStatus = 'certStatus'
        certAuthority = 'certAuthority'
        certPublishTime = 'certPublishTime'
        certExpireTime = 'certExpireTime'
        certNameList = 'certNameList'
        certAgentInfoList = 'certAgentInfoList'
        certAlterInfoList = 'certAlterInfoList'
        certAmbassadornList = 'certAmbassadornList'
        certBasicInfoList = 'certBasicInfoList'
        certAuthorityInfoList = 'certAuthorityInfoList'
        certEnterpriseInfoList = 'certEnterpriseInfoList'
        certManufacturerInfoList = 'certManufacturerInfoList'
        certOrgInfoList = 'certOrgInfoList'
        certProductTypeAndLabList = 'certProductTypeAndLabList'
        certProducterInfoList = 'certProducterInfoList'
        certRectificationInfoList = 'certRectificationInfoList'
        certSelfDeclarationInfoList = 'certSelfDeclarationInfoList'
        certSelfDeclarationOrgInfoList = 'certSelfDeclarationOrgInfoList'
        certSelfDeclarationProductList = 'certSelfDeclarationProductList'
