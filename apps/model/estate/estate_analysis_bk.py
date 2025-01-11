#!/usr/bin/env python
# -*- coding:utf-8 -*-
"""
    estate_analysis.py
    ~~~~~~~~~~~~~~~~~~~~~~~
    

    
    :author: MartinFang
    :copyright: (c) 2024, Tungee
    :date created: 2024-10-08, 20:37:00
    :python version: 3.7
"""

from apps.model.base import Base


class EstateAnalysis(Base):
    """
    楼盘分析数据
    * `_id` (str) - 楼盘id
    * `estateName` (str) - 楼盘名
    * `estateAliasName` (list of str) - 楼盘别名
    * `estateAddress` (dict) - 楼盘地址
        * `province` (str) 省
        * `city` (str) 市
        * `district` (str) 区
        * `value` (str)
    * `estateEnterpriseCount` (int) - 楼盘企业数
    * `estateEnterpriseSettleInByEnterpriseCount` (int) - 工商注册入驻企业数量
    * `estateEnterpriseSettleInByOfficeAddressCount` (int) - 办公地址入企业数量
    * `estateEnterpriseStaffGrowthGrade` (list of dict) - 人员增长评级
        * `type` (str) 评级-S/A
        * `count` (int) 企业数量
    * `estateEnterpriseLocationMotivationGrade` (list of dict) - 迁址动力评级
        * `type` (str) 评级-S/A
        * `count` (int) 企业数量
    * `estateAbnormalOperationEnterpriseCount` (int) - 非正常经营企业数量
    * `estateActiveEnterpriseStats` (dict) - 入驻企业活跃分布统计
        * `enterpriseCount` (int) 注册入驻企业
        * `officeAddressCount` (int) 办公地址企业
    * `estateOpenEnterpriseStats` (dict) - 入驻企业现存分布统计
        * `enterpriseCount` (int) 注册入驻企业
        * `officeAddressCount` (int) 办公地址企业
    * `estateTopIndustriesDistributionStats` (list of dict) - 入驻企业一级行业分布统计
        * `type` (str) 类型
        * `enterpriseCount` (int) 注册入驻企业
        * `officeAddressCount` (int) 办公地址企业
    * `estateListEnterpriseStats` (list of dict) - 入驻企业榜单类型分布统计
        * `type` (str) 类型
        * `enterpriseCount` (int) 注册入驻企业
        * `officeAddressCount` (int) 办公地址企业
    * `estateRegCapitalDistributionStats` (list of dict) - 入驻企注册资本分布统计
        * `type` (str) 类型
        * `enterpriseCount` (int) 注册入驻企业
        * `officeAddressCount` (int) 办公地址企业
    * `estateRegDurationDistributionStats` (list of dict) - 入驻企业注册时长分布统计
        * `type` (str) 类型
        * `enterpriseCount` (int) 注册入驻企业
        * `officeAddressCount` (int) 办公地址企业
    * `estateChangeStat` (list of dict) - 迁移趋势分析
        * `year` (str) 年份
        * `foundCount` (int) 新增企业数
        * `settleInCount` (int) 迁入企业数
        * `moveOutCount` (int) 迁出企业数
        * `lossCount` (int) 灭失企业数
    * `estateEnterpriseMoveOutDestinationStats` (list of dict) - 迁出去向统计
        * `date` (str) 日期
        * `address` (dict) 地址
            * `province` (str) 省
            * `city` (str) 市
            * `district` (str) 区
            * `value` (str)
        * `estateName` (str) 楼盘名称
    * `estateEnterpriseSettleInSourceStats` (list of dict) - 迁入来源统计
        * `date` (str) 日期
        * `address` (dict) 地址
            * `province` (str) 省
            * `city` (str) 市
            * `district` (str) 区
            * `value` (str)
        * `estateName` (str) 楼盘名称
    """
    COL_NAME = 'daas_estate'

    class Field:
        _id = '_id'
        estateName = 'estateName'
        estateAliasName = 'estateAliasName'
        estateAddress = 'estateAddress'
        estateEnterpriseCount = 'estateEnterpriseCount'
        estateEnterpriseSettleInByEnterpriseCount = 'estateEnterpriseSettleInByEnterpriseCount'
        estateEnterpriseSettleInByOfficeAddressCount = 'estateEnterpriseSettleInByOfficeAddressCount'
        estateEnterpriseStaffGrowthGrade = 'estateEnterpriseStaffGrowthGrade'
        estateEnterpriseLocationMotivationGrade = 'estateEnterpriseLocationMotivationGrade'
        estateAbnormalOperationEnterpriseCount = 'estateAbnormalOperationEnterpriseCount'
        estateActiveEnterpriseStats = 'estateActiveEnterpriseStats'
        estateOpenEnterpriseStats = 'estateOpenEnterpriseStats'
        estateTopIndustriesDistributionStats = 'estateTopIndustriesDistributionStats'
        estateListEnterpriseStats = 'estateListEnterpriseStats'
        estateRegCapitalDistributionStats = 'estateRegCapitalDistributionStats'
        estateRegDurationDistributionStats = 'estateRegDurationDistributionStats'
        estateChangeStat = 'estateChangeStat'
        estateEnterpriseMoveOutDestinationStats = 'estateEnterpriseMoveOutDestinationStats'
        estateEnterpriseSettleInSourceStats = 'estateEnterpriseSettleInSourceStats'
