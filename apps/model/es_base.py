
# -*- coding: utf-8 -*-
"""
    es_base.py
    ~~~~~~~
    
    
    
    :author: YangYongKeng
    :copyright: (c) 2025, Tungee
    :date created: 2025-12-24
    :python version: 3.8
"""
import elasticsearch_dsl.field
from elasticsearch_dsl import Document


class ESDocument(Document):
    """搜索文档基类，提供字段常量和文档功能。
    
    字段定义在 Field 内部类中，__init_subclass__ 会：
    1. 从 Field 类中读取所有字段定义
    2. 复制这些字段到外部类中
    3. 将 Field 中的属性替换成字符串常量
    """
    
    def __init_subclass__(cls, **kwargs):
        """在子类创建时，自动从 Field 类复制字段并生成常量。
        
        流程：
            1. 检查子类是否有 Field 内部类
            2. 遍历 Field 类的所有属性
            3. 如果是 elasticsearch 字段，复制到子类中
            4. 将 Field 中的属性替换为对应的字段名字符串
        """
        super().__init_subclass__(**kwargs)
        
        # 如果子类定义了 Field 内部类
        if hasattr(cls, 'Field') and isinstance(cls.Field, type):
            field_class = cls.Field
            field_attr_dict = {}
            
            # 遍历 Field 类的所有属性
            for attr_name in dir(field_class):
                if attr_name.startswith('_'):
                    continue

                attr = getattr(field_class, attr_name)
                # 检查是否是 elasticsearch 字段类型
                if isinstance(attr, elasticsearch_dsl.field.Field):
                    # 复制字段到子类中
                    setattr(cls, attr_name, attr)
                    
                    # 记录字段名用于生成常量
                    if attr.to_dict().get('name'):
                        field_name = attr.to_dict()['name']
                    else:
                        field_name = attr_name
                    field_attr_dict[attr_name] = field_name
            
            # 替换 Field 类中的属性为字符串常量
            for field_name in field_attr_dict:
                setattr(field_class, field_name, field_attr_dict[field_name])
