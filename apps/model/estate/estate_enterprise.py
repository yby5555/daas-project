# -*- coding: utf-8 -*-
"""
    estate_enterprise.py
    ~~~~~~~
    
    
    
    :author: YangYongKeng
    :copyright: (c) 2025, Tungee
    :date created: 2025-10-23
    :python version: 3.8
"""
from apps.configs import cluster_configs
from apps.datasource.es import Connector, es_client
from apps.model.base import Base


class EstateEnterprise(Base):
    """
    _id = StringField()
    # 楼盘相关字段
    estateList = ListField(DictField({
        'estateId': StringField(),
        'estateName': StringField(),
        'settleType': ListField(StringField()),  # 入驻类型
        'settleTime': StringField(),  # 入驻时间
        'settleAddress': DictField({  # 入驻地址
            'officeProvince': StringField(),
            'officeCity': StringField(),
            'officeDistrict': StringField(),
            'officeAddress': StringField(),
        }),
        'officeEstateSettleInInfo': DictField({  # 入驻信息
            'foundTime': StringField(), # 成立时间
            'alterDate': StringField(), # 变更时间
            'preAlterAddress': StringField(),   # 变更前地址
            'preAlterEstateId': StringField(),  # 变更前楼盘id
            'preAlterEstateName': StringField(),    # 变更前楼盘名
            'mapVerifyTime': StringField(), # 地图验证时间
            'didiVerifyTime': StringField(),    # 打车验证时间
            '1688VerifyTime': StringField(),    # 工厂验证时间
            'deliveryVerifyTime': StringField(),    # 快递验证时间
            'newestRecruitingActiveTime': StringField(),    # 最新招聘活跃时间
            'shellIndex': StringField(),    # 空壳指数
            'sourceMergeDetail': MapField(StringField(), ListField(StringField())) # 源详情
        })
    }))
    historyFoundList = ListField(DictField({
        'estateId': StringField(),
        'date': StringField(),
    }))
    historyLossList = ListField(DictField({
        'estateId': StringField(),
        'date': StringField(),
    }))
    historySettleInList = ListField(DictField({
        'estateId': StringField(),
        'date': StringField(),
    }))
    historyMoveOutList = ListField(DictField({
        'estateId': StringField(),
        'date': StringField(),
    }))
    # 企业信息
    name = StringField()
    legalRepresentative = StringField()
    address = DictField({
        'value': StringField(),
        'province': StringField(),
        'city': StringField(),
        'district': StringField(),
        'subdistrict': StringField(),
    })
    lastAddressChangeDate = StringField()
    operStatus_v2 = DictField({
        'first': StringField(),
        'second': StringField(),
        'value': StringField()
    })
    foundTime = StringField()
    regCapitalRmb = FloatField()
    regCapitalOrigin = StringField()
    enterpriseScaleAlgValueV2 = StringField()
    firstIndustriesV2 = ListField(StringField())
    secondIndustriesV2 = ListField(StringField())
    thirdIndustriesV2 = ListField(StringField())
    fourthIndustriesV2 = ListField(StringField())
    isAnomaly = IntegerField()
    isSpecializedAndNew = IntegerField()
    isSpecializedAndNewGiant = IntegerField()
    isUnicornEnterprise = IntegerField()
    isGazelleEnterprise = IntegerField()
    isTopEnterprise = IntegerField()
    isManufacturing500 = IntegerField()
    isFactory500 = IntegerField()
    isPrivate500 = IntegerField()
    isTopEconomic500 = IntegerField()
    isGreenFactory = IntegerField()
    isGreenProduct = IntegerField()
    isManufacturingChamp = IntegerField()
    isTechInnovateModel = IntegerField()
    isEnterpriseTechCenter = IntegerField()
    isEaglet = IntegerField()
    isMakerSpace = IntegerField()
    isHighTechEnterprise = IntegerField()
    isTechnologySMEs = IntegerField()
    isInnovativeSMEnterprise = IntegerField()
    isAboveScaleIndustry = IntegerField()
    isAboveScaleService = IntegerField()
    isAboveScaleWholesaleRetail = IntegerField()
    isAboveScaleAccommodationCatering = IntegerField()
    """
    index = cluster_configs.get("es.estate_enterprise_index")

    es_connector = Connector(es_client, index)

    class Field:
        _id = '_id'
        estateList = 'estateList'
        historyFoundList = 'historyFoundList'
        historyLossList = 'historyLossList'
        historySettleInList = 'historySettleInList'
        historyMoveOutList = 'historyMoveOutList'
        name = 'name'
        legalRepresentative = 'legalRepresentative'
        address = 'address'
        lastAddressChangeDate = 'lastAddressChangeDate'
        operStatus_v2 = 'operStatus_v2'
        foundTime = 'foundTime'
        regCapitalRmb = 'regCapitalRmb'
        regCapitalOrigin = 'regCapitalOrigin'
        enterpriseScaleAlgValueV2 = 'enterpriseScaleAlgValueV2'
        firstIndustriesV2 = 'firstIndustriesV2'
        secondIndustriesV2 = 'secondIndustriesV2'
        thirdIndustriesV2 = 'thirdIndustriesV2'
        fourthIndustriesV2 = 'fourthIndustriesV2'
        isAnomaly = 'isAnomaly'
        isSpecializedAndNew = 'isSpecializedAndNew'
        isSpecializedAndNewGiant = 'isSpecializedAndNewGiant'
        isUnicornEnterprise = 'isUnicornEnterprise'
        isGazelleEnterprise = 'isGazelleEnterprise'
        isTopEnterprise = 'isTopEnterprise'
        isManufacturing500 = 'isManufacturing500'
        isFactory500 = 'isFactory500'
        isPrivate500 = 'isPrivate500'
        isTopEconomic500 = 'isTopEconomic500'
        isGreenFactory = 'isGreenFactory'
        isGreenProduct = 'isGreenProduct'
        isManufacturingChamp = 'isManufacturingChamp'
        isTechInnovateModel = 'isTechInnovateModel'
        isEnterpriseTechCenter = 'isEnterpriseTechCenter'
        isEaglet = 'isEaglet'
        isMakerSpace = 'isMakerSpace'
        isHighTechEnterprise = 'isHighTechEnterprise'
        isTechnologySMEs = 'isTechnologySMEs'
        isInnovativeSMEnterprise = 'isInnovativeSMEnterprise'
        isAboveScaleIndustry = 'isAboveScaleIndustry'
        isAboveScaleService = 'isAboveScaleService'
        isAboveScaleWholesaleRetail = 'isAboveScaleWholesaleRetail'
        isAboveScaleAccommodationCatering = 'isAboveScaleAccommodationCatering'
