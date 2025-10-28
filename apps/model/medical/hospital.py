# -*- coding: utf-8 -*-
"""
    hospital.py
    ~~~~~~~
    
    
    
    :author: YangYongKeng
    :copyright: (c) 2025, Tungee
    :date created: 2025-10-28
    :python version: 3.8
"""
from apps.model.base import KuanghuInnerBase


class Hospital(KuanghuInnerBase):
    """医院表"""
    COL_NAME = 'hospital'

    class Field:
        _id = '_id'  # 医院id
        hospitalName = 'hospitalName'  # 医院名称
        hospitalIntroduction = 'hospitalIntroduction'  # 医院别名/简称
        hospitalType = 'hospitalType'  # 医院类型
        hospitalLevel = 'hospitalLevel'  # 医院等级
        hospitalProfessionalType = 'hospitalProfessionalType'  # 医院专业类型
        hospitalProvince = 'hospitalProvince'  # 医院所属省
        hospitalCity = 'hospitalCity'  # 医院所属市
        hospitalDistrict = 'hospitalDistrict'  # 医院所属区
        hospitalAddressDetail = 'hospitalAddressDetail'  # 医院地址列表
        hospitalContact = 'hospitalContact'  # 医院电话列表
        hospitalDesc = 'hospitalDesc'  # 医院简介
        hospitalDepartment = 'hospitalDepartment'  # 科室列表
        hospitalSource = 'hospitalSource'  # 来源
        hospitalLink = 'hospitalLink'  # 链接
        hospitalHtml = 'hospitalHtml'  # oss url
        update_time = 'update_time'
