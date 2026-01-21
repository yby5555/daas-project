# -*- coding: utf-8 -*-
"""
    processor.py
    ~~~~~~~
    
    
    
    :author: YangYongKeng
    :copyright: (c) 2026, Tungee
    :date created: 2026-01-06
    :python version: 3.8
"""
import re

from apps.increment.base import BaseProcessor
from apps.increment.research_report.utils import map_report_type, map_title_industry, match_report_industry
from apps.model.industrial_merchants.research_report import ResearchReport
from apps.utils.aes import name_aes


class ResearchReportProcessor(BaseProcessor):
    db_module = ResearchReport

    def update_mongo_docs(self, update_list):
        """
        研报不存mongodb
        
        :param self: 说明
        :param update_list: 说明
        """
        return
    
    def insert_mongo_docs(self, create_list):
        """
        研报不存mongodb
        
        :param self: 说明
        :param create_list: 说明
        """
        return

    def filter_doc(self, doc) -> bool:
        """
        过滤不符合条件的文档
        
        :param self: 说明
        :param doc: 说明
        :return: 说明
        :rtype: bool
        """
        rp_pdf = doc.get(ResearchReport.Field.rpPdf, '')
        if not rp_pdf:
            return False
        if not rp_pdf.lower().endswith('.pdf'):
            return False
        
        rp_name = doc.get(ResearchReport.Field.rpName, '')
        if '报道:' in rp_name or '【法律案例】' in rp_name:
            return False

        return True

    def preprocess_doc(self, doc):
        """
        文档预处理
        
        :param self: 说明
        :param doc: 说明
        """
        if doc.get(ResearchReport.Field.rpOrgName):
            doc[ResearchReport.Field.rpOrgName] = name_aes.decrypt(doc[ResearchReport.Field.rpOrgName])

        if doc.get(ResearchReport.Field.rpIndustry):
            doc[ResearchReport.Field.rpIndustry] = re.sub(r'(光大证券|兴业证券|川财证券|山西证券|东北证券|中信证券)', '', doc[ResearchReport.Field.rpIndustry])
        else:
            rp_industry = map_title_industry(doc.get(ResearchReport.Field.rpName, ''))
            if rp_industry:
                doc[ResearchReport.Field.rpIndustry] = rp_industry
        
        doc[ResearchReport.Field.rpCalIndustryList] = match_report_industry(
            doc.get(ResearchReport.Field.rpIndustry),
            doc.get(ResearchReport.Field.rpIndustryList),
        )

        doc[ResearchReport.Field.rpType] = map_report_type(
            doc.get(ResearchReport.Field.rpName),
            doc.get(ResearchReport.Field.rpSource),
        )

        return doc
