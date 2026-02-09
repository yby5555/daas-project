# -*- coding: utf-8 -*-
"""
    automobile_spider.py
    ~~~~~~~

    车辆爬虫表

    :author: YBY
    :copyright: (c) 2025, Tungee
    :date created: 2025-01-06
    :python version: 3.8
"""
from apps.model.base import KuanghuInnerBase



class SpiderCarBrand(KuanghuInnerBase):


    COL_NAME = 'CarBrand'
    class Field:
        _id = '_id'  # str-源加品牌名生成的唯一标识符
        update_time = 'update_time'  # datetime-数据采集时间

        name = 'name'  # str-汽车品牌名称
        logo = 'logo'  # str-汽车品牌logo
        logoLink = 'logoLink'  # str-汽车品牌logo链接
        desc = 'desc'  # str-品牌简称
        url = 'url'  # str-品牌详情页链接
        source = 'source'  # str-数据来源

        brandType = 'brandType'  # list of str-品牌厂商类型
        JVBrandId = 'JVBrandId'  # str-合资品牌_id
        JVBrandName = 'JVBrandName'  # str-合资品牌名称
        JVBrandEnName = 'JVBrandEnName'  # str-合资品牌英文名称
        JVBrandLogo = 'JVBrandLogo'  # str-合资品牌logo
        JVBrandLogoUrl = 'JVBrandLogoUrl'  # str-合资品牌logo链接
        JVBrandDesc = 'JVBrandDesc'  # str-合资品牌简介
        available = 'available'  # list of dict-在售车型列表，每个元素包含url（汽车详情链接）、Id（汽车映射Id）、IdSource（映射来源）
        notAvailable = 'notAvailable'  # list of dict-停售/未售车型列表，格式同available
        historySales = 'historySales'  # list of dict-历史销量数据
        brandDistributorList = 'brandDistributorList'
        brandCountry = 'brandCountry' #国家
        manufacturerCompany = 'manufacturerCompany' #企业主体
        manufacturerCompanyId = 'manufacturerCompanyId'#主体id
        brandHomepage = 'brandHomepage' #官网


class SpiderCarModel(KuanghuInnerBase):
    COL_NAME = 'CarModel'
    class Field:
        _id = '_id'  # str-源加汽车名称生成的唯一标识符
        update_time = 'update_time'  # datetime-数据采集时间

        # 业务字段
        carBrandName = 'carBrandName'  # str-品牌厂商名称
        carBrandID = 'carBrandID'  # str-品牌厂商ID
        name = 'name'  # str-车型名称
        status = 'status'  # str-车型状态
        source = 'source'  # str-数据来源
        price = 'price'  # dict-价格区间
        img = 'img'  # str-图片oss
        imgLink = 'imgLink'  # str-图片链接
        historySales = 'historySales'  # list of dict-历史销量数据
        carModelList = 'carModelList'  # list-车款列表
        manufacturer = 'manufacturer'  # str-厂商
        level = 'level'  # str-车型级别
        launchDate = 'launchDate'  # str-上市时间
        baseBrand = 'baseBrand'  # str-父品牌
        url = 'url'  # str-链接
        nameId = 'nameId' #厂商ID
        newCarBrandName = 'newCarBrandName' #厂商名称
        nameIdSource = 'nameIdSource'



class SpiderCarTrim(KuanghuInnerBase):
    COL_NAME = 'CarTrim'
    class Field:
        _id = '_id'  #str-源加车款id
        update_time = 'update_time'  # datetime-数据采集时间

        # 业务字段
        carBrandID = 'carBrandID'  # str-品牌厂商id
        carBrandName = 'carBrandName'  # str-品牌厂商名称
        carModelId = 'carModelId'  # str—车型id
        carModelName = 'carModelName'  # str-车型名称
        energyType = 'energyType'  # str-能源类型
        level = 'level'  # dict-车型类别
        msgList = 'msgList'  # list of dict-车款信息列表
        name = 'name'  # str-车款名称
        price = 'price'  # dict-厂商指导价
        publishTime = 'publishTime'  # list-上市时间


class SpiderDistributor(KuanghuInnerBase):
    COL_NAME = 'Distributor'
    class Field:
        _id = '_id'  # str-源加网站经销商id生成的唯一标识符
        update_time = 'update_time'  # datetime-数据采集时间

        # 业务字段
        name = 'name'  # str-经销商名称
        nameId = 'nameId'  # str-经销商对应库内_id
        storeName = 'storeName'  # str-门店名称
        BrandList = 'BrandList'  # list-所属品牌厂商id列表
        coreBrand = 'coreBrand'  # list of dict-核心品牌信息
        type = 'type'  # str-经销类型
        industryType = 'industryType'  # str-所属行业
        hasHall = 'hasHall'  # str-有无展厅
        license = 'license'  # str-营业执照oss
        province = 'province'  # str-省份
        city = 'city'  # str-城市
        district = 'district'  # str-区
        address = 'address'  # str-地址
        phone = 'phone'  # list-电话列表
        hotModelsList = 'hotModelsList'  # list of dict-热销车型列表
        url = 'url'  # str-详情页链接
        source = 'source'  # str-数据来源
        businessDistrict = 'businessDistrict'#商圈名称
        businessDistrictId = 'businessDistrictId' #str-商圈ID
        businessType = 'businessType' #str-商圈类型
        businessMonthFootTraffic = 'businessMonthFootTraffic' #int-月均客流量
        EnterpriseEntity = 'EnterpriseEntity' #str-企业主体
        EnterpriseEntityId = 'EnterpriseEntityId' #str-企业主体ID
        lat = 'lat' #经度
        lng = 'lng' #纬度
        Revenue = 'Revenue'


class SpiderCarStatistics(KuanghuInnerBase):
    COL_NAME = 'CarStatistics'
    class Field:
        _id = '_id'
        nameId = 'nameId'
        nameIdSource = 'nameIdSource'
        city = 'city'
        year = 'year'
        type = 'type'
        num = 'num'


class SpiderBusinessDistrict(KuanghuInnerBase):
    COL_NAME = 'businessDistrict'
    class Field:
        _id = '_id'
        address = 'address'
        city = 'city'
        district = 'district'
        footTraffic = 'footTraffic' #人流量
        latitude = 'latitude' #经度
        longitude = 'longitude' #纬度
        name = 'name' #名称
        nearbyHousingPrice = 'nearbyHousingPrice' #旁边房价
        province = 'province'
        type = 'type'
        monthFootTraffic = 'monthFootTraffic' #月均人流量



