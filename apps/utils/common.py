# -*- coding: utf-8 -*-
"""
    common.py
    ~~~~~~~~~~~~~~~~~~~~~~~

    通用函数

    :author: yx
    :copyright: (c) 2022, Tungee
    :date created: 2022-03-04
    :python version: 3.8

"""
import functools
import inspect

from hashlib import md5
from http import HTTPStatus
from itertools import product
from string import ascii_letters
from typing import List, Dict, Tuple, Union

import pinyin
import ujson as ujson

from flask import Response, request
from pypinyin import pinyin as ppinyin, Style

from apps.constants.common import MAX_PAGE, MAX_PAGE_SIZE
from apps.constants.error_code import Error
from apps.extensions import logger
from apps.extensions.flask import jsonify


def get_all_keys(value: Dict) -> List:
    """
    从字典中获取所有的key（嵌套）

    """
    keys = []

    if not isinstance(value, dict):
        return keys

    for k, v in value.items():
        keys.append(k)

        if isinstance(v, dict):
            keys.extend(get_all_keys(v))

    return keys


def md5_encrypt(value):
    """
    md5加密

    """
    if isinstance(value, str):
        value = value.encode('utf-8')

    return md5(value).hexdigest()


def get_chinese_name_pinyin(name):
    rvs = ppinyin(name, heteronym=True, style=Style.NORMAL)
    possible_result = list(product(*rvs))

    pinyins = []
    for p in possible_result:
        pinyins.append(''.join(p))
        if len(p) > 1:
            pinyins.append(''.join([_[0] for _ in p]))
        else:
            pinyins.append(p[0])

    return pinyins


def cmp(a, b):
    return (a > b) - (a < b)


def pinyin_cmp(a_list, b_list):
    size = min(len(a_list), len(b_list))
    for i in range(size):
        a_word = a_list[i]
        b_word = b_list[i]

        if cmp(a_word, b_word) == 0:
            continue
        return cmp(a_word, b_word)

    return cmp(len(a_list), len(b_list))


def sort_by_pinyin(items, get_sort_value_func):
    """ 按照拼音排序"""
    pinyin_dict = dict()
    for item in items:
        name = get_sort_value_func(item)
        pinyin_list = pinyin.get(name, format="strip", delimiter=" ")
        pinyin_list = [_.strip() for _ in pinyin_list.split(' ') if _.strip()]
        pinyin_dict[name] = pinyin_list

    data = dict()
    for item in items:
        name = get_sort_value_func(item)
        name_pinyin = pinyin_dict[name]
        first_letter = name_pinyin[0][0]
        if first_letter in ascii_letters:
            first_letter = first_letter.upper()
        else:
            first_letter = '#'
        if first_letter not in data:
            data[first_letter] = list()
        data[first_letter].append(item)

    def pinyin_get_value_cmp(a, b):
        return pinyin_cmp(
            pinyin_dict[get_sort_value_func(a)],
            pinyin_dict[get_sort_value_func(b)]
        )

    sorted_data = list()
    for first_letter, sub_items in data.items():
        # 对sub_items进行排序
        sub_items.sort(
            key=functools.cmp_to_key(pinyin_get_value_cmp)
        )
        sorted_data.append({
            'key': first_letter,
            'value': sub_items
        })

    def letter_cmp(a, b):
        if a['key'] == '#':
            return 1
        elif b['key'] == '#':
            return -1
        return cmp(a['key'], b['key'])

    # 排序
    sorted_data.sort(key=functools.cmp_to_key(letter_cmp))

    rtn_data = list()
    for item in sorted_data:
        rtn_data.extend(item['value'])

    return rtn_data


def ujsonify(*args, **kwargs):
    ujson_dumps = ujson.dumps
    """Create a JSON response with ujson"""

    if args and kwargs:
        raise TypeError("ujsonify() behavior undefined when passed both args and kwargs")
    elif len(args) == 1:  # single args are passed directly to dumps()
        data = args[0]
    else:
        data = args or kwargs

    dumped = ujson_dumps(data, ensure_ascii=False)
    resp = Response(dumped, mimetype='application/json')
    return resp


def format_tungee_image_with_https(domain, url):
    """
    探迹图片添加域名前缀
    """
    return "%s/%s" % (domain, url)


def check_social_code(code):
    """
    社会统一信用代码合法性校验
    参考：中华人民共和国国家标准 GB 32100-2015《法人和其他组织统一社会信用代码编码规则》
    """
    #统一代码由十八位的阿拉伯数字或大写英文字母（不使用I、O、Z、S、V）组成
    valid_char='0123456789ABCDEFGHJKLMNPQRTUWXY'
    invlid_char='IOZSV'
    modulus=31
    if code is None or code.isspace():
        return False
    #位数校验 18 位
    if len(code)!=18:
        return False
    codeu = code.upper()
    #含有不使用大写英文字母
    for i in invlid_char:
        if i in codeu:
            return False
    #不在有效字符范围内
    for i in code:
        if not(i in valid_char):
            return False
    #前两位登记管理部门代码和机构类别代码
    d_o_code=['11','12','13','19','21','29','31','32','33','34','35','39',
              '41','49','51','52','53','59','61','62','69','71','72','79',
              '81','89','91','92','93','A1','A9','N1','N2','N3','N9','Y1']
    if not(code[0:2] in d_o_code):
        return False
    #3-8位登记管理机关行政区划码先不检测了
    #9-17位主体标识码（组织机构代码）先不拿出来校验了
    #第18位校验码，这部分是关键
    #第i位置对应的加权因子
    wi=[1,3,9,27,19,26,16,17,20,29,25,13,8,24,10,30,28]
    #第i位置上的字符对应值
    corres_value={'0':0,'1':1,'2':2,'3':3,'4':4,'5':5,'6':6,'7':7,'8':8,'9':9,'A':10,
                  'B':11,'C':12,'D':13,'E':14,'F':15,'G':16,'H':17,'J':18,'K':19,'L':20,
                  'M':21,'N':22,'P':23,'Q':24,'R':25,'T':26,'U':27,'W':28,'X':29,'Y':30}
    #前17位字符位置序号i相对应的各个位置上的字符值
    ci=[]
    for v in code[0:17]:
        j=corres_value.get(v)
        ci.append(j)
    #计算与字符位置序号i相对应的乘积
    ciwi=[]
    for i in range(len(ci)):
        ciwi.append(ci[i]*wi[i])
    #计算级数之和
    ciwi_sum=sum(ciwi)
    #级数之和求余,求出校验码字符值
    c18 = modulus-ciwi_sum % modulus
    #查出校验码字符
    if c18 == modulus:
        c18=0
    check_code=None
    for k,v in corres_value.items():
        if v == c18:
            check_code=k
            break
    if check_code==code[17]:
        return True
    else:
        return False


def strQ2B(ustring):
    """全角转半角"""
    r_string = ""
    for uchar in ustring:
        inside_code = ord(uchar)
        if inside_code == 12288:  # 全角空格直接转换
            inside_code = 32
        elif 65281 <= inside_code <= 65374:  # 全角字符（除空格）根据关系转化
            inside_code -= 65248
        r_string += chr(inside_code)
    return r_string


def parse_form_to_dict(form):
    """
    通用解析 request.form，把多值字段转为 list，单值字段转为 str
    """
    result = {}
    for key, values in form.lists():
        if len(values) > 1:
            result[key] = values
        else:
            result[key] = values[0]
    return result


def validate_pagination_params(_func=None, *, max_page=MAX_PAGE, max_page_size=MAX_PAGE_SIZE):
    """
    装饰器：验证翻页参数 pageIndex, pageSize

    支持两种用法：
    - 无参数形式：@validate_pagination_params
    - 带参数形式：@validate_pagination_params(max_page=100, max_page_size=200)
    """
    def decorator(func):
        @functools.wraps(func)
        def wrapped(*args, **kwargs):
            if request.method == "GET":
                page_index = request.args.get('pageIndex', default=1, type=int)
                page_size = request.args.get('pageSize', default=10, type=int)
            elif request.method == "POST":
                page_index = request.form.get('pageIndex', default=1, type=int)
                page_size = request.form.get('pageSize', default=10, type=int)
            else:
                return func(*args, **kwargs)

            try:
                assert 0 < page_index <= max_page
            except (AssertionError, TypeError):
                logger.error(f"{request.method} {request.url_rule} Invalid pageIndex: {page_index}")
                return jsonify(stat=0, **Error.PARAMS_ERROR), HTTPStatus.BAD_REQUEST
            try:
                assert 0 < page_size <= max_page_size
            except (AssertionError, TypeError):
                logger.error(f"{request.method} {request.url_rule} Invalid pageSize: {page_size}")
                return jsonify(stat=0, **Error.PARAMS_ERROR), HTTPStatus.BAD_REQUEST

            return func(*args, **kwargs)

        return wrapped

    # 当装饰器直接作为 @validate_pagination_params 使用时，
    # _func 会是被装饰的函数，直接返回装饰后的函数；
    # 当作为带参数的装饰器工厂使用时，_func 为 None，返回 decorator
    if _func is None:
        return decorator
    else:
        return decorator(_func)


def query_mongo_paginate(model, query, fields, sort=None, page=1, size=10, pop_id=True):
    """
    通用翻页查询
    Args:
        model: 数据模型
        query: 查询条件
        fields: 查询字段
        sort: 排序条件
        page: 偏移量
        size: 限制数据量
        pop_id: 是否丢弃_id

    Returns:

    """
    # Note：表数据量大不要使用此函数，count_documents会扫描全表（即使query使用了索引），性能差
    total = model.s_col.count_documents(query)
    if fields:
        cursor = model.s_col.find(query, fields)
    else:
        cursor = model.s_col.find(query)
    # 排序
    if sort:
        cursor = cursor.sort(sort)
    # 翻页
    offset = (page - 1) * size
    cursor = cursor.skip(offset).limit(size)

    result = []
    for doc in cursor:
        if pop_id:
            doc.pop('_id', None)
        result.append(doc)

    return result, total
