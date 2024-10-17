from apps.model.base import Base


class HighPotentialGroup(Base):
    """
    _id = StringField()
    name = StringField()
    socialCreditCode = StringField()
    regNumber = StringField()
    legalRepresentative = StringField()
    regCapital = DictField({
        "value": FloatField(),
        "coinType": StringField(),
        "unit": StringField(),
        "origin": StringField(),
    })
    address = DictField({
        'value': StringField(),
        'province': StringField(),
        'city': StringField(),
        'district': StringField(),
        'subdistrict': StringField(),
    })
    foundTime = StringField()
    firstIndustriesV2 = ListField(StringField())
    secondIndustriesV2 = ListField(StringField())
    thirdIndustriesV2 = ListField(StringField())
    fourthIndustriesV2 = ListField(StringField())

    # 高潜企业标签
    isPotentialHighTechEnterprise = IntegerField()
    potentialHighTechRecommendInfo = ListField(StringField())  # 潜在高新企业推荐信息

    isPotentialInnovativeSME = IntegerField()  # 是否潜在创新型中小企业
    potentialInnovativeSMERecommendInfo = ListField(StringField())  # 潜在创新型中小企业推荐信息

    isPotentialSpecializedAndNewSME = IntegerField()  # 是否潜在专精特新中小企业
    potentialSpecializedAndNewSMERecommendReason = ListField(StringField())  # 潜在专精特新中小企业推荐信息

    isPotentialSpecializedAndNewGiant = IntegerField()  # 是否潜在专精特新"小巨人"
    potentialSpecializedAndNewGiantRecommendReason = ListField(StringField())  # 潜在专精特新小巨人推荐信息
    """
    COL_NAME = 'high_potential_group'

    class Field:
        _id = '_id'
        name = 'name'
        socialCreditCode = 'socialCreditCode'
        regNumber = 'regNumber'
        legalRepresentative = 'legalRepresentative'
        regCapital = 'regCapital'
        address = 'address'
        foundTime = 'foundTime'
        firstIndustriesV2 = 'firstIndustriesV2'
        secondIndustriesV2 = 'secondIndustriesV2'
        thirdIndustriesV2 = 'thirdIndustriesV2'
        fourthIndustriesV2 = 'fourthIndustriesV2'

        # 高潜企业标签
        isPotentialHighTechEnterprise = 'isPotentialHighTechEnterprise'  # 是否潜在高新企业
        potentialHighTechRecommendInfo = 'potentialHighTechRecommendInfo'  # 潜在高新企业推荐信息

        isPotentialInnovativeSME = 'isPotentialInnovativeSME'  # 是否潜在创新型中小企业
        potentialInnovativeSMERecommendInfo = 'potentialInnovativeSMERecommendInfo'  # 潜在创新型中小企业推荐信息

        isPotentialSpecializedAndNewSME = 'isPotentialSpecializedAndNewSME'  # 是否潜在专精特新中小企业
        potentialSpecializedAndNewSMERecommendReason = 'potentialSpecializedAndNewSMERecommendReason'  # 潜在专精特新中小企业推荐信息

        isPotentialSpecializedAndNewGiant = 'isPotentialSpecializedAndNewGiant'  # 是否潜在专精特新"小巨人"
        potentialSpecializedAndNewGiantRecommendReason = 'potentialSpecializedAndNewGiantRecommendReason'  # 潜在专精特新小巨人推荐信息
