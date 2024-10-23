from apps.model.base import Base


class OffsiteOfficeGroup(Base):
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

        activeProvince = ListField(StringField())  # 活跃地址_省
        activeCity = ListField(StringField())  # 活跃地址_市
        activeDistrict = ListField(StringField())  # 活跃地址_区
        activeCityDistrict = ListField(StringField())  # 活跃地址_市+区（产品的展示用）
        regAddressProvinceNotActive = IntegerField()  # 注册地址_省不在活跃地址_省内
        regAddressCityNotActive = IntegerField()  # 注册地址_市不在活跃地址_市内
        regAddressDistrictNotActive = IntegerField()  # 注册地址_区不在活跃地址_区内

        isNationwideLayout = IntegerField()  # 全国布局
        isProductionIntegration = IntegerField()  # 产研一体
        isProductionSeparation = IntegerField()  # 产研分离
    """
    COL_NAME = 'offsite_office_group'

    class Field:
        _id = '_id'
        name = 'name'
        socialCreditCode = 'socialCreditCode'
        regNumber = 'regNumber'
        legalRepresentative = 'legalRepresentative'
        regCapital = 'regCapital'
        address = 'address'
        foundTime = 'foundTime'

        activeProvince = 'activeProvince'  # 活跃地址_省
        activeCity = 'activeCity'  # 活跃地址_市
        activeDistrict = 'activeDistrict'  # 活跃地址_区
        activeCityDistrict = 'activeCityDistrict'  # 活跃地址_市+区（产品的展示用）
        regAddressProvinceNotActive = 'regAddressProvinceNotActive'  # 注册地址_省不在活跃地址_省内
        regAddressCityNotActive = 'regAddressCityNotActive'  # 注册地址_市不在活跃地址_市内
        regAddressDistrictNotActive = 'regAddressDistrictNotActive'  # 注册地址_区不在活跃地址_区内

        isNationwideLayout = 'isNationwideLayout'  # 全国布局
        isProductionIntegration = 'isProductionIntegration'  # 产研一体
        isProductionSeparation = 'isProductionSeparation'  # 产研分离
