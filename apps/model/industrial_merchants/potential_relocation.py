from apps.model.base import Base


class PotentialRelocationGroup(Base):
    """
        _id = StringField()
        name = StringField()
        socialCreditCode = StringField()
        regNumber = StringField()
        address = DictField({
            'value': StringField(),
            'province': StringField(),
            'city': StringField(),
            'district': StringField(),
            'subdistrict': StringField(),
        })
        # 迁址客群企业
        isLeaseExpireEnterprise = IntegerField()  # 租赁临期企业
        isStaffExpandEnterprise = IntegerField()  # 人员扩张企业
        isDiffAreaExpandEnterprise = IntegerField()  # 异址扩张企业
        isDiffAreaWinBidEnterprise = IntegerField()  # 异地中标企业
        isLegalRpAlterEnterprise = IntegerField()  # 法人变更企业

        # 迁址客群企业排序得分
        relocationScore = IntegerField()
        relocationRecommendReason = ListField(StringField())  # 潜在搬迁推荐理由
        relocationRecommendReasonCount = IntegerField()  # 潜在搬迁推荐理由数量

        # 迁址标签
        nYearLeaseAboutToExpire = IntegerField()  # 租赁到期（1年、2年、3年、4年、5年）
        isStaffExpandIn3Month = IntegerField()  # 3个月内人员扩张
        isStaffExpandIn6Month = IntegerField()  # 6个月内人员扩张
        isStaffExpandIn12Month = IntegerField()  # 12个月内人员扩张
        recent3MonthExpandCities = ListField(StringField())  # 3个月内扩张城市信息列表
        recent6MonthExpandCities = ListField(StringField())  # 6个月内扩张城市信息列表
        recent12MonthExpandCities = ListField(StringField())  # 12个月内扩张城市信息列表
    """
    COL_NAME = 'potential_relocation_group'

    class Field:
        _id = '_id'
        name = 'name'
        socialCreditCode = 'socialCreditCode'
        regNumber = 'regNumber'
        address = 'address'
        # 迁址客群企业
        isLeaseExpireEnterprise = 'isLeaseExpireEnterprise'  # 租赁临期企业
        isStaffExpandEnterprise = 'isStaffExpandEnterprise'  # 人员扩张企业
        isDiffAreaExpandEnterprise = 'isDiffAreaExpandEnterprise'  # 异址扩张企业
        isDiffAreaWinBidEnterprise = 'isDiffAreaWinBidEnterprise'  # 异地中标企业
        isLegalRpAlterEnterprise = 'isLegalRpAlterEnterprise'  # 法人变更企业

        # 迁址客群企业排序得分
        relocationScore = 'relocationScore'
        relocationRecommendReason = 'relocationRecommendReason'  # 潜在搬迁推荐理由
        relocationRecommendReasonCount = 'relocationRecommendReasonCount'  # 潜在搬迁推荐理由数量

        # 迁址标签
        nYearLeaseAboutToExpire = 'nYearLeaseAboutToExpire'  # 租赁到期（1年、2年、3年、4年、5年）
        isStaffExpandIn3Month = 'isStaffExpandIn3Month'  # 3个月内人员扩张
        isStaffExpandIn6Month = 'isStaffExpandIn6Month'  # 6个月内人员扩张
        isStaffExpandIn12Month = 'isStaffExpandIn12Month'  # 12个月内人员扩张
        recent3MonthExpandCities = 'recent3MonthExpandCities'  # 3个月内扩张城市信息列表
        recent6MonthExpandCities = 'recent6MonthExpandCities'  # 6个月内扩张城市信息列表
        recent12MonthExpandCities = 'recent12MonthExpandCities'  # 12个月内扩张城市信息列表
