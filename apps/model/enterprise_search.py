
# -*- coding: utf-8 -*-
"""
    enterprise_search.py
    ~~~~~~~
    
    
    
    :author: YangYongKeng
    :copyright: (c) 2025, Tungee
    :date created: 2025-12-22
    :python version: 3.8
"""
from elasticsearch import Elasticsearch
from elasticsearch_dsl import (Date, Document, Double, Float, Integer, Join,
                               Keyword, Object, Search, Short, Text, Nested)

from apps.configs import cluster_configs
from apps.datasource.es import Connector
from apps.model.es_base import ESDocument


enterprise_search = Search(
    using=Elasticsearch(cluster_configs['enterprise_search']['es.hosts']), 
    index=cluster_configs['enterprise_search']["es.index"]
)


class Enterprise(ESDocument):
    """企业主文档"""

    es_connector = Connector(
        es_client=Elasticsearch(cluster_configs['enterprise_search']['es.hosts']), 
        index=cluster_configs['enterprise_search']["es.index"]
    )
    
    class Field:
        """字段定义和常量类"""
        # 企业名称     
        name = Text(
            analyzer='ik_max_word',
            search_analyzer='ik_max_word',
            index_options='offsets',
            fields={
                'keyword': Keyword(),
                'short': Text(
                    analyzer='tg_short_text',
                    search_analyzer='tg_short_text',
                    index_options='offsets'
                ),
                'pinyin': Text(
                    analyzer='pinyin_analyzer',
                    search_analyzer='pinyin_analyzer',
                    index_options='offsets'
                ),
            }
        )
        # 曾用名
        formerNames = Text(
            analyzer='ik_max_word',
            search_analyzer='ik_max_word',
            fields={
                'keyword': Keyword()
            }
        )
        regCapitalRmb = Double()  # 注册资本
        totalSubscriptionAmount = Double()  # 认缴金额
        totalPayAmount = Double()  # 实缴资本
        enterpriseType = Keyword()  # 企业类型
        foundTime = Date(format="yyyy-MM-dd")  # 成立日期
        operStatus_v2 = Object(  # 营业状态
            properties={
                'first': Keyword(),
                'second': Keyword(),
            }
        )
        address_value = Text(  # 详细地址
            name='address.value',
            analyzer='ik_smart',
            search_analyzer='ik_smart',
            fields={
                'short': Text(analyzer='tg_short_text', search_analyzer='tg_short_text')
            }
        )
        address_province = Keyword(name='address.province')  # 省份
        address_city = Keyword(name='address.city')  # 城市
        address_district = Keyword(name='address.district')  # 区县
        socialCreditCode = Keyword()  # 统一社会信用代码
        regNumber = Keyword()  # 注册号
        desc = Text(analyzer='tg_short_text', search_analyzer='tg_short_text')  # 企业简介
        business = Text(analyzer='tg_short_text', search_analyzer='tg_short_text')  # 经营范围
        businessTags = Text(analyzer='tg_short_text', search_analyzer='tg_short_text')  # 主营业务
        revokeDate = Date(format="yyyy-MM-dd")  # 注销日期
        deactivateDate = Date(format="yyyy-MM-dd")  # 吊销日期
        revokeReason = Text(analyzer='tg_short_text', search_analyzer='tg_short_text')  # 注销原因
        deactivateReason = Text(analyzer='tg_short_text', search_analyzer='tg_short_text')  # 吊销原因

        firstIndustriesV2 = Keyword()
        secondIndustriesV2 = Keyword()
        thirdIndustriesV2 = Keyword()
        fourthIndustriesV2 = Keyword()

        hasCalInvestment = Short()  # 有无对外投资
        branchOfficeNumber = Integer()  # 分支机构数量
        holderNumber = Integer()  # 股东数量
        holderTypeList = Keyword()  # 股东类型列表
        maxRatio = Float()  # 最大股东持股比例

        hasAnnualReport = Short()  # 有无企业年报
        arYearList = Keyword()  # 年报年份
        arInsuranceNumber = Integer()  # 参保人数
        arAddress = Text(analyzer='tg_short_text', search_analyzer='tg_short_text')  # 通讯地址
        hasInvestment = Short()  # 有无年报对外投资

        hasAlter = Short()  # 有无变更信息
        alterDateList = Date(format="yyyy-MM-dd")  # 变更日期列表
        lastAddressChangeDate = Date(format="yyyy-MM-dd")  # 最新地址变更日期

        # 公司规模
        enterpriseScaleAlgV2 = Object(
            properties={
                'max': Integer(),
                'min': Integer(),
            }
        )
        # 年营业额
        annualTurnoverAlgV2 = Object(
            properties={
                'max': Integer(),
                'min': Integer(),
            }
        )

        homepage = Text()  # 官网
        hasICP = Short()  # 有无ICP备案
        ICPListNumber = Integer()  # ICP备案数量
        filingAuditTimeList = Date(format="yyyy-MM-dd")  # ICP备案时间

        hasStock = Short()  # 是否上市企业
        stockType = Keyword()  # 上市类型

        isTopEnterprise = Short()  # 是否500强企业
        isGazelleEnterprise = Short()  # 是否瞪羚企业
        isUnicornEnterprise = Short()  # 是否独角兽企业
        isHighTechEnterprise = Short()  # 是否高新企业
        isSpecializedAndNew = Short()  # 是否专精特新
        isSpecializedAndNewGiant = Short()  # 是否专精特新小巨人

        hasMobile = Short()  # 手机
        hasPhone = Short()  # 固话
        hasEmail = Short()  # 邮箱
        hasHighFreqContact = Short()  # 有无代理记账号码
        hasNotHighFreqContact = Short()  # 有无非代理记账号码
        hasValidMobile = Short()  # 有效手机号码

        hasAnomalyList = Short()  # 有无经营异常
        anomalyListCount = Integer()  # 经营异常数量
        anomalyCreateReason = Text(analyzer='tg_short_text', search_analyzer='tg_short_text')  # 历史列入经营异常原因
        anomalyCreateDate = Date(format="yyyy-MM-dd")  # 最近经营异常列入日期
        anomalyRemoveDate = Date(format="yyyy-MM-dd")  # 最近经营异常移出日期

        recruitingList = Nested(
            properties={
                'recruitingSource': Keyword(),  # 招聘来源
                'recruitingPublishedTime': Date(format="yyyy-MM-dd HH:mm:ss"),  # 发布时间
                'recruitingName': Text(
                    fields={
                        'keyword': Keyword(),
                        'short': Text(analyzer='ik_max_word', term_vector='with_positions_offsets')
                    }
                )
            }
        )

        # 父子文档关联字段
        type_join_field = Join(
            relations={
                'enterprise': [
                    'recruiting'
                ]
            }
        )


class Recruiting(ESDocument):
    """招聘子文档"""
    
    class Field:
        """字段定义和常量类"""
        recruitingSource = Keyword()  # 招聘来源
        recruitingPublishedTime = Date(format="yyyy-MM-dd HH:mm:ss")  # 发布时间
        recruitingName = Text(
            fields={
                'keyword': Keyword(),
                'short': Text(analyzer='ik_max_word', term_vector='with_positions_offsets')
            }
        )
