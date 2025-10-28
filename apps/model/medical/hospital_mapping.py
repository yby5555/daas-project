# -*- coding: utf-8 -*-
"""
    hospital_mapping.py
    ~~~~~~~
    
    
    
    :author: YangYongKeng
    :copyright: (c) 2025, Tungee
    :date created: 2025-10-28
    :python version: 3.8
"""
from apps.model.base import StaticBase


class HospitalOperatingEntity(StaticBase):
    """医院运营主体表"""
    COL_NAME = 'hospital_operating_entity'

    class Field:
        _id = '_id'  # 医院id
        nameId = 'nameId'  # 企业id
        operatingEntity = 'operatingEntity'  # 运营主体
