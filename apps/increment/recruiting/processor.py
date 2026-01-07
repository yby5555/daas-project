#!/usr/bin/env python
# -*- coding:utf-8 -*-
"""
    processor.py
    ~~~~~~~~~~~~~~~~~~~~~~~
    Description of this file
    
    :author: yatming
    :copyright: (c) 2025, Tungee
    :date created: 2025/8/11
    :python version: 3.6

"""
import json

from apps.increment.base import BaseProcessor
from apps.increment.recruiting.utils import handle_recruiting
from apps.model.enterprise.recruiting import Recruiting
from apps.model.industrial_merchants.daas_enterprise import DaasEnterprise


class RecruitingProcessor(BaseProcessor):
    db_module = Recruiting

    def filter_doc(self, doc) -> bool:
        if all([
            doc.get('recruitingExists') != False,
            doc.get('nameId'),
        ]):
            return True
        return False

    def preprocess_doc(self, doc):
        fields = [
            '_id',
            'nameId',
            'recruitingName',
            'recruitingPublishedTime',
            'recruitingType',
            'recruitingSource',
            'recruitingEducation',
            'recruitingCount',
            'workingSalary',
            'workingSeniority',
            'recruitingAgeRequest',
            'recruitingSexRequest',
            'recruitingLanguage',
            'recruitingCity',
            'recruitingDistrict',
            'workingAddress',
            'recruitingCategory',
            'recruitingDepartment',
            'recruitingDesc',
            'recruitingKeyword',
            'benefitList',
        ]
        rtn_doc = {_: doc.get(_) for _ in fields if doc.get(_)}
        handle_recruiting(rtn_doc)
        name_id = doc.get(Recruiting.Field.nameId)
        # 从daasEnterprise获取enterprise
        enterprise_fields = [
            'name',
            'socialCreditCode',
            'regNumber',
        ]
        ent_doc = DaasEnterprise.s_col.find_one({'_id': name_id}, enterprise_fields) or dict()
        ent_doc.pop("_id", "")
        rtn_doc.update(ent_doc)

        return rtn_doc
