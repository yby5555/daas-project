# -*- coding: utf-8 -*-
"""
    medical_info.py
    ~~~~~~~
    
    
    
    :author: YangYongKeng
    :copyright: (c) 2025, Tungee
    :date created: 2025-11-10
    :python version: 3.8
"""
from pymongo import IndexModel, TEXT

from apps.model.base import StaticBase


class MedicalInfo(StaticBase):
    """医学资料表"""
    COL_NAME = 'medical_info'

    class Field:
        _id = '_id'
        medicalType = 'medicalType'  # 资料分类
        medicalDepartmentList = 'medicalDepartmentList'  # 就诊科室
        medicalName = 'medicalName'  # 名称
        medicalAlias = 'medicalAlias'  # 别名
        medicalIntroduction = 'medicalIntroduction'  # 简介
        medicalComplications = 'medicalComplications'  # 并发症
        diseaseProneGroup = 'diseaseProneGroup'  # 高发人群
        relatedDisease = 'relatedDisease'  # 相关疾病
        checkBody = 'checkBody'  # 检查部位
        vaccineRecipient = 'vaccineRecipient'  # 接种对象
        vaccineInjSite = 'vaccineInjSite'  # 接种部位
        vaccineInjMode = 'vaccineInjMode'  # 接种方式
        vaccineInjCount = 'vaccineInjCount'  # 接种次数
        treatmentPreCheck = 'treatmentPreCheck'  # 术前检查

    @classmethod
    def create_indexes(cls):
        INDEXES = [
            IndexModel([(cls.Field.medicalType, 1)], sparse=False, background=True),
            IndexModel([(cls.Field.medicalDepartmentList, 1)], sparse=False, background=True),
            # IndexModel(
            #     [
            #         (cls.Field.medicalName, TEXT),
            #         (cls.Field.medicalAlias, TEXT),
            #         (cls.Field.medicalIntroduction, TEXT),
            #     ],
            #     name="text_search_index",
            #     # 文本索引专属参数：权重配置（键为字段名，值为权重）
            #     # weights={
            #     #     cls.Field.medicalName: 10,          # medicalName 权重最高
            #     #     cls.Field.medicalAlias: 5,          # medicalAlias 权重次之
            #     #     cls.Field.medicalIntroduction: 1    # medicalIntroduction 权重最低
            #     # },
            #     # 文本索引专属参数：默认语言（如中文分词）
            #     # default_language="chinese",
            #     sparse=False, background=True,
            # ),
        ]
        cls.p_col.create_indexes(INDEXES)
