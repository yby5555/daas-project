#!/usr/bin/env python
# -*- coding:utf-8 -*-
"""
    estate.py
    ~~~~~~~~~~~~~~~~~~~~~~~
    

    
    :author: MartinFang
    :copyright: (c) 2024, Tungee
    :date created: 2024-09-26, 15:19:54
    :python version: 3.7
"""

from apps.model.base import Base


class Estate(Base):
    """
    楼盘数据
    * `_id` (str) - 楼盘id
    * `estateName` (str) - 楼盘名
    * `estateAliasName` (list of str) - 楼盘别名
    * `estateAddress` (dict) - 楼盘地址
        * `province` (str) 省
        * `city` (str) 市
        * `district` (str) 区
        * `value` (str)
    * `estateDeveloper` (str) - 开发商
    * `estatePropertyEnterprise` (str) - 物业公司
    * `estatePropertyType` (str) - 物业类型(楼盘数据中的estateTypeCal)
    * `estateThemeList` (list of str) - 楼盘主题列表
    * `topIndustries` (list of str) - 数量前三的一级行业
    * `estateDesc` (str) - 楼盘简介
    * `estateBusinessCircle` (str) - 商圈
    * `estateBuildingArea` (str) - 总建筑面积
    * `estateCompletionTime` (str) - 竣工时间
    * `estateTotalLayer` (list of dict) - 总层数
        * `type` (str) 类型-total/地上/地下
        * `value` (str)
        * `quantity` (int) 数量
    * `estateParkingSpace` (list of dict) - 停车位
        * `type` (str) 类型-total/地上/地下
        * `value` (str)
        * `quantity` (int) 数量
    * `estatePropertyCosts` (dict) - 物业费
        * `price` (dict) 价格
            * `min` (float)
            * `max` (float)
        * `value` (str) 原始值
        * `unit` (str) 单位
    * `estateLiftQuantity` (list of dict) - 电梯数量
        * `type` (str) 类型-total/货梯/电梯
        * `value` (str)
        * `quantity` (int) 数量
    * `estateAverageRentPrice` (dict) - 在租均价
        * `price` (dict) 价格
            * `min` (float)
            * `max` (float)
        * `value` (str) 原始值
        * `unit` (str) 单位
    * `estateRentAreaRange` (dict) - 房源面积范围
        * `min` (float)
        * `max` (float)
    * `estateEnterpriseCount` (int) - 楼盘企业数
    * `estateLngAndLat` (dict) - 坐标
        * `lng` (float) 经度
        * `lat` (float) 纬度
    * `estateCoords` (dict) - 电子围栏
        * `gridType` (str) 电子围栏类型-polygon/multipolygon
        * `coords` (list of list of list of list of float) 坐标点
    * `status` (int) - 楼盘状态
        * `0` - 未发布
        * `1` - 手工录入
        * `2` - 已发布
        * `3` - 已删除
    * `aroundFacilities` (list of dict) - 周边设施
        * `type` (str) 类型
        * `distance` (float) 距离
        * `name` (str) 名称
        * `location` (dict) 坐标
            * `lng` (float) 经度
            * `lat` (float) 纬度
        * `address` (str) 地址
        * `ooStoreId` (str) ooStore表_id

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
    * `estateEnterpriseActiveCount` (int) - 注册地址入驻企业活跃数量
    * `estateOfficeAddressActiveCount` (int) - 办公地址入驻企业活跃数量
    """

    COL_NAME = 'daas_estate'

    class Field:
        _id = '_id'
        estateName = 'estateName'
        estateAliasName = 'estateAliasName'
        estateMainPicture = 'estateMainPicture'
        estateAddress = 'estateAddress'
        estateDeveloper = 'estateDeveloper'
        estatePropertyEnterprise = 'estatePropertyEnterprise'
        estatePropertyType = 'estatePropertyType'
        estateDesc = 'estateDesc'
        estateThemeList = 'estateThemeList'
        topIndustries = 'topIndustries'
        estateBusinessCircle = 'estateBusinessCircle'
        estateBuildingArea = 'estateBuildingArea'
        estateCompletionTime = 'estateCompletionTime'
        estateTotalLayer = 'estateTotalLayer'
        estateParkingSpace = 'estateParkingSpace'
        estatePropertyCosts = 'estatePropertyCosts'
        estateLiftQuantity = 'estateLiftQuantity'
        estateAverageRentPrice = 'estateAverageRentPrice'
        estateRentAreaRange = 'estateRentAreaRange'
        estateEnterpriseCount = 'estateEnterpriseCount'
        estateLngAndLat = 'estateLngAndLat'
        estateCoords = 'estateCoords'
        estateEnterpriseIds = 'estateEnterpriseIds'
        status = 'status'
        aroundFacilities = 'aroundFacilities'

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
        estateEnterpriseActiveCount = 'estateEnterpriseActiveCount'
        estateOfficeAddressActiveCount = 'estateOfficeAddressActiveCount'
