# -*- coding: utf-8 -*-
"""
    research_report.py
    ~~~~~~~
    
    
    
    :author: YangYongKeng
    :copyright: (c) 2025, Tungee
    :date created: 2025-08-06
    :python version: 3.6
"""

from apps.model.base import Base

from apps.configs import cluster_configs
from apps.datasource.es import Connector, es_client


class ResearchReport(Base):
    """研究报告表

        _id = StringField()
        rpAuthor = StringField()  # 研报作者
        rpContent = StringField()  # 研报正文
        rpId = StringField()  # 研报网站唯一标识
        rpIndustry = StringField()  # 研报行业
        rpIndustryList = ListField(StringField())  # 研报行业列表
        rpKeywords = ListField(StringField())  # 研报关键词
        rpName = StringField()  # 研报名称
        rpOrgName = StringField()  # 研报机构名称
        rpOrgShortName = StringField()  # 研报机构简称
        rpPdf = StringField()  # 研报pdf
        rpPdfUrl = StringField()  # 研报pdf链接
        rpCover = StringField()  # 研报封面
        rpPublishDate = StringField()  # 研报发布日期
        rpSource = StringField()  # 研报来源
        rpSummary = StringField()  # 研报摘要
        rpUrl = StringField()  # 研报链接

        nameId = StringField()  # 企业ID

        rpCalIndustryList = ListField(StringField())  # 研报行业
        rpType = ListField(StringField())  # 研报类型

    """
    index = cluster_configs.get("es.research_report_index")

    es_connector = Connector(es_client, index)

    class Field:
        _id = '_id'
        rpAuthor = 'rpAuthor'  # 研报作者
        rpContent = 'rpContent'  # 研报正文
        rpId = 'rpId'  # 研报网站唯一标识
        rpIndustry = 'rpIndustry'  # 研报行业
        rpIndustryList = 'rpIndustryList'  # 研报行业列表
        rpKeywords = 'rpKeywords'  # 研报关键词
        rpName = 'rpName'  # 研报名称
        rpOrgName = 'rpOrgName'  # 研报机构名称
        rpOrgShortName = 'rpOrgShortName'  # 研报机构简称
        nameId = 'nameId'  # 企业ID
        rpPdf = 'rpPdf'  # 研报pdf
        rpPdfUrl = 'rpPdfUrl'  # 研报pdf链接
        rpCover = 'rpCover'  # 研报封面
        hasCover = 'hasCover' # 是否有封面
        rpPublishDate = 'rpPublishDate'  # 研报发布日期
        rpSource = 'rpSource'  # 研报来源
        rpSummary = 'rpSummary'  # 研报摘要
        rpUrl = 'rpUrl'  # 研报链接
        rpCalIndustryList = 'rpCalIndustryList'  # 研报行业
        rpType = 'rpType'  # 研报类型
