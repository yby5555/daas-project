from apps.model.base import Base


class Qualification(Base):
    """
    _id = StringField()
    qualificationClasses = StringField()  # 企业资质分类类型
    qualificationType = StringField()  # 资质类型
    qualificationLevel = StringField()  # 资质级别
    publishYear = IntegerField()  # 发布年份
    publishDate = StringField()  # 发布日期
    agency = StringField()  # 发布单位
    greenProducts = StringField()  # 绿色设计产品
    highTechIndustryList = ListField(StringField())  # 高新行业分类

    nameId = StringField()  # 企业id
    name = StringField()  # 企业名
    socialCreditCode = StringField()  # 统一社会信用代码
    regNumber = StringField()  # 注册号
    """
    COL_NAME = 'qualification'

    class Field:
        _id = '_id'
        qualificationClasses = 'qualificationClasses'  # 企业资质分类类型
        qualificationType = 'qualificationType'  # 资质类型
        qualificationLevel = 'qualificationLevel'  # 资质级别
        publishYear = 'publishYear'  # 发布年份
        publishDate = 'publishDate'  # 发布日期
        agency = 'agency'  # 发布单位
        greenProducts = 'greenProducts'  # 绿色设计产品
        highTechIndustryList = 'highTechIndustryList'  # 高新行业分类

        name = 'name'  # 企业名称
        nameId = 'nameId'  # 企业id
        socialCreditCode = 'socialCreditCode'  # 统一社会信用代码
        regNumber = 'regNumber'  # 注册号
