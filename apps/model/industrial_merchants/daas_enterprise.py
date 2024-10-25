from apps.model.base import Base


class DaasEnterprise(Base):
    """
        _id = StringField()
        name = StringField()
        socialCreditCode = StringField()
        regNumber = StringField()
        legalRepresentative = StringField()
        foundTime = StringField()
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
        # 招商画像
        innovationAbility = DictField({  # 创新能力各项指标
            'inventionPatentGrade': StringField(),  # 发明专利评级
            'patentGrowthRateGrade': StringField(),  # 专利增速评级
            'patentLayoutGrade': StringField(),  # 专利布局评级
            'techQualificationGrade': StringField(),  # 技术资质评级
            'industrialLayoutGrade': StringField(),  # 产业布局评级
            'industryReputationGrade': StringField(),  # 行业声望评级
        })
        innovationAbilityGrade = StringField()  # 创新能力综合评级（默认权重比例）
        innovationAbilityScore = FloatField()  # 创新能力综合评分（默认权重比例）
        # 规模标签
        enterpriseSize = StringField()  # 企业规模：大中小微型企业
        isAboveScaleIndustry = IntegerField()  # 是否规模以上工业
        isAboveScaleService = IntegerField()  # 是否规模以上服务业
        isAboveScaleWholesaleRetail = IntegerField()  # 是否规模以上批发和零售业
        isAboveScaleAccommodationCatering = IntegerField()  # 是否规模以上住宿和餐饮业
        # 招商标签
        nYearLeaseAboutToExpire = IntegerField()  # 租赁到期（1年、2年、3年、4年、5年）
        isStaffExpandIn3Month = IntegerField()  # 3个月内人员扩张
        isStaffExpandIn6Month = IntegerField()  # 6个月内人员扩张
        isStaffExpandIn12Month = IntegerField()  # 12个月内人员扩张
        isFoundSubsidiaryIn3Month = IntegerField()  # 3个月内开设子公司
        isCancelSubsidiaryIn3Month = IntegerField()  # 3个月内注销子公司
        isFoundBranchIn3Month = IntegerField()  # 3个月内开设分公司
        isCancelBranchIn3Month = IntegerField()  # 3个月内注销分公司
        isExpandNewCityIn3Month = IntegerField()  # 3个月内新增城市
        isExpandNewCityIn6Month = IntegerField()  # 6个月内新增城市
        isExpandNewCityIn12Month = IntegerField()  # 12个月内新增城市
        isNewFinancingIn3Month = IntegerField()  # 3个月内新增融资
        isNewFinancingIn6Month = IntegerField()  # 6个月内新增融资
        isNewFinancingIn12Month = IntegerField()  # 12个月内新增融资
        isDiffAreaWinBidIn3Month = IntegerField()  # 3个月内异地中标
        isDiffAreaWinBidIn6Month = IntegerField()  # 6个月内异地中标
        isDiffAreaWinBidIn12Month = IntegerField()  # 12个月内异地中标
        isLegalRpAlterIn3Month = IntegerField()  # 近3个月法人变更
        isLegalRpAlterIn6Month = IntegerField()  # 近6个月法人变更
        isLegalRpAlterIn12Month = IntegerField()  # 近12个月法人变更
        qualificationIn6MonthList = ListField(StringField())  # 近6个月入选榜单列表
        qualificationIn12MonthList = ListField(StringField())  # 近12个月入选榜单列表
        isRegCapInc30PercentIn1Month = IntegerField()  # 近1个月注册资本增加30%以上
        isRegCapInc30PercentIn3Month = IntegerField()  # 近3个月注册资本增加30%以上
        isRegCapDec30PercentIn1Month = IntegerField()  # 近1个月注册资本减少30%以上
        isRegCapDec30PercentIn3Month = IntegerField()  # 近3个月注册资本减少30%以上
        isNewTrademarkIn1Month = IntegerField()  # 近1个月新增商标
        isNewTrademarkIn3Month = IntegerField()  # 近3个月新增商标
        isRegAddressAlterIn1Month = IntegerField()  # 近1个月注册地址变更
        isRegAddressAlterIn3Month = IntegerField()  # 近3个月注册地址变更
    """
    COL_NAME = 'daas_enterprise'

    class Field:
        _id = '_id'
        name = 'name'  # 企业名称
        socialCreditCode = 'socialCreditCode'  # 统一社会信用代码
        regNumber = 'regNumber'  # 注册号
        legalRepresentative = 'legalRepresentative'  # 法人代表
        foundTime = 'foundTime'  # 成立日期
        regCapital = 'regCapital'  # 注册资本
        address = 'address'  # 地址
        # 招商画像
        innovationAbility = 'innovationAbility'  # 创新能力各项指标
        innovationAbilityGrade = 'innovationAbilityGrade'  # 创新能力综合评级
        innovationAbilityScore = 'innovationAbilityScore'  # 创新能力综合评分
        # 规模标签
        enterpriseSize = 'enterpriseSize'  # 企业规模：大中小微型企业
        isAboveScaleIndustry = 'isAboveScaleIndustry'  # 是否规模以上工业
        isAboveScaleService = 'isAboveScaleService'  # 是否规模以上服务业
        isAboveScaleWholesaleRetail = 'isAboveScaleWholesaleRetail'  # 是否规模以上批发和零售业
        isAboveScaleAccommodationCatering = 'isAboveScaleAccommodationCatering'  # 是否规模以上住宿和餐饮业
        # 招商标签
        nYearLeaseAboutToExpire = 'nYearLeaseAboutToExpire'  # 租赁到期（1年、2年、3年、4年、5年）
        isStaffExpandIn3Month = 'isStaffExpandIn3Month'  # 3个月内人员扩张
        isStaffExpandIn6Month = 'isStaffExpandIn6Month'  # 6个月内人员扩张
        isStaffExpandIn12Month = 'isStaffExpandIn12Month'  # 12个月内人员扩张
        isFoundSubsidiaryIn3Month = 'isFoundSubsidiaryIn3Month'  # 3个月内开设子公司
        isCancelSubsidiaryIn3Month = 'isCancelSubsidiaryIn3Month'  # 3个月内注销子公司
        isFoundBranchIn3Month = 'isFoundBranchIn3Month'  # 3个月内开设分公司
        isCancelBranchIn3Month = 'isCancelBranchIn3Month'  # 3个月内注销分公司
        isExpandNewCityIn3Month = 'isExpandNewCityIn3Month'  # 3个月内新增城市
        isExpandNewCityIn6Month = 'isExpandNewCityIn6Month'  # 6个月内新增城市
        isExpandNewCityIn12Month = 'isExpandNewCityIn12Month'  # 12个月内新增城市
        isNewFinancingIn3Month = 'isNewFinancingIn3Month'  # 3个月内新增融资
        isNewFinancingIn6Month = 'isNewFinancingIn6Month'  # 6个月内新增融资
        isNewFinancingIn12Month = 'isNewFinancingIn12Month'  # 12个月内新增融资
        isDiffAreaWinBidIn3Month = 'isDiffAreaWinBidIn3Month'  # 3个月内异地中标
        isDiffAreaWinBidIn6Month = 'isDiffAreaWinBidIn6Month'  # 6个月内异地中标
        isDiffAreaWinBidIn12Month = 'isDiffAreaWinBidIn12Month'  # 12个月内异地中标
        isLegalRpAlterIn3Month = 'isLegalRpAlterIn3Month'  # 近3个月法人变更
        isLegalRpAlterIn6Month = 'isLegalRpAlterIn6Month'  # 近6个月法人变更
        isLegalRpAlterIn12Month = 'isLegalRpAlterIn12Month'  # 近12个月法人变更
        qualificationIn6MonthList = 'qualificationIn6MonthList'  # 近6个月入选榜单列表
        qualificationIn12MonthList = 'qualificationIn12MonthList'  # 近12个月入选榜单列表
        isRegCapInc30PercentIn1Month = 'isRegCapInc30PercentIn1Month'  # 近1个月注册资本增加30%以上
        isRegCapInc30PercentIn3Month = 'isRegCapInc30PercentIn3Month'  # 近3个月注册资本增加30%以上
        isRegCapDec30PercentIn1Month = 'isRegCapDec30PercentIn1Month'  # 近1个月注册资本减少30%以上
        isRegCapDec30PercentIn3Month = 'isRegCapDec30PercentIn3Month'  # 近3个月注册资本减少30%以上
        isNewTrademarkIn1Month = 'isNewTrademarkIn1Month'  # 近1个月新增商标
        isNewTrademarkIn3Month = 'isNewTrademarkIn3Month'  # 近3个月新增商标
        isRegAddressAlterIn1Month = 'isRegAddressAlterIn1Month'  # 近1个月注册地址变更
        isRegAddressAlterIn3Month = 'isRegAddressAlterIn3Month'  # 近3个月注册地址变更
