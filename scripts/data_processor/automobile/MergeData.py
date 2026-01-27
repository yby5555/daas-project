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
    "长春": "吉林",
    "长沙": "湖南",
    "成都": "四川",
    "重庆": "重庆市",
    "福州": "福建",
    "广州": "广东",
    "贵阳": "贵州",
    "哈尔滨": "黑龙江",
    "海口": "海南",
    "杭州": "浙江",
    "合肥": "安徽",
    "呼和浩特": "内蒙古",
    "济南": "山东",
    "昆明": "云南",
    "兰州": "甘肃",
    "拉萨": "西藏",
    "南昌": "江西",
    "南京": "江苏",
    "南宁": "广西",
    "上海": "上海市",
    "沈阳": "辽宁",
    "石家庄": "河北",
    "太原": "山西",
    "天津": "天津市",
    "武汉": "湖北",
    "乌鲁木齐": "新疆",
    "西安": "陕西",
    "西宁": "青海",
    "银川": "宁夏",
    "郑州": "河南",
    "阿坝": "四川",
    "阿克苏": "新疆",
    "阿拉善盟": "内蒙古",
    "阿勒泰": "新疆",
    "阿里": "西藏",
    "安康": "陕西",
    "安庆": "安徽",
    "鞍山": "辽宁",
    "安顺": "贵州",
    "安阳": "河南",
    "澳门": "澳门",
    "白城": "吉林",
    "百色": "广西",
    "白山": "吉林",
    "白银": "甘肃",
    "保定": "河北",
    "宝鸡": "陕西",
    "保山": "云南",
    "包头": "内蒙古",
    "巴彦淖尔": "内蒙古",
    "巴音郭楞": "新疆",
    "巴中": "四川",
    "北海": "广西",
    "蚌埠": "安徽",
    "本溪": "辽宁",
    "毕节": "贵州",
    "滨州": "山东",
    "博乐": "新疆",
    "亳州": "安徽",
    "沧州": "河北",
    "常德": "湖南",
    "昌都": "西藏",
    "昌吉": "新疆",
    "长治": "山西",
    "常州": "江苏",
    "朝阳": "辽宁",
    "潮州": "广东",
    "承德": "河北",
    "郴州": "湖南",
    "赤峰": "内蒙古",
    "池州": "安徽",
    "崇左": "广西",
    "楚雄": "云南",
    "滁州": "安徽",
    "大理": "云南",
    "大连": "辽宁",
    "丹东": "辽宁",
    "儋州": "海南",
    "大庆": "黑龙江",
    "大同": "山西",
    "大兴安岭": "黑龙江",
    "达州": "四川",
    "德宏": "云南",
    "德阳": "四川",
    "德州": "山东",
    "定西": "甘肃",
    "迪庆": "云南",
    "东莞": "广东",
    "东营": "山东",
    "鄂尔多斯": "内蒙古",
    "恩施": "湖北",
    "鄂州": "湖北",
    "防城港": "广西",
    "佛山": "广东",
    "抚顺": "辽宁",
    "阜新": "辽宁",
    "阜阳": "安徽",
    "抚州": "江西",
    "甘南": "甘肃",
    "赣州": "江西",
    "甘孜": "四川",
    "广安": "四川",
    "广元": "四川",
    "贵港": "广西",
    "桂林": "广西",
    "果洛": "青海",
    "固原": "宁夏",
    "海北": "青海",
    "海东": "青海",
    "海南": "青海",
    "海西": "青海",
    "哈密": "新疆",
    "邯郸": "河北",
    "汉中": "陕西",
    "鹤壁": "河南",
    "河池": "广西",
    "鹤岗": "黑龙江",
    "黑河": "黑龙江",
    "衡水": "河北",
    "衡阳": "湖南",
    "和田": "新疆",
    "河源": "广东",
    "菏泽": "山东",
    "贺州": "广西",
    "红河": "云南",
    "淮安": "江苏",
    "淮北": "安徽",
    "怀化": "湖南",
    "淮南": "安徽",
    "黄冈": "湖北",
    "黄南": "青海",
    "黄山": "安徽",
    "黄石": "湖北",
    "惠州": "广东",
    "葫芦岛": "辽宁",
    "呼伦贝尔": "内蒙古",
    "湖州": "浙江",
    "金昌": "甘肃",
    "佳木斯": "黑龙江",
    "吉安": "江西",
    "江门": "广东",
    "焦作": "河南",
    "嘉兴": "浙江",
    "嘉峪关": "甘肃",
    "揭阳": "广东",
    "吉林": "吉林",
    "晋城": "山西",
    "景德镇": "江西",
    "荆门": "湖北",
    "荆州": "湖北",
    "金华": "浙江",
    "济宁": "山东",
    "晋中": "山西",
    "九江": "江西",
    "酒泉": "甘肃",
    "鸡西": "黑龙江",
    "锦州": "辽宁",
    "开封": "河南",
    "喀什": "新疆",
    "克拉玛依": "新疆",
    "来宾": "广西",
    "廊坊": "河北",
    "乐山": "四川",
    "凉山": "四川",
    "连云港": "江苏",
    "聊城": "山东",
    "辽阳": "辽宁",
    "辽源": "吉林",
    "丽江": "云南",
    "临沧": "云南",
    "临汾": "山西",
    "临夏": "甘肃",
    "临沂": "山东",
    "林芝": "西藏",
    "丽水": "浙江",
    "六盘水": "贵州",
    "柳州": "广西",
    "陇南": "甘肃",
    "龙岩": "福建",
    "娄底": "湖南",
    "六安": "安徽",
    "漯河": "河南",
    "洛阳": "河南",
    "泸州": "四川",
    "吕梁": "山西",
    "马鞍山": "安徽",
    "茂名": "广东",
    "眉山": "四川",
    "梅州": "广东",
    "绵阳": "四川",
    "牡丹江": "黑龙江",
    "南充": "四川",
    "南平": "福建",
    "南通": "江苏",
    "南阳": "河南",
    "那曲": "西藏",
    "内江": "四川",
    "宁波": "浙江",
    "宁德": "福建",
    "怒江": "云南",
    "盘锦": "辽宁",
    "攀枝花": "四川",
    "平顶山": "河南",
    "平凉": "甘肃",
    "萍乡": "江西",
    "普洱": "云南",
    "莆田": "福建",
    "濮阳": "河南",
    "黔东南": "贵州",
    "黔南": "贵州",
    "黔西南": "贵州",
    "青岛": "山东",
    "庆阳": "甘肃",
    "清远": "广东",
    "秦皇岛": "河北",
    "钦州": "广西",
    "齐齐哈尔": "黑龙江",
    "七台河": "黑龙江",
    "泉州": "福建",
    "曲靖": "云南",
    "衢州": "浙江",
    "日喀则": "西藏",
    "日照": "山东",
    "三门峡": "河南",
    "三明": "福建",
    "三沙": "海南",
    "三亚": "海南",
    "商洛": "陕西",
    "商丘": "河南",
    "上饶": "江西",
    "山南": "西藏",
    "汕头": "广东",
    "汕尾": "广东",
    "韶关": "广东",
    "绍兴": "浙江",
    "邵阳": "湖南",
    "深圳": "广东",
    "十堰": "湖北",
    "石嘴山": "宁夏",
    "双鸭山": "黑龙江",
    "朔州": "山西",
    "四平": "吉林",
    "松原": "吉林",
    "绥化": "黑龙江",
    "遂宁": "四川",
    "随州": "湖北",
    "宿迁": "江苏",
    "苏州": "江苏",
    "宿州": "安徽",
    "塔城": "新疆",
    "泰安": "山东",
    "台湾": "台湾",
    "泰州": "江苏",
    "唐山": "河北",
    "天水": "甘肃",
    "铁岭": "辽宁",
    "铜川": "陕西",
    "通化": "吉林",
    "通辽": "内蒙古",
    "铜陵": "安徽",
    "铜仁": "贵州",
    "吐鲁番": "新疆",
    "台州": "浙江",
    "潍坊": "山东",
    "威海": "山东",
    "渭南": "陕西",
    "文山": "云南",
    "温州": "浙江",
    "乌海": "内蒙古",
    "芜湖": "安徽",
    "乌兰察布": "内蒙古",
    "武威": "甘肃",
    "无锡": "江苏",
    "吴忠": "宁夏",
    "梧州": "广西",
    "厦门": "福建",
    "香港": "香港",
    "湘潭": "湖南",
    "湘西": "湖南",
    "襄阳": "湖北",
    "咸宁": "湖北",
    "咸阳": "陕西",
    "孝感": "湖北",
    "锡林郭勒": "内蒙古",
    "兴安盟": "内蒙古",
    "邢台": "河北",
    "克州": "新疆",
    "新乡": "河南",
    "信阳": "河南",
    "新余": "江西",
    "忻州": "山西",
    "西双版纳": "云南",
    "宣城": "安徽",
    "许昌": "河南",
    "徐州": "江苏",
    "雅安": "四川",
    "延安": "陕西",
    "延边": "吉林",
    "盐城": "江苏",
    "阳江": "广东",
    "阳泉": "山西",
    "扬州": "江苏",
    "烟台": "山东",
    "伊春": "黑龙江",
    "宜宾": "四川",
    "宜昌": "湖北",
    "宜春": "江西",
    "伊犁": "新疆",
    "营口": "辽宁",
    "鹰潭": "江西",
    "益阳": "湖南",
    "榆林": "陕西",
    "永州": "湖南",
    "岳阳": "湖南",
    "玉林": "广西",
    "运城": "山西",
    "云浮": "广东",
    "玉树": "青海",
    "玉溪": "云南",
    "枣庄": "山东",
    "张家界": "湖南",
    "张家口": "河北",
    "张掖": "甘肃",
    "漳州": "福建",
    "湛江": "广东",
    "肇庆": "广东",
    "昭通": "云南",
    "镇江": "江苏",
    "中山": "广东",
    "中卫": "宁夏",
    "周口": "河南",
    "舟山": "浙江",
    "珠海": "广东",
    "驻马店": "河南",
    "株洲": "湖南",
    "淄博": "山东",
    "自贡": "四川",
    "资阳": "四川",
    "遵义": "贵州",
    "阿拉尔": "新疆",
    "白沙黎族自治县": "海南",
    "保亭黎族苗族自治县": "海南",
    "北屯": "新疆",
    "昌江黎族自治县": "海南",
    "澄迈县": "海南",
    "定安县": "海南",
    "东方": "海南",
    "胡杨河市": "新疆",
    "济源": "河南",
    "可克达拉": "新疆",
    "昆玉": "新疆",
    "乐东黎族自治县": "海南",
    "临高县": "海南",
    "陵水黎族自治县": "海南",
    "潜江": "湖北",
    "琼海": "海南",
    "琼中黎族苗族自治县": "海南",
    "神农架": "湖北",
    "石河子": "新疆",
    "双河": "新疆",
    "天门": "湖北",
    "铁门关": "新疆",
    "图木舒克": "新疆",
    "屯昌县": "海南",
    "万宁": "海南",
    "文昌": "海南",
    "五家渠": "新疆",
    "五指山": "海南",
    "仙桃": "湖北",
    "新星市": "新疆"
}
footTraffic_to_num = [
    {"年均90万人次": 75000},
    {"日均35-45万人次": 1200000},
    {"日均11万人次": 330000},
    {"日均3.5万人次": 105000},
    {"年均客流量增长35%": 0},
    {"日均7000人次": 21000},
    {"年均1678.26万人次": 1398550},
    {"日均57万人次": 1710000},
    {"年均150万人次": 125000},
    {"单集日超2万人次": 60000},
    {"日均12万人次": 360000},
    {"日均25万人次": 750000},
    {"年均2000万人次": 1666667},
    {"单日10万人次以上": 300000},
    {"日均10-20万人次": 450000},
    {"日均4-6万人次": 150000},
    {"节假日单日数十万人次": 0},
    {"日均约1.2万人次": 36000},
    {"日均约0.3万人次": 9000},
    {"年接待读者约16万人次": 13333},
    {"年均5000万人次": 4166667},
    {"开业首周总客流100万人次": 0},
    {"日均12.7万人次": 381000},
    {"日均5万余人次": 150000},
    {"年均60万人次": 50000},
    {"节假日单日峰值突破8万人次": 240000},
    {"日均80万人次": 2400000},
    {"日均0.96万人次": 28800},
    {"日均1-2万人次": 45000},
    {"日均破万人次": 30000},
    {"日均3.3万人次": 99000},
    {"日均8-16万人次，年客流量上亿人次": 3600000},
    {"年均500万人次": 416667},
    {"日均20万人次，年客流量2100万人次": 6000000},
    {"日均0.8万人次": 24000},
    {"年均数百万人次": 0},
    {"日均近50万人次": 1500000},
    {"日均超3万人次": 90000},
    {"日均12-15万人次": 405000},
    {"日均8-12万人次": 300000},
    {"日均4-8万人次": 180000},
    {"日均7-9万人次": 240000},
    {"年均130万人次": 108333},
    {"日均30-35万人次": 975000},
    {"日均上万人次": 30000},
    {"年均百万人次": 83333},
    {"年均280万人次": 233333},
    {"工作日日均20万人次，节假日日均50万人次": 10500000},
    {"月均28万人次": 280000},
    {"日均3000-10000人次": 195000},
    {"日均0.29万人次": 8700},
    {"日均93.34万人次（节假日期间）": 2800200},
    {"日均5800人次": 17400},
    {"年均80万人次": 66667},
    {"日均250人次": 7500},
    {"日均6000人次": 18000},
    {"年均7083万人次": 5902500},
    {"日均4-5万人次": 135000},
    {"日均8万车次": 2400000},
    {"日均约0.6万人次（节假日高峰期可达1.5万人次）": 18000},
    {"2025年1-10月客流量5300万人次": 5300000},
    {"日均32万人次": 960000},
    {"日均4.2万人次": 126000},
    {"银泰城最高日均7万人次": 210000},
    {"日均7.39万人次": 221700},
    {"日均1.5万人次": 45000},
    {"日均增加3000人次": 9000},
    {"日均0.34万人次": 10200},
    {"日均超2万人次": 60000},
    {"年均800万人次": 666667},
    {"日均1.2-1.3万人次": 37500},
    {"年接待游客超50万人次": 41667},
    {"日均10万余人次": 300000},
    {"年均8亿人次": 66666667},
    {"日均1.36万人次": 40800},
    {"日均5.3万人次": 159000},
    {"日均1.5-2万人次": 52500},
    {"日均10-30万人次": 600000},
    {"日均80-100万人次": 2700000},
    {"年均4000万人次": 3333333},
    {"日均约14万人次": 420000},
    {"日均超70万人次，节假日超百万人次": 2100000},
    {"日均数千人次": 150000},
    {"日均8-10万人次": 270000},
    {"日均约1.7万人次（2025年五一期间圭塘河街数据）": 51000},
    {"日均20-30万人次": 750000},
    {"日均3000-5000人次，周末8000人次": 165000},
    {"日均18万人次": 540000},
    {"年均10亿人次": 83333333},
    {"日均42万人次": 1260000},
    {"节假日单日突破百万人次": 3000000},
    {"年均近亿人次": 8333333},
    {"null": 0},
    {"年均1300万人次": 1083333},
    {"年均3000万人次": 2500000},
    {"日均10-15万人次": 375000},
    {"日均10万人次": 300000},
    {"日均5-10万人次": 225000},
    {"日均13.7万人次": 411000},
    {"日均2-3万人次": 75000},
    {"日均1645人次": 49350},
    {"日均50人次": 1500},
    {"日均24万人次": 720000},
    {"大型展会期间日均5-8万人次": 195000},
    {"年均260万人次": 216667},
    {"日均2.3万人次": 69000},
    {"日均2万人次": 60000},
    {"日均60万人次": 1800000},
    {"日均百万人次": 3000000},
    {"日均3万人次，年均400万人次": 90000},
    {"日均4万人次": 120000},
    {"日均3.65万人次": 109500},
    {"日均28万人次": 840000},
    {"日均23万人次": 690000},
    {"日均0.6万人次": 18000},
    {"日均超100万人次": 3000000},
    {"工作日早晚高峰达万人次": 30000},
    {"春节假期8天14.07万人次": 52762},
    {"年均1000万人次": 833333},
    {"日均30-50万人次": 1200000},
    {"日均数十万人次": 1500000},
    {"年均6300万人次": 5250000},
    {"日均6万人次": 180000},
    {"日均4.66万人次": 139800},
    {"日均近万人次": 30000},
    {"年均450万人次": 375000},
    {"日均2.5万人次": 75000},
    {"年均600万人次": 500000},
    {"日均超千人次": 30000},
    {"国庆期间日均37.6万人次": 1128000},
    {"日均50-70万人次": 1800000},
    {"五一期间日均24万人次": 720000},
    {"日均5-6万人次": 165000},
    {"日均13万人次": 390000},
    {"日均3万余人次": 90000},
    {"日均超30万人次": 900000},
    {"节假日45万人次": 1350000},
    {"日均3000人次": 9000},
    {"日均5-8万人次": 195000},
    {"日均4.18万人次": 125400},
    {"工作日20万人次/天，节假日50万人次/天": 10500000},
    {"日均5.7万人次": 171000},
    {"日均4000-5000人次，周末7000人次": 157500},
    {"日均0.8-1.2万人次": 30000},
    {"日均1.23万人次": 36900},
    {"年均91.16万人次": 75967},
    {"日均1.5-3万人次": 67500},
    {"国庆期间7天累计263万人次": 1127142},
    {"日均3-5万人次": 120000},
    {"日均约1万人次": 30000},
    {"2025年累计3.16亿人次": 26333333},
    {"日均12.4万人次": 372000},
    {"日均20万车次": 6000000},
    {"工作日日均15万人次，节假日日均40万人次": 8250000},
    {"年均200万人次": 166667},
    {"年客流量达百万人次": 83333},
    {"日均8万人次": 240000},
    {"2022年全年客流量8503万人次": 7085833},
    {"日均3160人次": 94800},
    {"日均8000人次": 24000},
    {"日均几千人次": 150000},
    {"日均近5万人次": 150000},
    {"日均27万人次": 810000},
    {"日均8.2万人次": 246000},
    {"日均2-2.6万人次": 69000},
    {"日均30万人次，节假日高峰达100万人次": 9000000},
    {"日均8.8万人次": 264000},
    {"日均150万人次": 4500000},
    {"日均20-40万人次": 900000},
    {"日均7万人次": 210000},
    {"日均4万余人次": 120000},
    {"年均5433.5万人次": 4527917},
    {"日均约5000人次（赶集日）": 150000},
    {"日均8-16万人次": 360000},
    {"日均35万人次": 1050000},
    {"日均22万人次": 660000},
    {"工作日日均1.8万人次，周末日均2.6万人次": 66000},
    {"日均4.7万人次": 141000},
    {"日均40余万人次": 1200000},
    {"月均40万人次": 400000},
    {"日均20万人次，节假日超40万人次": 6000000},
    {"日均18.11万人次（火车站区域）": 543300},
    {"日均15万人次": 450000},
    {"日均18.11万人次": 543300},
    {"日均50万人次，节假日单日超100万人次": 15000000},
    {"日均超1万人次": 30000},
    {"日均3.2万人次": 96000},
    {"欢乐港购物中心年均500万人次，龙湖六合天街日均2.2万人次": 416667},
    {"单日最高1.7万人次": 51000},
    {"年均1500万人次": 1250000},
    {"日均突破1万人次": 30000},
    {"日均超万人次": 30000},
    {"日均超10万人次": 300000},
    {"国庆前三天33万人次": 3300000},
    {"五一假期日均20.43万人次": 612900},
    {"年均50万人次": 41667},
    {"国庆期间日均11.2万人次": 336000},
    {"月均50万人次": 500000},
    {"日均40-41万人次": 1215000},
    {"节假日日均10万人次以上": 300000},
    {"日均0.9万人次": 27000},
    {"日均1.1万人次": 33000},
    {"年均4700万人次": 3916667},
    {"日均30万人次": 900000},
    {"日均3万人次": 90000},
    {"年均8.2万人次": 6833},
    {"日均超6万人次": 180000},
    {"年均3995.6万人次": 3329667},
    {"年均761.9万人次": 634917},
    {"年客流量1000多万人次": 833333},
    {"日均12.6万人次": 378000},
    {"年均300多万人次": 250000},
    {"日均9万人次": 270000},
    {"日均近1万人次": 30000},
    {"周末高峰期日均上万人次": 30000},
    {"节假日日均2万余人次": 60000},
    {"日均14万人次": 420000},
    {"日均3-5万人次（节假日可达8万人次）": 120000},
    {"日均4.62万人次": 138600},
    {"日均5000-6000人次": 165000},
    {"年均350万人次": 291667},
    {"日均40万人次，节假日60万人次以上": 12000000},
    {"工作日日均4万人次，节假日日均8万人次": 1800000},
    {"月均1876.65万人次": 18766500},
    {"日均2000-3000人次": 75000},
    {"日均5000车次": 1500000},
    {"前三季度5000万人次": 5555556},
    {"日均15万人次，节假日30万人次": 4500000},
    {"日均约1.5万人次": 45000},
    {"日均6.53万人次": 195900},
    {"日均1.8万人次": 54000},
    {"年均100万人次": 83333},
    {"日均130万人次": 3900000},
    {"日均6000-15000人次": 315000},
    {"日均50万人次": 1500000},
    {"日均2.8万人次": 84000},
    {"日均1.6万人次": 48000},
    {"年客流量3500万人次": 2916667},
    {"日均数万人次": 150000},
    {"日均2万余人次": 60000},
    {"日均过万人次": 30000},
    {"日均1万人次": 30000},
    {"日均约8-10万人次": 270000},
    {"工作日4万人次/天，节假日8万人次/天": 1800000},
    {"日均20万人次": 600000},
    {"年均10万人次": 8333},
    {"日均5万人次": 150000},
    {"年均340万人次": 283333},
    {"日均40万人次": 1200000},
    {"日均58万人次（工作日），日均53万人次（节假日）": 1665000},
    {"日均15万人次，节假日高峰40万人次": 4500000},
    {"日客流量过万人次": 30000},
    {"年均1056.04万人次": 880033},
    {"日均3-4万人次": 105000},
    {"日均约5000人次": 150000},
    {"日均5000人次": 150000},
    {"日均5000人次以上": 150000},
    {"周末日均10万人次": 300000},
    {"年50万人次": 41667},
    {"日均5.2万人次": 156000},
    {"年均300万人次": 250000},
    {"日均36万人次": 1080000},
    {"日均约3.3万人次": 99000},
    {"日均1.2万人次": 36000},
    {"日均超5000人次": 150000},
    {"日均18.7万人次": 561000},
    {"总接待游客近3000万人次": 2500000},
    {"日均数以万计": 300000},
    {"日均34万人次": 1020000},
    {"日均5000-8000人次": 195000}
]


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
    price_unit = None
    if data and data[0].get('price'):
        price_unit = data[0].get('price', {}).get('unit')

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
    tmp[Manufacturer.Field.brandCountry] = item.get(SpiderCarBrand.Field.brandCountry)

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
    tmp[CarModel.Field.level] = item.get(SpiderCarModel.Field.level)
    tmp[CarModel.Field.launchTime] = item.get(SpiderCarModel.Field.launchDate)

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
    tmp[CarTrim.Field.carType] = item.get(SpiderCarTrim.Field.level)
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
        # ops.append(UpdateOne(
        #     {"_id": doc.get("_id")},
        #     {"$set": doc},
        #     upsert=True
        # ))
        ops.append(InsertOne(doc))
    production_col.p_col.bulk_write(ops)
    return


def importer_main():
    col_list = [
        # Manufacturer,
        # BusinessDistrict,
        # CarModel,
        # CarTrim,
        Dealer,
        # CarStatistics
    ]

    for production_col in col_list:
        print(production_col.COL_NAME)
        # 全量导入类型
        query = {}
        if production_col == Manufacturer:
            new_data = []
            for item in SpiderCarBrand.s_col.find(query):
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
