# -*- coding: utf-8 -*-
"""
    hospital.py
    ~~~~~~~
    
    
    
    :author: YangYongKeng
    :copyright: (c) 2025, Tungee
    :date created: 2025-10-28
    :python version: 3.8
"""
from pymongo import IndexModel

from apps.model.base import StaticBase, KuanghuInnerBase


class Hospital(StaticBase):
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
        hospitalDepartmentCount = 'hospitalDepartmentCount'  # 科室列表
        hospitalCampusCount = 'hospitalCampusCount'  # 院区数量
        hasDesc = 'hasDesc'  # 是否有简介
        hasContact = 'hasContact'  # 是否有联系方式
        nameId = 'nameId'  # 企业id
        operatingEntity = 'operatingEntity'  # 运营主体

    @classmethod
    def create_indexes(cls):
        INDEXES = [
            IndexModel([(cls.Field.hospitalName, 1)], sparse=False, background=True),
            IndexModel([(cls.Field.hospitalType, 1)], sparse=False, background=True),
            IndexModel([(cls.Field.hospitalLevel, 1)], sparse=False, background=True),
            IndexModel([(cls.Field.hospitalProfessionalType, 1)], sparse=False, background=True),
            IndexModel([(cls.Field.hospitalProvince, 1)], sparse=False, background=True),
            IndexModel([(cls.Field.hospitalCity, 1)], sparse=False, background=True),
            IndexModel([(cls.Field.hospitalDistrict, 1)], sparse=False, background=True),
            # 排序索引
            IndexModel([
                (cls.Field.hasDesc, -1),
                (cls.Field.hasContact, -1),
                (cls.Field.hospitalDepartmentCount, -1),
                (cls.Field._id, 1),
            ], sparse=False, background=True),
        ]
        cls.p_col.create_indexes(INDEXES)


class InnerHospital(KuanghuInnerBase):
    """爬虫库-医院表"""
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
