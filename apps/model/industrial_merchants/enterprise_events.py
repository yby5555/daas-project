# -*- coding: utf-8 -*-
"""
    enterprise_events.py
    ~~~~~~~
    
    
    
    :author: YangYongKeng
    :copyright: (c) 2025, Tungee
    :date created: 2025-08-13
    :python version:3.8
"""
from apps.model.base import Base


class EnterpriseEvents(Base):
    """企业事件

        nameId = StringField()
        eventType = StringField()  # 事件类型（公司成立、迁址信息、开设分公司、投资子公司、法人变更、招聘城市）
        eventYear = IntegerField()  # 事件发生年份
        eventDate = StringField()  # 事件发生日期
        foundEvent = DictField({  # 公司成立事件
            'foundTime': StringField(),  # 成立日期
            'address': StringField(),  # 初始地址
            'estateId': StringField(),
            'estateName': StringField(),
            'settleDuration': IntegerField()  # 入驻时长【单位:天】
        })
        relocationEvent = DictField({  # 搬迁事件
            'moveDate': StringField(),  # 搬迁日期
            'moveOutAddress': StringField(),  # 迁出地址
            'moveOutEstateId': StringField(),  # 迁出楼盘id
            'moveOutEstateName': StringField(),  # 迁出楼盘
            'moveOutSettleDuration': IntegerField(),  # 迁出楼盘入驻时长【单位:天】
            'moveInAddress': StringField(),  # 迁入地址
            'moveInEstateId': StringField(),  # 迁入楼盘id
            'moveInEstateName': StringField(),  # 迁入楼盘
            'moveInSettleDuration': IntegerField()  # 迁入楼盘入驻时长【单位:天】
        })
        branchEvent = DictField({  # 开设分公司事件
            'foundTime': StringField(),  # 分公司成立时间
            'name': StringField(),  # 分公司名称
            'nameId': StringField(),  # 分公司id
            'address': StringField()  # 分公司地址
        })
        investEvent = DictField({  # 投资子公司事件
            'foundTime': StringField(),  # 子公司成立时间
            'name': StringField(),  # 子公司名称
            'nameId': StringField(),  # 子公司id
            'address': StringField()  # 子公司地址
        })
        legalPersonEvent = DictField({  # 法人变更事件
            'alterDate': StringField(),
            'before': StringField(),
            'after': StringField()
        })

    """
    COL_NAME = 'enterprise_events'

    class Field:
        _id = '_id'
        nameId = 'nameId'
        eventType = 'eventType'  # 事件类型（公司成立、迁址信息、开设分公司、投资子公司、法人变更、招聘城市）
        eventYear = 'eventYear'  # 事件发生年份
        eventDate = 'eventDate'  # 事件发生日期
        foundEvent = 'foundEvent'  # 公司成立事件
        relocationEvent = 'relocationEvent'  # 搬迁事件
        branchEvent = 'branchEvent'  # 开设分公司事件
        investEvent = 'investEvent'  # 投资子公司事件
        legalPersonEvent = 'legalPersonEvent'  # 法人变更事件
