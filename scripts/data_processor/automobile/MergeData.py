# -*- coding: utf-8 -*-
"""
    MergeData.py
    ~~~~~~~

    # 执行命令
    python -m scripts.data_processor.automobile.MergeData

    :author: YBY
    :copyright: (c) 2025, Tungee
    :date created: 2025-11-27
    :python version: 3.8
"""

from datetime import date

import numpy as np
import pandas as pd
from pymongo import UpdateOne, InsertOne

from apps.model.automobile.business_district import BusinessDistrict
from apps.model.automobile.car_model import CarModel
from apps.model.automobile.car_statistics import CarStatistics
from apps.model.automobile.car_trim import CarTrim
from apps.model.automobile.dealer import Dealer
from apps.model.automobile.manufacturer import Manufacturer

from apps.model.automobile.automobile_spider import (
    SpiderCarTrim,
    SpiderDistributor,
    SpiderCarBrand,
    SpiderCarModel,
    SpiderCarStatistics, SpiderBusinessDistrict
)
# from apps.model.enterprise_search import Enterprise
from apps.utils.id_helper import la_id_to_name_id

# from scripts.data_processor.agricultural.until.price_utils import _fill_missing_prices, _to_float_or_none

BATCH_SIZE = 100
city_to_province = {
    "北京": "北京市",
    "长春": "吉林省",
    "长沙": "湖南省",
    "成都": "四川省",
    "重庆": "重庆市",
    "福州": "福建省",
    "广州": "广东省",
    "贵阳": "贵州省",
    "哈尔滨": "黑龙江省",
    "海口": "海南省",
    "杭州": "浙江省",
    "合肥": "安徽省",
    "呼和浩特": "内蒙古自治区",
    "济南": "山东省",
    "昆明": "云南省",
    "兰州": "甘肃省",
    "拉萨": "西藏自治区",
    "南昌": "江西省",
    "南京": "江苏省",
    "南宁": "广西壮族自治区",
    "上海": "上海市",
    "沈阳": "辽宁省",
    "石家庄": "河北省",
    "太原": "山西省",
    "天津": "天津市",
    "武汉": "湖北省",
    "乌鲁木齐": "新疆维吾尔自治区",
    "西安": "陕西省",
    "西宁": "青海省",
    "银川": "宁夏回族自治区",
    "郑州": "河南省",
    "阿坝": "四川省",
    "阿克苏": "新疆维吾尔自治区",
    "阿拉善盟": "内蒙古自治区",
    "阿勒泰": "新疆维吾尔自治区",
    "阿里": "西藏自治区",
    "安康": "陕西省",
    "安庆": "安徽省",
    "鞍山": "辽宁省",
    "安顺": "贵州省",
    "安阳": "河南省",
    "澳门": "澳门",
    "白城": "吉林省",
    "百色": "广西壮族自治区",
    "白山": "吉林省",
    "白银": "甘肃省",
    "保定": "河北省",
    "宝鸡": "陕西省",
    "保山": "云南省",
    "包头": "内蒙古自治区",
    "巴彦淖尔": "内蒙古自治区",
    "巴音郭楞": "新疆维吾尔自治区",
    "巴中": "四川省",
    "北海": "广西壮族自治区",
    "蚌埠": "安徽省",
    "本溪": "辽宁省",
    "毕节": "贵州省",
    "滨州": "山东省",
    "博乐": "新疆维吾尔自治区",
    "亳州": "安徽省",
    "沧州": "河北省",
    "常德": "湖南省",
    "昌都": "西藏自治区",
    "昌吉": "新疆维吾尔自治区",
    "长治": "山西省",
    "常州": "江苏省",
    "朝阳": "辽宁省",
    "潮州": "广东省",
    "承德": "河北省",
    "郴州": "湖南省",
    "赤峰": "内蒙古自治区",
    "池州": "安徽省",
    "崇左": "广西壮族自治区",
    "楚雄": "云南省",
    "滁州": "安徽省",
    "大理": "云南省",
    "大连": "辽宁省",
    "丹东": "辽宁省",
    "儋州": "海南省",
    "大庆": "黑龙江省",
    "大同": "山西省",
    "大兴安岭": "黑龙江省",
    "达州": "四川省",
    "德宏": "云南省",
    "德阳": "四川省",
    "德州": "山东省",
    "定西": "甘肃省",
    "迪庆": "云南省",
    "东莞": "广东省",
    "东营": "山东省",
    "鄂尔多斯": "内蒙古自治区",
    "恩施": "湖北省",
    "鄂州": "湖北省",
    "防城港": "广西壮族自治区",
    "佛山": "广东省",
    "抚顺": "辽宁省",
    "阜新": "辽宁省",
    "阜阳": "安徽省",
    "抚州": "江西省",
    "甘南": "甘肃省",
    "赣州": "江西省",
    "甘孜": "四川省",
    "广安": "四川省",
    "广元": "四川省",
    "贵港": "广西壮族自治区",
    "桂林": "广西壮族自治区",
    "果洛": "青海省",
    "固原": "宁夏回族自治区",
    "海北": "青海省",
    "海东": "青海省",
    "海南": "青海省",
    "海西": "青海省",
    "哈密": "新疆维吾尔自治区",
    "邯郸": "河北省",
    "汉中": "陕西省",
    "鹤壁": "河南省",
    "河池": "广西壮族自治区",
    "鹤岗": "黑龙江省",
    "黑河": "黑龙江省",
    "衡水": "河北省",
    "衡阳": "湖南省",
    "和田": "新疆维吾尔自治区",
    "河源": "广东省",
    "菏泽": "山东省",
    "贺州": "广西壮族自治区",
    "红河": "云南省",
    "淮安": "江苏省",
    "淮北": "安徽省",
    "怀化": "湖南省",
    "淮南": "安徽省",
    "黄冈": "湖北省",
    "黄南": "青海省",
    "黄山": "安徽省",
    "黄石": "湖北省",
    "惠州": "广东省",
    "葫芦岛": "辽宁省",
    "呼伦贝尔": "内蒙古自治区",
    "湖州": "浙江省",
    "金昌": "甘肃省",
    "佳木斯": "黑龙江省",
    "吉安": "江西省",
    "江门": "广东省",
    "焦作": "河南省",
    "嘉兴": "浙江省",
    "嘉峪关": "甘肃省",
    "揭阳": "广东省",
    "吉林省": "吉林省",
    "晋城": "山西省",
    "景德镇": "江西省",
    "荆门": "湖北省",
    "荆州": "湖北省",
    "金华": "浙江省",
    "济宁": "山东省",
    "晋中": "山西省",
    "九江": "江西省",
    "酒泉": "甘肃省",
    "鸡西": "黑龙江省",
    "锦州": "辽宁省",
    "开封": "河南省",
    "喀什": "新疆维吾尔自治区",
    "克拉玛依": "新疆维吾尔自治区",
    "来宾": "广西壮族自治区",
    "廊坊": "河北省",
    "乐山": "四川省",
    "凉山": "四川省",
    "连云港": "江苏省",
    "聊城": "山东省",
    "辽阳": "辽宁省",
    "辽源": "吉林省",
    "丽江": "云南省",
    "临沧": "云南省",
    "临汾": "山西省",
    "临夏": "甘肃省",
    "临沂": "山东省",
    "林芝": "西藏自治区",
    "丽水": "浙江省",
    "六盘水": "贵州省",
    "柳州": "广西壮族自治区",
    "陇南": "甘肃省",
    "龙岩": "福建省",
    "娄底": "湖南省",
    "六安": "安徽省",
    "漯河": "河南省",
    "洛阳": "河南省",
    "泸州": "四川省",
    "吕梁": "山西省",
    "马鞍山": "安徽省",
    "茂名": "广东省",
    "眉山": "四川省",
    "梅州": "广东省",
    "绵阳": "四川省",
    "牡丹江": "黑龙江省",
    "南充": "四川省",
    "南平": "福建省",
    "南通": "江苏省",
    "南阳": "河南省",
    "那曲": "西藏自治区",
    "内江": "四川省",
    "宁波": "浙江省",
    "宁德": "福建省",
    "怒江": "云南省",
    "盘锦": "辽宁省",
    "攀枝花": "四川省",
    "平顶山": "河南省",
    "平凉": "甘肃省",
    "萍乡": "江西省",
    "普洱": "云南省",
    "莆田": "福建省",
    "濮阳": "河南省",
    "黔东南": "贵州省",
    "黔南": "贵州省",
    "黔西南": "贵州省",
    "青岛": "山东省",
    "庆阳": "甘肃省",
    "清远": "广东省",
    "秦皇岛": "河北省",
    "钦州": "广西壮族自治区",
    "齐齐哈尔": "黑龙江省",
    "七台河": "黑龙江省",
    "泉州": "福建省",
    "曲靖": "云南省",
    "衢州": "浙江省",
    "日喀则": "西藏自治区",
    "日照": "山东省",
    "三门峡": "河南省",
    "三明": "福建省",
    "三沙": "海南省",
    "三亚": "海南省",
    "商洛": "陕西省",
    "商丘": "河南省",
    "上饶": "江西省",
    "山南": "西藏自治区",
    "汕头": "广东省",
    "汕尾": "广东省",
    "韶关": "广东省",
    "绍兴": "浙江省",
    "邵阳": "湖南省",
    "深圳": "广东省",
    "十堰": "湖北省",
    "石嘴山": "宁夏回族自治区",
    "双鸭山": "黑龙江省",
    "朔州": "山西省",
    "四平": "吉林省",
    "松原": "吉林省",
    "绥化": "黑龙江省",
    "遂宁": "四川省",
    "随州": "湖北省",
    "宿迁": "江苏省",
    "苏州": "江苏省",
    "宿州": "安徽省",
    "塔城": "新疆维吾尔自治区",
    "泰安": "山东省",
    "台湾": "台湾",
    "泰州": "江苏省",
    "唐山": "河北省",
    "天水": "甘肃省",
    "铁岭": "辽宁省",
    "铜川": "陕西省",
    "通化": "吉林省",
    "通辽": "内蒙古自治区",
    "铜陵": "安徽省",
    "铜仁": "贵州省",
    "吐鲁番": "新疆维吾尔自治区",
    "台州": "浙江省",
    "潍坊": "山东省",
    "威海": "山东省",
    "渭南": "陕西省",
    "文山": "云南省",
    "温州": "浙江省",
    "乌海": "内蒙古自治区",
    "芜湖": "安徽省",
    "乌兰察布": "内蒙古自治区",
    "武威": "甘肃省",
    "无锡": "江苏省",
    "吴忠": "宁夏回族自治区",
    "梧州": "广西壮族自治区",
    "厦门": "福建省",
    "香港": "香港",
    "湘潭": "湖南省",
    "湘西": "湖南省",
    "襄阳": "湖北省",
    "咸宁": "湖北省",
    "咸阳": "陕西省",
    "孝感": "湖北省",
    "锡林郭勒": "内蒙古自治区",
    "兴安盟": "内蒙古自治区",
    "邢台": "河北省",
    "克州": "新疆维吾尔自治区",
    "新乡": "河南省",
    "信阳": "河南省",
    "新余": "江西省",
    "忻州": "山西省",
    "西双版纳": "云南省",
    "宣城": "安徽省",
    "许昌": "河南省",
    "徐州": "江苏省",
    "雅安": "四川省",
    "延安": "陕西省",
    "延边": "吉林省",
    "盐城": "江苏省",
    "阳江": "广东省",
    "阳泉": "山西省",
    "扬州": "江苏省",
    "烟台": "山东省",
    "伊春": "黑龙江省",
    "宜宾": "四川省",
    "宜昌": "湖北省",
    "宜春": "江西省",
    "伊犁": "新疆维吾尔自治区",
    "营口": "辽宁省",
    "鹰潭": "江西省",
    "益阳": "湖南省",
    "榆林": "陕西省",
    "永州": "湖南省",
    "岳阳": "湖南省",
    "玉林": "广西壮族自治区",
    "运城": "山西省",
    "云浮": "广东省",
    "玉树": "青海省",
    "玉溪": "云南省",
    "枣庄": "山东省",
    "张家界": "湖南省",
    "张家口": "河北省",
    "张掖": "甘肃省",
    "漳州": "福建省",
    "湛江": "广东省",
    "肇庆": "广东省",
    "昭通": "云南省",
    "镇江": "江苏省",
    "中山": "广东省",
    "中卫": "宁夏回族自治区",
    "周口": "河南省",
    "舟山": "浙江省",
    "珠海": "广东省",
    "驻马店": "河南省",
    "株洲": "湖南省",
    "淄博": "山东省",
    "自贡": "四川省",
    "资阳": "四川省",
    "遵义": "贵州省",
    "阿拉尔": "新疆维吾尔自治区",
    "白沙黎族自治县": "海南省",
    "保亭黎族苗族自治县": "海南省",
    "北屯": "新疆维吾尔自治区",
    "昌江黎族自治县": "海南省",
    "澄迈县": "海南省",
    "定安县": "海南省",
    "东方": "海南省",
    "胡杨河市": "新疆维吾尔自治区",
    "济源": "河南省",
    "可克达拉": "新疆维吾尔自治区",
    "昆玉": "新疆维吾尔自治区",
    "乐东黎族自治县": "海南省",
    "临高县": "海南省",
    "陵水黎族自治县": "海南省",
    "潜江": "湖北省",
    "琼海": "海南省",
    "琼中黎族苗族自治县": "海南省",
    "神农架": "湖北省",
    "石河子": "新疆维吾尔自治区",
    "双河": "新疆维吾尔自治区",
    "天门": "湖北省",
    "铁门关": "新疆维吾尔自治区",
    "图木舒克": "新疆维吾尔自治区",
    "屯昌县": "海南省",
    "万宁": "海南省",
    "文昌": "海南省",
    "五家渠": "新疆维吾尔自治区",
    "五指山": "海南省",
    "仙桃": "湖北省",
    "新星市": "新疆维吾尔自治区"
}
carModel_dict ={
"小型车": "轿车",
"紧凑型车": "轿车",
"中型车": "轿车",
"中大型车": "轿车",
"大型车": "轿车",
"微面": "面包车",
"微型车": "轿车",
"跑车": "跑车",
"皮卡": "皮卡",
"紧凑型MPV": "MPV",
"中型MPV": "MPV",
"大型MPV": "MPV",
"中大型MPV": "MPV",
"小型SUV": "SUV",
"紧凑型SUV": "SUV",
"中型SUV": "SUV",
"中大型SUV": "SUV",
"大型SUV": "SUV",
"轻型客车": "面包车",
"轻型卡车": "卡车",
"重型卡车": "卡车",
"大型客车": "客车",
"中型卡车": "卡车"
}
Revenue_dict = {
    "1亿-5亿": "1亿以上",
    "10亿以上": "1亿以上",
    "1亿-10亿": "1亿以上",
    "5亿-10亿": "1亿以上",
    "5000万-1亿": "5000万-1亿",
    "1000万-1亿": "5000万-1亿",
    "1000万-5000万": "1000万-5000万",
    "100万-500万": "100万-1000万",
    "500万-1000万": "100万-1000万",
    "100万-1000万": "100万-1000万",
    "10万-50万": "100万以下",
    "1万-5万": "100万以下",
    "100万以下": "100万以下",
    "50万-100万": "100万以下",
    "5万-10万": "100万以下"
}

def clean_dict_data(dict_data):
    """
    清除字典中的空值：
    - 空 dict {}
    - 空 list []
    - 空字符串 "" 或特定字符串 ['null', 'Null', '无', 'None']
    """
    if not isinstance(dict_data, dict):
        return dict_data

    empty_values = {'null', 'Null', '无', 'None', '-', 'NULL'}
    keys_to_delete = []

    for key, value in dict_data.items():
        if isinstance(value, dict) and not value:
            keys_to_delete.append(key)
        elif isinstance(value, list) and not value:
            keys_to_delete.append(key)
        elif isinstance(value, str) and (not value or value in empty_values):
            keys_to_delete.append(key)
        elif not value:
            keys_to_delete.append(key)

    for key in keys_to_delete:
        dict_data.pop(key, None)

    return dict_data


def analyze_car_data(data, year='2025'):
    """
    分析车款数据 （先按25年去统计，后面根据需求修改）
    """
    if not data:
        return None, 0, {}, 0

    # 1. 提取最新的上市日期
    latest_date = max((item.get('launchDate', None) for item in data if item.get('launchDate', None) is not None),
                      default=None)

    # 2. 统计今年上市的数据条数
    current_year = year
    count = sum(1 for item in data if (item.get('launchDate', None) or '').startswith(current_year))

    # 3. 提取价格区间：最小中的最小和最大中的最大
    min_price = min((item.get('price', {}).get('min') for item in data if item.get('price', {}).get('min') is not None),
                    default=None)
    max_price = max((item.get('price', {}).get('max') for item in data if item.get('price', {}).get('max') is not None),
                    default=None)

    # 获取单位（假设所有价格单位相同）
    price_unit = '万'
    # print(data[0])
    # if data and data[0].get('price'):
    #     price_unit = data[0].get('price', {}).get('unit')

    # 创建新的价格字典
    price_range = {}
    if min_price is not None and max_price is not None and price_unit is not None:
        price_range = {
            'min': min_price,
            'max': max_price,
            'unit': price_unit
        }
    total_model_count = sum(len(item.get('carModelList', [])) for item in data)

    return latest_date, count, price_range, total_model_count


def HandleManufacturer(item):
    """
        合成品牌厂商字段

    """
    tmp = {}
    tmp[Manufacturer.Field._id] = item.get(SpiderCarBrand.Field._id)
    tmp[Manufacturer.Field.manufacturerName] = item.get(SpiderCarBrand.Field.name)
    tmp[Manufacturer.Field.manufacturerLogo] = item.get(SpiderCarBrand.Field.logo)
    tmp[Manufacturer.Field.manufacturerIntroduction] = item.get(SpiderCarBrand.Field.desc)
    tmp[Manufacturer.Field.manufacturerTypeList] = item.get(SpiderCarBrand.Field.brandType)
    tmp[Manufacturer.Field.jointVentureBrandId] = item.get(SpiderCarBrand.Field.JVBrandId)
    tmp[Manufacturer.Field.jointVentureBrandName] = item.get(SpiderCarBrand.Field.JVBrandName)
    tmp[Manufacturer.Field.jointVentureBrandEnName] = item.get(SpiderCarBrand.Field.JVBrandEnName)
    tmp[Manufacturer.Field.jointVentureBrandLogo] = item.get(SpiderCarBrand.Field.JVBrandLogo)
    tmp[Manufacturer.Field.jointVentureBrandIntroduction] = item.get(SpiderCarBrand.Field.JVBrandDesc)
    tmp[Manufacturer.Field.onSaleCarModelIdList] = item.get(SpiderCarBrand.Field.available)
    tmp[Manufacturer.Field.offSaleCarModelIdList] = item.get(SpiderCarBrand.Field.notAvailable)
    tmp[Manufacturer.Field.nationalHistoricalSalesList] = item.get(SpiderCarBrand.Field.historySales)
    tmp[Manufacturer.Field.brandStoreList] = item.get(SpiderCarBrand.Field.brandDistributorList)

    tmp[Manufacturer.Field.manufacturerCompany] = item.get(SpiderCarBrand.Field.manufacturerCompany)
    tmp[Manufacturer.Field.manufacturerCompanyId] = item.get(SpiderCarBrand.Field.manufacturerCompanyId)
    tmp[Manufacturer.Field.brandHomepage] = item.get(SpiderCarBrand.Field.brandHomepage)
    tmp[Manufacturer.Field.brandCountry] = item.get(SpiderCarBrand.Field.brandCountry) if item.get(SpiderCarBrand.Field.brandCountry) else '中国'

    # 获取最近一年的的年销量
    current_year = date.today().year
    item_num = None
    # 尝试查询当前年份及过去5年的数据
    for i in range(6):
        check_year = str(current_year - i)
        item_num = SpiderCarStatistics.s_col.find_one({
            SpiderCarStatistics.Field.nameId: item.get(SpiderCarBrand.Field._id),
            SpiderCarStatistics.Field.nameIdSource: SpiderCarBrand.COL_NAME,
            SpiderCarStatistics.Field.city: '全国',
            SpiderCarStatistics.Field.year: check_year
        }, {
            SpiderCarStatistics.Field.num
        })

        if item_num:
            break

    if item_num:
        tmp[Manufacturer.Field.annualSalesVolume] = item_num.get(SpiderCarStatistics.Field.num, None)

    allCarModel_cursor = SpiderCarModel.s_col.find({
        SpiderCarModel.Field.nameId: item.get(SpiderCarBrand.Field._id),
        SpiderCarModel.Field.status: '0'

    }, {
        SpiderCarModel.Field.price,
        SpiderCarModel.Field.launchDate,
        SpiderCarModel.Field.carModelList,
        SpiderCarModel.Field.name
    })

    allCarModel = list(allCarModel_cursor)
    allCarModelDict = {item.get(SpiderCarModel.Field._id): item.get(SpiderCarModel.Field.name) for item in allCarModel}
    tmp[Manufacturer.Field.onSaleCarModelNum] = len(allCarModel)

    latest_date, count, price_range, total_model_count = analyze_car_data(allCarModel)
    tmp[Manufacturer.Field.priceRange] = price_range
    tmp[Manufacturer.Field.newModelLaunchTime] = latest_date
    tmp[Manufacturer.Field.newModelNumThisYear] = count
    tmp[Manufacturer.Field.onSaleCarTrimNum] = total_model_count

    hot_selling_models = []
    car_ids = list(allCarModelDict.keys())
    if car_ids:
        # 生成最近6个月的月份列表 (当前月 + 前5个月)
        today = date.today()
        month_list = []
        for i in range(6):
            # 计算当前月份往前推 i 个月
            year = today.year
            month = today.month - i
            while month <= 0:
                month += 12
                year -= 1
            month_str = f"{year}{month:02d}"
            month_list.append(month_str)

        top_selling_stats = None
        # 遍历月份列表查询数据，找到有数据为止
        for month_str in month_list:
            stats = SpiderCarStatistics.s_col.find({
                SpiderCarStatistics.Field.nameId: {'$in': car_ids},
                SpiderCarStatistics.Field.nameIdSource: SpiderCarModel.COL_NAME,
                SpiderCarStatistics.Field.city: '全国',
                SpiderCarStatistics.Field.year: month_str
            }, {
                SpiderCarStatistics.Field.nameId,
                SpiderCarStatistics.Field.num
            }).sort([(SpiderCarStatistics.Field.num, -1)])

            # 转换为列表判断是否有数据
            stats_list = list(stats)
            if stats_list:
                top_selling_stats = stats_list
                break

        if top_selling_stats:
            for stat in top_selling_stats:
                stat_name_id = stat.get(SpiderCarStatistics.Field.nameId)
                model_name = allCarModelDict.get(stat_name_id)
                num = stat.get(SpiderCarStatistics.Field.num)
                if model_name:
                    hot_selling_models.append({
                        "name": model_name,
                        "num": num
                    })

    if hot_selling_models:
        tmp[Manufacturer.Field.hotSellingCarModelName] = hot_selling_models[0].get("name")
        tmp[Manufacturer.Field.hotSellingCarModelList] = hot_selling_models

    brandStoreList = item.get(SpiderCarBrand.Field.brandDistributorList, [])
    if brandStoreList:
        SpiderDistributorItem = SpiderDistributor.s_col.find({
            SpiderDistributor.Field._id: {'$in': brandStoreList}
        }, {
            SpiderDistributor.Field.businessDistrictId
        })
        businessDistrictIdList = [item.get(SpiderDistributor.Field.businessDistrictId) for item in SpiderDistributorItem  if item.get(SpiderDistributor.Field.businessDistrictId)]
        businessDistrictIdList = list(set(businessDistrictIdList))
        tmp[Manufacturer.Field.businessDistrictNum] = len(businessDistrictIdList)

        businessDistrictList = SpiderBusinessDistrict.s_col.find({
            SpiderBusinessDistrict.Field._id: {'$in': businessDistrictIdList}
        }, {
            SpiderBusinessDistrict.Field.monthFootTraffic,
        })
        total = 0
        businessDistrictCount = 0
        for item in businessDistrictList:
            if item.get(SpiderBusinessDistrict.Field.monthFootTraffic) and item.get(
                    SpiderBusinessDistrict.Field.monthFootTraffic) != 0:
                businessDistrictCount += 1
                total += item.get(SpiderBusinessDistrict.Field.monthFootTraffic)
        if businessDistrictCount:
            tmp[Manufacturer.Field.monthAvgFootTraffic] = total // businessDistrictCount
    clean_dict_data(tmp)

    return tmp


def HandleCarModel(item):
    tmp = {}
    tmp[CarModel.Field._id] = item.get(SpiderCarModel.Field._id)
    tmp[CarModel.Field.manufacturerId] = item.get(SpiderCarModel.Field.nameId)
    tmp[CarModel.Field.manufacturerName] = item.get(SpiderCarModel.Field.newCarBrandName)
    tmp[CarModel.Field.carModelName] = item.get(SpiderCarModel.Field.name)
    tmp[CarModel.Field.status] = item.get(SpiderCarModel.Field.status)
    tmp[CarModel.Field.price] = item.get(SpiderCarModel.Field.price)
    tmp[CarModel.Field.imageUrl] = item.get(SpiderCarModel.Field.imgLink)
    tmp[CarModel.Field.imageOss] = item.get(SpiderCarModel.Field.img)
    tmp[CarModel.Field.nationalHistoricalSalesList] = item.get(SpiderCarModel.Field.historySales)
    tmp[CarModel.Field.carTrimList] = item.get(SpiderCarModel.Field.carModelList)
    tmp[CarModel.Field.maker] = item.get(SpiderCarModel.Field.manufacturer)
    tmp[CarModel.Field.level] = carModel_dict.get(item.get(SpiderCarModel.Field.level))
    tmp[CarModel.Field.launchTime] = item.get(SpiderCarModel.Field.launchDate)
    carTirmList = SpiderCarTrim.s_col.find({
        SpiderCarTrim.Field.carModelId: item.get(SpiderCarTrim.Field._id)
    }, {
        SpiderCarTrim.Field.publishTime,
    }).sort([(SpiderCarTrim.Field.publishTime,-1)])
    carTirmList = list(carTirmList)
    if carTirmList:
        tmp[CarModel.Field.newLaunchTime] = carTirmList[0].get(SpiderCarTrim.Field.publishTime)

    clean_dict_data(tmp)
    return tmp


def HandleCarTrim(item):
    tmp = {}
    tmp[CarTrim.Field._id] = item.get(SpiderCarTrim.Field._id)
    tmp[CarTrim.Field.carModelId] = item.get(SpiderCarTrim.Field.carModelId)
    tmp[CarTrim.Field.carModelName] = item.get(SpiderCarTrim.Field.carModelName)
    carModel_item = SpiderCarModel.s_col.find_one({
        SpiderCarModel.Field._id: item.get(SpiderCarTrim.Field.carModelId)
    }, {
        SpiderCarModel.Field.nameId,
        SpiderCarModel.Field.newCarBrandName,
    })
    if carModel_item:
        tmp[CarTrim.Field.manufacturerId] = carModel_item.get(SpiderCarModel.Field.nameId)
        tmp[CarTrim.Field.manufacturerName] = carModel_item.get(SpiderCarModel.Field.newCarBrandName)
    tmp[CarTrim.Field.carTrimName] = item.get(SpiderCarTrim.Field.name)
    tmp[CarTrim.Field.manufacturerGuidePrice] = item.get(SpiderCarTrim.Field.price)
    tmp[CarTrim.Field.launchTime] = item.get(SpiderCarTrim.Field.publishTime)
    tmp[CarTrim.Field.carType] = carModel_dict.get(item.get(SpiderCarTrim.Field.level))
    tmp[CarTrim.Field.secondCarType] = item.get(SpiderCarTrim.Field.level)
    tmp[CarTrim.Field.powerEnergyType] = item.get(SpiderCarTrim.Field.energyType)
    tmp[CarTrim.Field.carSpecs] = item.get(SpiderCarTrim.Field.msgList)

    clean_dict_data(tmp)
    return tmp


def HandleDealer(item):
    tmp = {}

    hotModelsList = item.get(SpiderDistributor.Field.hotModelsList, [])
    if hotModelsList:
        hotModelsIdList = [item['id'] for item in hotModelsList]
        CarModel_item = list(SpiderCarModel.s_col.find({SpiderCarModel.Field._id: {"$in": hotModelsIdList}},
                                                       {SpiderCarModel.Field.nameId: 1}))
        brandId_list = list(set([item[SpiderCarModel.Field.nameId] for item in CarModel_item]))
        tmp[Dealer.Field.manufacturerIdList] = brandId_list
    tmp[Dealer.Field._id] = item.get(SpiderDistributor.Field._id)
    tmp[Dealer.Field.industry] = item.get(SpiderDistributor.Field.industryType)
    tmp[Dealer.Field.dealerName] = item.get(SpiderDistributor.Field.name)
    tmp[Dealer.Field.storeName] = item.get(SpiderDistributor.Field.storeName)
    tmp[Dealer.Field.mainBrandList] = item.get(SpiderDistributor.Field.coreBrand)
    tmp[Dealer.Field.dealerType] = item.get(SpiderDistributor.Field.type)
    tmp[Dealer.Field.hasShowroom] = item.get(SpiderDistributor.Field.hasHall)
    # tmp[Dealer.Field.licenseOss] = item.get(SpiderDistributor.Field.license)
    if item.get(SpiderDistributor.Field.province):
        tmp[Dealer.Field.province] = item.get(SpiderDistributor.Field.province)
    else:
        tmp[Dealer.Field.province] = city_to_province.get(item.get(SpiderDistributor.Field.city))
    tmp[Dealer.Field.city] = item.get(SpiderDistributor.Field.city)
    tmp[Dealer.Field.district] = item.get(SpiderDistributor.Field.district)
    tmp[Dealer.Field.address] = item.get(SpiderDistributor.Field.address)
    tmp[Dealer.Field.phone] = item.get(SpiderDistributor.Field.phone)
    tmp[Dealer.Field.hotSellingCarModel] = item.get(SpiderDistributor.Field.hotModelsList)
    tmp[Dealer.Field.businessDistrict] = item.get(SpiderDistributor.Field.businessDistrict)
    tmp[Dealer.Field.businessDistrictId] = item.get(SpiderDistributor.Field.businessDistrictId)
    tmp[Dealer.Field.businessMonthFootTraffic] = item.get(SpiderDistributor.Field.businessMonthFootTraffic)
    tmp[Dealer.Field.businessType] = item.get(SpiderDistributor.Field.businessType)
    tmp[Dealer.Field.lat] = item.get(SpiderDistributor.Field.lat)
    tmp[Dealer.Field.lng] = item.get(SpiderDistributor.Field.lng)
    tmp[Dealer.Field.EnterpriseEntity] = item.get(SpiderDistributor.Field.EnterpriseEntity)
    tmp[Dealer.Field.EnterpriseEntityId] = item.get(SpiderDistributor.Field.EnterpriseEntityId)
    # tmp[Dealer.Field.Revenue] = Enterprise.es_connector.get(la_id_to_name_id(item.get(SpiderDistributor.Field.EnterpriseEntityId)), [Enterprise.Field.annualTurnoverAlgV2])
    if item.get(SpiderDistributor.Field.Revenue):
        tmp[Dealer.Field.Revenue] = item.get(SpiderDistributor.Field.Revenue)
        tmp[Dealer.Field.RevenueSearch] = Revenue_dict.get(item.get(SpiderDistributor.Field.Revenue,''),'')


    clean_dict_data(tmp)
    return tmp


def HandleCarStatistics(item):
    tmp = {}
    tmp[CarStatistics.Field._id] = item.get(SpiderCarStatistics.Field._id)
    tmp[CarStatistics.Field.nameId] = item.get(SpiderCarStatistics.Field.nameId)
    if item.get(SpiderCarStatistics.Field.nameIdSource) == 'CarBrand':
        tmp[CarStatistics.Field.nameIdSource] = 'manufacturer'
    else:
        tmp[CarStatistics.Field.nameIdSource] = 'CarModel'
    tmp[CarStatistics.Field.city] = item.get(SpiderCarStatistics.Field.city)
    tmp[CarStatistics.Field.year] = item.get(SpiderCarStatistics.Field.year)
    tmp[CarStatistics.Field.type] = item.get(SpiderCarStatistics.Field.type)
    tmp[CarStatistics.Field.num] = item.get(SpiderCarStatistics.Field.num)
    if item.get(SpiderCarStatistics.Field.city) != '全国':
        tmp[CarStatistics.Field.province] = city_to_province.get(item.get(SpiderCarStatistics.Field.city), None)

    clean_dict_data(tmp)
    return tmp


def HandleBusinessDistrict(item):
    tmp = {}
    tmp[BusinessDistrict.Field._id] = item.get(SpiderBusinessDistrict.Field._id)
    tmp[BusinessDistrict.Field.businessDistrictName] = item.get(SpiderBusinessDistrict.Field.name)
    tmp[BusinessDistrict.Field.monthFootTraffic] = item.get(SpiderBusinessDistrict.Field.monthFootTraffic)
    tmp[BusinessDistrict.Field.businessDistrictSurroundingHousePrice] = item.get(
        SpiderBusinessDistrict.Field.nearbyHousingPrice)
    tmp[BusinessDistrict.Field.businessDistrictType] = item.get(SpiderBusinessDistrict.Field.type)
    tmp[BusinessDistrict.Field.address] = item.get(SpiderBusinessDistrict.Field.address)
    clean_dict_data(tmp)
    return tmp


def import_mongo(docs, production_col):
    ops = list()
    for doc in docs:
        ops.append(UpdateOne(
            {"_id": doc.get("_id")},
            {"$set": doc},
            upsert=True
        ))
        # ops.append(InsertOne(doc))
    production_col.p_col.bulk_write(ops)
    return


def importer_main():
    col_list = [
        # Manufacturer,
        # BusinessDistrict,
        CarModel,
        # CarTrim,
        # Dealer,
        # CarStatistics
    ]

    for production_col in col_list:
        print(production_col.COL_NAME)
        # 全量导入类型
        query = {}
        if production_col == Manufacturer:
            new_data = []
            for item in SpiderCarBrand.s_col.find(query):
                if item.get(SpiderCarBrand.Field.name) == "鑫源":
                    continue
                new_item = HandleManufacturer(item)
                new_data.append(new_item)
                if len(new_data) > BATCH_SIZE:
                    import_mongo(new_data, production_col)
                    new_data = []
            if new_data:
                import_mongo(new_data, production_col)
        elif production_col == BusinessDistrict:
            new_data = []
            for item in SpiderBusinessDistrict.s_col.find(query):
                new_item = HandleBusinessDistrict(item)
                new_data.append(new_item)
                if len(new_data) > BATCH_SIZE:
                    import_mongo(new_data, production_col)
                    new_data = []
            if new_data:
                import_mongo(new_data, production_col)
        elif production_col == CarModel:
            new_data = []
            for item in SpiderCarModel.s_col.find(query):
                new_item = HandleCarModel(item)
                new_data.append(new_item)
                if len(new_data) > BATCH_SIZE:
                    import_mongo(new_data, production_col)
                    new_data = []
            if new_data:
                import_mongo(new_data, production_col)
        elif production_col == CarTrim:
            new_data = []
            for item in SpiderCarTrim.s_col.find(query):
                new_item = HandleCarTrim(item)
                new_data.append(new_item)
                if len(new_data) > BATCH_SIZE:
                    import_mongo(new_data, production_col)
                    new_data = []
            if new_data:
                import_mongo(new_data, production_col)
        elif production_col == Dealer:
            new_data = []
            for item in SpiderDistributor.s_col.find(query):
                new_item = HandleDealer(item)
                new_data.append(new_item)
                if len(new_data) > BATCH_SIZE:
                    import_mongo(new_data, production_col)
                    new_data = []
            if new_data:
                import_mongo(new_data, production_col)
        elif production_col == CarStatistics:
            new_data = []
            for item in SpiderCarStatistics.s_col.find(query):
                new_item = HandleCarStatistics(item)
                new_data.append(new_item)
                if len(new_data) > BATCH_SIZE:
                    import_mongo(new_data, production_col)
                    new_data = []
            if new_data:
                import_mongo(new_data, production_col)


def bd09_to_gcj02(bd_lon, bd_lat):
    x = bd_lon - 0.0065
    y = bd_lat - 0.006
    z = np.sqrt(x * x + y * y) - 0.00002 * np.sin(y * np.pi)
    theta = np.arctan2(y, x) - 0.000003 * np.cos(x * np.pi)
    gcj_lon = z * np.cos(theta)
    gcj_lat = z * np.sin(theta)
    return gcj_lon, gcj_lat


def haversine_vectorized(lat1, lon1, lat2_arr, lon2_arr):
    """向量化 Haversine：计算 (lat1, lon1) 到多个 (lat2, lon2) 的距离"""
    R = 6371000.0
    lat1_rad = np.radians(lat1)
    lon1_rad = np.radians(lon1)
    lat2_rad = np.radians(lat2_arr)
    lon2_rad = np.radians(lon2_arr)

    dlat = lat2_rad - lat1_rad
    dlon = lon2_rad - lon1_rad

    a = np.sin(dlat / 2) ** 2 + np.cos(lat1_rad) * np.cos(lat2_rad) * np.sin(dlon / 2) ** 2
    c = 2 * np.arctan2(np.sqrt(a), np.sqrt(1 - a))
    return R * c


def process_dealer_batch(batch_docs, biz_lats, biz_lngs, biz_names, biz_ids, biz_types, biz_monthFootTraffic):
    if not batch_docs:
        return

    df_dealer = pd.DataFrame(batch_docs)

    # # 检查是否存在 lat 和 lng 列
    if 'lat' not in df_dealer.columns or 'lng' not in df_dealer.columns:
        return

    # 确保坐标是数值类型
    df_dealer['lat'] = pd.to_numeric(df_dealer['lat'], errors='coerce')
    df_dealer['lng'] = pd.to_numeric(df_dealer['lng'], errors='coerce')

    # 筛选有效坐标
    valid_mask = df_dealer['lat'].notna() & df_dealer['lng'].notna()

    if valid_mask.any():
        # 转换经销商 BD-09 → GCJ-02（向量化）
        bd_lats = df_dealer.loc[valid_mask, 'lat'].values
        bd_lngs = df_dealer.loc[valid_mask, 'lng'].values

        gcj_lngs, gcj_lats = bd09_to_gcj02(bd_lngs, bd_lats)

        # 临时存储转换后的坐标
        df_dealer.loc[valid_mask, 'gcj_lat'] = gcj_lats
        df_dealer.loc[valid_mask, 'gcj_lng'] = gcj_lngs

        updates = []

        for idx in df_dealer[valid_mask].index:
            lat = df_dealer.at[idx, 'gcj_lat']
            lng = df_dealer.at[idx, 'gcj_lng']
            dealer_id = df_dealer.at[idx, '_id']

            # 计算到所有商圈的距离
            distances = haversine_vectorized(lat, lng, biz_lats, biz_lngs)

            # 设置距离阈值 (2500m)
            within_threshold = distances < 2500

            if np.any(within_threshold):
                closest_idx = np.argmin(distances[within_threshold])
                original_indices = np.where(within_threshold)[0]
                best_i = original_indices[closest_idx]

                matched_biz_name = biz_names[best_i]
                matched_biz_id = biz_ids[best_i]
                matched_biz_type = biz_types[best_i]

                update_fields = {
                    SpiderDistributor.Field.businessDistrict: matched_biz_name,
                    SpiderDistributor.Field.businessDistrictId: matched_biz_id,
                    SpiderDistributor.Field.businessType: matched_biz_type,
                }

                if biz_monthFootTraffic is not None:
                    matched_biz_monthFootTraffic = biz_monthFootTraffic[best_i]
                    if pd.notna(matched_biz_monthFootTraffic):
                        update_fields[SpiderDistributor.Field.businessMonthFootTraffic] = matched_biz_monthFootTraffic

                updates.append(UpdateOne(
                    {"_id": dealer_id},
                    {"$set": update_fields}
                ))

        if updates:
            # 批量更新，每次500条
            batch_write_size = 500
            for i in range(0, len(updates), batch_write_size):
                SpiderDistributor.s_col.bulk_write(updates[i:i + batch_write_size])


def handle_data():
    # === 1. Prepare Business District Data ===
    business_areas = list(SpiderBusinessDistrict.s_col.find({}))
    df_business = pd.DataFrame(business_areas)

    # 确保坐标是数值类型
    df_business['latitude'] = pd.to_numeric(df_business['latitude'], errors='coerce')
    df_business['longitude'] = pd.to_numeric(df_business['longitude'], errors='coerce')

    # 移除无效坐标
    df_business = df_business.dropna(subset=['longitude', 'latitude'])

    # 提取商圈数组（GCJ-02）
    biz_lats = df_business['latitude'].values
    biz_lngs = df_business['longitude'].values
    biz_names = df_business['name'].values
    biz_ids = df_business['_id'].values
    biz_types = df_business['type'].values
    if 'monthFootTraffic' in df_business.columns:
        # 强制转换为数值类型，无法转换的变为 NaN (处理空字符串或脏数据)
        df_business['monthFootTraffic'] = pd.to_numeric(df_business['monthFootTraffic'], errors='coerce')
        biz_monthFootTraffic = df_business['monthFootTraffic'].values
    else:
        biz_monthFootTraffic = None

    # === 2. Process Dealers in Batches ===
    DEALER_BATCH_SIZE = 2000
    total_processed = 0

    # 使用 cursor 迭代，避免一次性加载所有数据到内存
    cursor = SpiderDistributor.s_col.find({})

    batch_docs = []
    for doc in cursor:
        batch_docs.append(doc)
        if len(batch_docs) >= DEALER_BATCH_SIZE:
            process_dealer_batch(batch_docs, biz_lats, biz_lngs, biz_names, biz_ids, biz_types, biz_monthFootTraffic)
            total_processed += len(batch_docs)
            print(f"Processed {total_processed} dealers...")
            batch_docs = []

    # 处理剩余数据
    if batch_docs:
        process_dealer_batch(batch_docs, biz_lats, biz_lngs, biz_names, biz_ids, biz_types, biz_monthFootTraffic)
        total_processed += len(batch_docs)
        print(f"Processed {total_processed} dealers. Done.")

    # === 3. Update Car Brand Logic (Original) ===
    count = 0
    for item in SpiderDistributor.s_col.find({}):
        count += 1
        if count % 2000 == 0:
            print(f"Update Car Brand Logic: Processed {count} items...")
        hotModelsList = item.get(SpiderDistributor.Field.hotModelsList, [])
        hotModelsIdList = [item.get('id') for item in hotModelsList]
        CarModel_item = list(SpiderCarModel.s_col.find({SpiderCarModel.Field._id: {"$in": hotModelsIdList}},
                                                       {SpiderCarModel.Field.nameId: 1}))
        brandId_list = list(set([item[SpiderCarModel.Field.nameId] for item in CarModel_item]))
        for brandId in brandId_list:
            CarBrand_item = SpiderCarBrand.s_col.find_one({SpiderCarBrand.Field._id: brandId},
                                                          {SpiderCarBrand.Field.brandDistributorList: 1})
            if CarBrand_item:
                brandDistributorList = CarBrand_item.get(SpiderCarBrand.Field.brandDistributorList, [])
                if item[SpiderDistributor.Field._id] not in brandDistributorList:
                    brandDistributorList.append(item[SpiderDistributor.Field._id])
                    SpiderCarBrand.s_col.update_one(
                        {SpiderCarBrand.Field._id: brandId},
                        {"$set": {SpiderCarBrand.Field.brandDistributorList: brandDistributorList}},
                        upsert=False
                    )


if __name__ == '__main__':
    # handle_data()
    importer_main()
