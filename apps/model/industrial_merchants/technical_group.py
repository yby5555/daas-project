# -*- coding: utf-8 -*-
"""
    technical_group.py
    ~~~~~~~
    
    
    
    :author: YangYongKeng
    :copyright: (c) 2024, Tungee
    :date created: 2024-11-14
    :python version: 3.6
"""
from apps.model.base import Base


class TechnicalGroup(Base):
    """
        _id = StringField()
        nameId = StringField()
        mainClass = DictField({
            'label': StringField(),
            'name': StringField()
        })
        subClass = DictField({
            'label': StringField(),
            'name': StringField()
        })
        mainGroup = DictField({
            'label': StringField(),
            'name': StringField()
        })
        subGroup = DictField({
            'label': StringField(),
            'name': StringField()
        })
        patentCount = IntegerField()
        patentList = ListField(DictField({
            'patentId': StringField(),
            'patentName': StringField()
        }))
    """
    COL_NAME = 'daas_technical_group'

    class Field:
        _id = '_id'
        nameId = 'nameId'  # 企业id
        mainClass = 'mainClass'  # 专利大类
        subClass = 'subClass'    # 专利小类
        mainGroup = 'mainGroup'  # 专利大组
        subGroup = 'subGroup'    # 专利小组
        patentCount = 'patentCount'  # 专利数量
        patentList = 'patentList'    # 专利列表
