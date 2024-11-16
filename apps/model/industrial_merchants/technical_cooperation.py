# -*- coding: utf-8 -*-
"""
    technical_cooperation.py
    ~~~~~~~
    
    
    
    :author: YangYongKeng
    :copyright: (c) 2024, Tungee
    :date created: 2024-11-16
    :python version: 3.6
"""
from apps.model.base import Base


class TechnicalCooperation(Base):
    """
        _id = StringField()
        nameId = StringField()  # 企业id
        name = StringField()  # 企业名称
        partnerId = StringField()  # 合作方id
        partnerName = StringField()  # 合作方名称
        patentList = ListField(StringField())  # 专利列表
    """
    COL_NAME = 'daas_technical_cooperation'

    class Field:
        _id = '_id'
        nameId = 'nameId'  # 企业id
        name = 'name'  # 企业名称
        partnerId = 'partnerId'    # 合作方id
        partnerName = 'partnerName'  # 合作方名称
        patentList = 'patentList'    # 专利列表
