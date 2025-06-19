#!/usr/bin/env python
# -*- coding:utf-8 -*-
"""
    industry_chain.py
    ~~~~~~~~~~~~~~~~~~~~~~~
    

    
    :author: YangYongKeng
    :copyright: (c) 2025, Tungee
    :date created: 2025-06-18
    :python version: 3.8
"""
from apps.model.base import Base


class MicroEnterprise(Base):
    """
        _id = StringField()
        name = StringField()
        regNumber = StringField()
        socialCreditCode = StringField()
        meIsMicro = BooleanField()
        mePublishTime = StringField()
    """
    COL_NAME = 'micro_enterprise'

    class Field:
        _id = '_id'
        name = 'name'
        socialCreditCode = 'socialCreditCode'
        regNumber = 'regNumber'

        meIsMicro = 'meIsMicro'
        mePublishTime = 'mePublishTime'
