# -*- coding: utf-8 -*-
"""
    commodity.py
    ~~~~~~~
    
    
    
    :author: YangYongKeng
    :copyright: (c) 2025, Tungee
    :date created: 2025-07-09
    :python version: 3.6
"""
from apps.model.base import Base

from apps.configs import cluster_configs
from apps.datasource.es import Connector, es_client


class Commodity(Base):
    """商品表

        _id = StringField()
        commodityName = StringField()  # 商品名称
        commodityCode = StringField()  # 商品条码
        commodityStatus = StringField()  # 商品状态
        commodityManufacturer = StringField()  # 发布厂家（企业名，用于定时映射）
        nameId = StringField()
        commodityBrand = StringField()  # 商品品牌名称
        commodityGPCPathList = ListField(DictField({  # GPC分类路径
            'GPCFirstClassName': StringField(),  # 一级分类
            'GPCFirstClassCode': StringField(),  # 一级分类号
            'GPCSecondClassName': StringField(),  # 二级分类
            'GPCSecondClassCode': StringField(),  # 二级分类号
            'GPCThirdClassName': StringField(),  # 三级分类
            'GPCThirdClassCode': StringField(),  # 三级分类号
            'GPCFourthClassName': StringField(),  # 四级分类
            'GPCFourthClassCode': StringField(),  # 四级分类号
        }))
        commodityGBT7635PathList = ListField(DictField({  # GB/T7635分类路径
            'GBFirstClassName': StringField(),  # 一级分类
            'GBFirstClassCode': StringField(),  # 一级分类号
        }))
        commodityIndustrialPathList = ListField(DictField({  # 重点工业品分类路径
            'IndustrialFirstClassName': StringField(),  # 一级分类
            'IndustrialFirstClassCode': StringField(),  # 一级分类号
            'IndustrialSecondClassName': StringField(),  # 二级分类
            'IndustrialSecondClassCode': StringField(),  # 二级分类号
        }))
        commodityImageLink = StringField()  # 商品图片链接
        commodityImage = StringField()  # 商品图片oss链接
        commodityCompanyListedDate = StringField()  # 上架日期
        commodityOriginCountry = StringField()  # 原产地
        commodityModelSpecification = StringField()  # 规格型号
        commodityNetQuantity = StringField()  # 商品净含量
        commodityHeight = StringField()  # 商品高度
        commodityDepth = StringField()  # 商品深度
        commodityWidth = StringField()  # 商品宽度
        commodityList = ListField(DictField({  # 商品信息列表
            'key': StringField(),
            'value': StringField()
        }))
        hasGPC = IntegerField()  # 是否有分类
        hasImage = IntegerField()  # 是否有图片
        import_update_time = StringField()

    """
    COL_NAME = 'commodity'

    index = cluster_configs.get("es.commodity_index")

    es_connector = Connector(es_client, index)

    class Field:
        _id = '_id'
        commodityName = 'commodityName'  # 商品名称
        commodityCode = 'commodityCode'  # 商品条码
        commodityStatus = 'commodityStatus'  # 商品状态
        commodityManufacturer = 'commodityManufacturer'  # 发布厂家（企业名，用于定时映射）
        nameId = 'nameId'
        commodityBrand = 'commodityBrand'  # 商品品牌名称
        commodityGPCPathList = 'commodityGPCPathList'  # GPC分类路径
        commodityProductClassification = 'commodityProductClassification'  # 商品分类
        commodityGBT7635PathList = 'commodityGBT7635PathList'  # GB/T7635分类路径
        commodityIndustrialPathList = 'commodityIndustrialPathList'  # 重点工业品分类路径
        commodityImageLink = 'commodityImageLink'  # 商品图片链接
        commodityImage = 'commodityImage'  # 商品图片oss链接
        commodityCompanyListedDate = 'commodityCompanyListedDate'  # 上架日期
        commodityOriginCountry = 'commodityOriginCountry'  # 原产地
        commodityModelSpecification = 'commodityModelSpecification'  # 规格型号
        commodityNetQuantity = 'commodityNetQuantity'  # 商品净含量
        commodityHeight = 'commodityHeight'  # 商品高度
        commodityDepth = 'commodityDepth'  # 商品深度
        commodityWidth = 'commodityWidth'  # 商品宽度
        commodityList = 'commodityList'  # 商品信息列表
        hasGPC = 'hasGPC'  # 是否有分类
        hasImage = 'hasImage'  # 是否有图片
        import_update_time = 'import_update_time'
