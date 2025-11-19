# -*- coding: utf-8 -*-
"""
    estate_analysis.py
    ~~~~~~~
    
    
    
    :author: YangYongKeng
    :copyright: (c) 2025, Tungee
    :date created: 2025-10-30
    :python version: 3.8
"""

from apps.model.base import Base


class EstateAnalysis(Base):
    """楼盘分析

        _id = StringField()  # 楼盘ID
        totalCount = IntegerField()
        localRegisteredCount = IntegerField()  # 在地在册数量
        registeredEnterpriseCount = IntegerField()  # 在册企业数量
        operateLocallyCount = IntegerField()  # 在地办公数量
        highTechEnterpriseCount = IntegerField()  # 高新企业数量
        specializedAndNewCount = IntegerField()  # 专精特新企业数量
        specializedAndNewGiantCount = IntegerField()  # 专精特新小巨人数量
        technologySMEsCount = IntegerField()  # 科技型中小企业数量
        gazelleEnterpriseCount = IntegerField()  # 瞪羚企业数量
        unicornEnterpriseCount = IntegerField()  # 独角兽企业数量
        aboveScaleIndustryCount = IntegerField()  # 规模以上制造业数量
        aboveScaleServiceCount = IntegerField()  # 规模以上服务业数量
        aboveScaleWholesaleCount = IntegerField()  # 规模以上批发和零售业数量
        aboveScaleAccommodationCount = IntegerField()  # 规模以上住宿和餐饮业数量
        operatingEnterpriseCount = IntegerField()  # 现存存量企业（在营）数量
        activeEnterpriseCount = IntegerField()  # 活跃型企业数量
        rankListEnterpriseCount = IntegerField()  # 榜单型企业数量
        industryDistributionStats = ListField(DictField({  # 行业分布
            'type': StringField(),
            'count': IntegerField(),
        }))
        regCapitalDistributionStats = ListField(DictField({  # 注册资本分布
            'type': StringField(),
            'count': IntegerField(),
        }))
        enterpriseAgeDistributionStats = ListField(DictField({  # 企业年龄分布
            'type': StringField(),
            'count': IntegerField(),
        }))
        # 在地在册统计
        localRegisteredStats = DictField({
            'totalCount': IntegerField(),
            'operatingEnterpriseCount': IntegerField(),  # 现存存量企业（在营）数量
            'activeEnterpriseCount': IntegerField(),  # 活跃型企业数量
            'rankListEnterpriseCount': IntegerField(),  # 榜单型企业数量
            'industryDistributionStats': ListField(DictField({  # 行业分布
                'type': StringField(),
                'count': IntegerField(),
            })),
            'regCapitalDistributionStats': ListField(DictField({  # 注册资本分布
                'type': StringField(),
                'count': IntegerField(),
            })),
            'enterpriseAgeDistributionStats': ListField(DictField({  # 企业年龄分布
                'type': StringField(),
                'count': IntegerField(),
            }))
        })
        # 在册企业统计
        registeredEnterpriseStats = DictField({
            'totalCount': IntegerField(),
            'operatingEnterpriseCount': IntegerField(),  # 现存存量企业（在营）数量
            'activeEnterpriseCount': IntegerField(),  # 活跃型企业数量
            'rankListEnterpriseCount': IntegerField(),  # 榜单型企业数量
            'industryDistributionStats': ListField(DictField({  # 行业分布
                'type': StringField(),
                'count': IntegerField(),
            })),
            'regCapitalDistributionStats': ListField(DictField({  # 注册资本分布
                'type': StringField(),
                'count': IntegerField(),
            })),
            'enterpriseAgeDistributionStats': ListField(DictField({  # 企业年龄分布
                'type': StringField(),
                'count': IntegerField(),
            }))
        })
        # 在地办公统计
        operateLocallyStats = DictField({
            'totalCount': IntegerField(),
            'operatingEnterpriseCount': IntegerField(),  # 现存存量企业（在营）数量
            'activeEnterpriseCount': IntegerField(),  # 活跃型企业数量
            'rankListEnterpriseCount': IntegerField(),  # 榜单型企业数量
            'industryDistributionStats': ListField(DictField({  # 行业分布
                'type': StringField(),
                'count': IntegerField(),
            })),
            'regCapitalDistributionStats': ListField(DictField({  # 注册资本分布
                'type': StringField(),
                'count': IntegerField(),
            })),
            'enterpriseAgeDistributionStats': ListField(DictField({  # 企业年龄分布
                'type': StringField(),
                'count': IntegerField(),
            }))
        })
        # 年鉴统计
        yearbookStats = ListField(DictField({
            'type': StringField(),  # 全部|新增|灭失|迁入|迁出
            'yearStats': ListField(DictField({
                'year': IntegerField(),
                'count': IntegerField(),
            }))
        }))

    """
    COL_NAME = 'daas_estate_analysis'

    class Field:
        _id = '_id'  # 楼盘ID
        totalCount = 'totalCount'  # 入驻企业总数
        localRegisteredCount = 'localRegisteredCount'  # 在地在册数量
        registeredEnterpriseCount = 'registeredEnterpriseCount'  # 在册企业数量
        operateLocallyCount = 'operateLocallyCount'  # 在地办公数量
        highTechEnterpriseCount = 'highTechEnterpriseCount'  # 高新企业数量
        specializedAndNewCount = 'specializedAndNewCount'  # 专精特新企业数量
        specializedAndNewGiantCount = 'specializedAndNewGiantCount'  # 专精特新小巨人数量
        technologySMEsCount = 'technologySMEsCount'  # 科技型中小企业数量
        gazelleEnterpriseCount = 'gazelleEnterpriseCount'  # 瞪羚企业数量
        unicornEnterpriseCount = 'unicornEnterpriseCount'  # 独角兽企业数量
        aboveScaleIndustryCount = 'aboveScaleIndustryCount'  # 规模以上制造业数量
        aboveScaleServiceCount = 'aboveScaleServiceCount'  # 规模以上服务业数量
        aboveScaleWholesaleCount = 'aboveScaleWholesaleCount'  # 规模以上批发和零售业数量
        aboveScaleAccommodationCount = 'aboveScaleAccommodationCount'  # 规模以上住宿和餐饮业数量
        operatingEnterpriseCount = 'operatingEnterpriseCount'  # 现存存量企业（在营）数量
        activeEnterpriseCount = 'activeEnterpriseCount'  # 活跃型企业数量
        rankListEnterpriseCount = 'rankListEnterpriseCount'  # 榜单型企业数量
        industryDistributionStats = 'industryDistributionStats'  # 行业分布
        regCapitalDistributionStats = 'regCapitalDistributionStats'  # 注册资本分布
        enterpriseAgeDistributionStats = 'enterpriseAgeDistributionStats'  # 企业年龄分布
        localRegisteredStats = 'localRegisteredStats'  # 在地在册统计
        registeredEnterpriseStats = 'registeredEnterpriseStats'  # 在册企业统计
        operateLocallyStats = 'operateLocallyStats'  # 在地办公统计
        yearbookStats = 'yearbookStats'  # 年鉴统计
