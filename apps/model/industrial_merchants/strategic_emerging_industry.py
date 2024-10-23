from apps.model.base import Base


class StrategicEmergingIndustry(Base):
    """
    _id = StringField()
    name = StringField()
    socialCreditCode = StringField()
    regNumber = StringField()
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
    strategicEmergingIndustry = ListField(DictField({  # 战略新兴产业链
        "domain": StringField(),  # 新一代信息技术产业、高端装备制造产业、新材料产业、生物产业、新能源汽车产业、新能源产业、节能环保产业、数字创意产业、相关服务业等9大领域
        "domainCode": StringField(),
        "first": StringField(),  # 一级分类
        "firstCode": StringField(),   # 一级分类代码
        "second": StringField(),  # 二级分类
        "secondCode": StringField(),   # 二级分类代码
        "third": StringField(),  # 三级分类
        "thirdCode": StringField(),   # 三级分类代码
        "fourth": StringField(),  # 四级分类
        "fourthCode": StringField(),   # 四级分类代码
    }))
    """
    COL_NAME = 'strategic_emerging_industry'

    class Field:
        _id = '_id'
        name = 'name'  # 企业名称
        socialCreditCode = 'socialCreditCode'  # 统一社会信用代码
        regNumber = 'regNumber'  # 注册号
        regCapital = 'regCapital'
        address = 'address'
        foundTime = 'foundTime'
        strategicEmergingIndustry = 'strategicEmergingIndustry'
