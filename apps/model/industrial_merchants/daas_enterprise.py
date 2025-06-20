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
        enterpriseStrength = DictField({  # 企业实力各项指标
            'businessStrengthScore': FloatField(),  # 经营实力得分
            'technicalStrengthScore': FloatField(),  # 技术实力得分
            'equityFinancingScore': FloatField(),  # 股权融资得分
            'biddingWinningScore': FloatField(),  # 中标情况得分
            'enterpriseCreditScore': FloatField(),  # 信用情况得分
            'newsPublicOpinionScore': FloatField(),  # 新闻舆情的分
        })
        enterpriseStrengthScore = FloatField()  # 企业实力综合得分（默认权重比例）
        enterpriseStrengthGrade = StringField()  # 企业实力综合评级（默认权重比例）
        relocationMotivation = DictField({  # 迁址动力各项指标
            'officeAddressGrade': StringField(),  # 办公地址评级
            'financingGrade': StringField(),  # 企业融资评级
            'staffGrowthGrade': StringField(),  # 人员增长评级
            'marketExpandGrade': StringField(),  # 市场扩张评级
            'biddingWinningGrade': StringField(),  # 项目中标评级
            'enterpriseAlterGrade': StringField(),  # 工商变更评级
            'leaseExpireGrade': StringField(),  # 临期租约评级
        })
        relocationMotivationGrade = StringField()  # 迁址动力综合评级（默认权重比例）
        relocationMotivationScore = FloatField()  # 迁址动力综合评分（默认权重比例）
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
        # 资质标签
        qualificationTagList = ListField(DictField({
            'type': StringField(),  # 荣誉资质类型
            'level': StringField(),  # 级别
            'url': StringField(),  # 来源
            'publishDate': StringField(),  # 发布日期
            'year': IntegerField(),  # 榜单年份
            'agency': StringField(),  # 发布机构
        }))
        isHighTechEnterprise = IntegerField()  # 是否高新企业
        highTechIndustryList = ListField(StringField())  # 高新企业行业分类
        isInnovativeSMEnterprise = IntegerField()  # 是否创新型中小企业
        isTechInnovationEnterprise = IntegerField()  # 是否技术创新示范企业
        # 榜单标签
        isSpecializedAndNew = IntegerField()  # 专精特新中小企业
        isSpecializedAndNewGiant = IntegerField()  # 专精特新小巨人
        isUnicornEnterprise = IntegerField()  # 独角兽企业
        isGazelleEnterprise = IntegerField()  # 瞪羚企业
        isTopEnterprise = IntegerField()  # 500强企业（世界500强/中国500强）
        isTopEnterpriseChina = IntegerField()  # 中国500强
        isTopEnterpriseGlobal = IntegerField()  # 世界500强
        isManufacturing500 = IntegerField()  # 制造业500强
        isFactory500 = IntegerField()  # 是否制造业民营500强
        isPrivate500 = IntegerField()  # 是否民营500强
        isTopEconomic500 = IntegerField()  # 是否中国新经济企业500强
        isGreenFactory = IntegerField()  # 是否绿色工厂
        isGreenProduct = IntegerField()  # 是否绿色产品设计
        isManufacturingChamp = IntegerField()  # 是否制造业单项冠军
        isTechInnovateModel = IntegerField()  # 是否技术创新示范企业
        isEnterpriseTechCenter = IntegerField()  # 是否企业技术中心
        isEaglet = IntegerField()  # 是否雏鹰
        isMakerSpace = IntegerField()  # 是否众创空间
        isTechnologySMEs = IntegerField()  # 是否科技型中小企业
        # 榜单明细
        # 500强
        f500PublishList = ListField(DictField({
            'institution': StringField(),  # 发布单位
            'url': StringField(),  # 榜单链接
            'topsource': StringField(),  # 榜单名称
            'topyear': IntegerField(),  # 榜单年份
            'level': StringField(),  # 榜单级别
            'rank': IntegerField(),  # 榜单排名
        }))
        # 制造业500强
        manufacturing500PublishList = ListField(DictField({
            'institution': StringField(),  # 发布单位
            'url': StringField(),  # 榜单链接
            'topsource': StringField(),  # 榜单名称
            'topyear': IntegerField(),  # 榜单年份
            'level': StringField(),  # 榜单级别
            'rank': IntegerField(),  # 榜单排名
        }))
        # 民营制造业500强
        factory500PublishList = ListField(DictField({
            'institution': StringField(),  # 发布单位
            'url': StringField(),  # 榜单链接
            'topsource': StringField(),  # 榜单名称
            'topyear': IntegerField(),  # 榜单年份
            'level': StringField(),  # 榜单级别
            'rank': IntegerField(),  # 榜单排名
        }))
        # 民营500强
        private500PublishList = ListField(DictField({
            'institution': StringField(),  # 发布单位
            'url': StringField(),  # 榜单链接
            'topsource': StringField(),  # 榜单名称
            'topyear': IntegerField(),  # 榜单年份
            'level': StringField(),  # 榜单级别
            'rank': IntegerField(),  # 榜单排名
        }))
        # 中国新经济企业500强
        topNewEconomicPublishList = ListField(DictField({
            'institution': StringField(),  # 发布单位
            'url': StringField(),  # 榜单链接
            'topsource': StringField(),  # 榜单名称
            'topyear': IntegerField(),  # 榜单年份
            'level': StringField(),  # 榜单级别
            'rank': IntegerField(),  # 榜单排名
        }))
        # 规模标签
        isMicroEnterprise = IntegerField()  # 小微企业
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
        enterpriseStrength = 'enterpriseStrength'  # 企业实力各项指标
        enterpriseStrengthScore = 'enterpriseStrengthScore'  # 企业实力综合得分（默认权重比例）
        enterpriseStrengthGrade = 'enterpriseStrengthGrade'  # 企业实力综合评级（默认权重比例）
        relocationMotivation = 'relocationMotivation'  # 迁址动力各项指标
        relocationMotivationGrade = 'relocationMotivationGrade'  # 迁址动力综合评级（默认权重比例）
        relocationMotivationScore = 'relocationMotivationScore'  # 迁址动力综合评分（默认权重比例）
        innovationAbility = 'innovationAbility'  # 创新能力各项指标
        innovationAbilityGrade = 'innovationAbilityGrade'  # 创新能力综合评级
        innovationAbilityScore = 'innovationAbilityScore'  # 创新能力综合评分
        # 资质标签
        qualificationTagList = 'qualificationTagList'
        isHighTechEnterprise = 'isHighTechEnterprise'  # 是否高新企业
        highTechIndustryList = 'highTechIndustryList'  # 高新企业行业分类
        isInnovativeSMEnterprise = 'isInnovativeSMEnterprise'  # 是否创新型中小企业
        isTechInnovationEnterprise = 'isTechInnovationEnterprise'  # 是否技术创新示范企业
        # 榜单标签
        isSpecializedAndNew = 'isSpecializedAndNew'  # 专精特新中小企业
        isSpecializedAndNewGiant = 'isSpecializedAndNewGiant'  # 专精特新小巨人
        isUnicornEnterprise = 'isUnicornEnterprise'  # 独角兽企业
        isGazelleEnterprise = 'isGazelleEnterprise'  # 瞪羚企业
        isTopEnterprise = 'isTopEnterprise'  # 500强企业（世界500强/中国500强）
        isTopEnterpriseChina = 'isTopEnterpriseChina'  # 中国500强
        isTopEnterpriseGlobal = 'isTopEnterpriseGlobal'  # 世界500强
        isManufacturing500 = 'isManufacturing500'  # 制造业500强
        isFactory500 = 'isFactory500'  # 是否制造业民营500强
        isPrivate500 = 'isPrivate500'  # 是否民营500强
        isTopEconomic500 = 'isTopEconomic500'  # 是否中国新经济企业500强
        isGreenFactory = 'isGreenFactory'  # 是否绿色工厂
        isGreenProduct = 'isGreenProduct'  # 是否绿色产品设计
        isManufacturingChamp = 'isManufacturingChamp'  # 是否制造业单项冠军
        isTechInnovateModel = 'isTechInnovateModel'  # 是否技术创新示范企业
        isEnterpriseTechCenter = 'isEnterpriseTechCenter'  # 是否企业技术中心
        isEaglet = 'isEaglet'  # 是否雏鹰
        isMakerSpace = 'isMakerSpace'  # 是否众创空间
        isTechnologySMEs = 'isTechnologySMEs'  # 是否科技型中小企业
        # 榜单明细
        # 500强
        f500PublishList = 'f500PublishList'
        # 制造业500强
        manufacturing500PublishList = 'manufacturing500PublishList'
        # 民营制造业500强
        factory500PublishList = 'factory500PublishList'
        # 民营500强
        private500PublishList = 'private500PublishList'
        # 中国新经济企业500强
        topNewEconomicPublishList = 'topNewEconomicPublishList'
        # 规模标签
        isMicroEnterprise = 'isMicroEnterprise'  # 小微企业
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
