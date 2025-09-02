#!/usr/bin/env python
# -*- coding:utf-8 -*-
"""
    office.py
    ~~~~~~~~~~~~~~~~~~~~~~~
    

    
    :author: MartinFang
    :copyright: (c) 2025, Tungee
    :date created: 2025-01-06, 22:41:57
    :python version: 3.7
"""

from apps.model.base import Base


class Office(Base):
    """
    办公地址数据
    * `_id` (str) - 办公地址id
    * `nameId` (str) - 企业id
    * `officeAddress` (dict) - 办公地址
        * `province` (str) 省
        * `city` (str) 市
        * `district` (str) 区
        * `value` (str)
    * `officeSourceType` (str) - 地址来源
    * `officeSettleType` (str) - 入驻方式-工商注册入驻/办公地址入驻
    * `officeSettleTypeOrder` (int) - 入驻方式排序-工商注册入驻/办公地址入驻
    * `estateId` (str) - 楼盘id
    * `estateName` (str) - 楼盘名
    * `officeTags` (list of str) - 办公地址标签列表
    """

    COL_NAME = 'daas_office'

    class Field:
        _id = '_id'
        nameId = 'nameId'
        officeAddress = 'officeAddress'
        officeSourceType = 'officeSourceType'
        officeSettleType = 'officeSettleType'
        officeSettleTypeOrder = 'officeSettleTypeOrder'
        estateId = 'estateId'
        estateName = 'estateName'
        officeTags = 'officeTags'
