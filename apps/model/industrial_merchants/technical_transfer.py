# -*- coding: utf-8 -*-
"""
    technical_transfer.py
    ~~~~~~~
    
    
    
    :author: YangYongKeng
    :copyright: (c) 2024, Tungee
    :date created: 2024-11-19
    :python version: 3.6
"""
from apps.model.base import Base


class TechnicalTransfer(Base):
    """
        _id = StringField()
        transferorId = StringField()  # 转让人id
        transferorName = StringField()  # 转让人名称
        assigneeId = StringField()  # 受让人id
        assigneeName = StringField()  # 受让人名称
        patentList = ListField(StringField())  # 专利列表
    """
    COL_NAME = 'daas_technical_transfer'

    class Field:
        _id = '_id'
        transferorId = 'transferorId'  # 转让人id
        transferorName = 'transferorName'  # 转让人名称
        assigneeId = 'assigneeId'  # 受让人id
        assigneeName = 'assigneeName'  # 受让人名称
        patentList = 'patentList'  # 专利列表
