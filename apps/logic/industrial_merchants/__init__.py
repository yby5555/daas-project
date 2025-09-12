import functools
import inspect

from apps.api_internal import Error, MAX_PAGE_SIZE, MAX_PAGE
from apps.utils.common import strQ2B
from apps.utils.id_helper import la_id_to_name_id


def validate_params_search_by_enterprise(func):
    """
    验证根据企业信息查询的参数
    Args:
        func: 接口逻辑处理函数

    Returns:

    """
    @functools.wraps(func)
    def wrapped(*args):
        page_index, page_size = None, None
        if len(args) == 4:
            keyword, keyword_type, page_index, page_size = args
        elif len(args) == 2:
            keyword, keyword_type = args
        else:
            return func(*args)

        # 验证查询参数
        try:
            assert keyword_type in [
                'name',
                'nameId',
                'socialCreditCode',
                'regNumber',
            ]
        except AssertionError:
            return 0, Error.PARAMS_ERROR, None

        # nameId转换
        try:
            if keyword_type == 'nameId':
                keyword = la_id_to_name_id(keyword)
        except:
            return 0, Error.PARAMS_ERROR, None

        # 名称中文括号转换成英文括号
        if keyword_type == 'name':
            keyword = strQ2B(keyword)

        # 验证翻页参数
        if page_index and page_size:
            try:
                assert 0 < page_index <= MAX_PAGE
                assert 0 < page_size <= MAX_PAGE_SIZE
            except (AssertionError, TypeError):
                return 0, Error.PARAMS_ERROR, None

            return func(keyword, keyword_type, page_index, page_size)
        else:
            return func(keyword, keyword_type)

    return wrapped


def validate_pagination_parameters(func):
    """
    验证翻页参数page_index, page_size
    Args:
        func:

    Returns:

    """
    @functools.wraps(func)
    def wrapped(*args):
        # 获取函数签名
        sig = inspect.signature(func)

        # 绑定参数
        bound_args = sig.bind(*args)
        bound_args.apply_defaults()

        # 获取参数名和值
        arguments = bound_args.arguments

        if 'page_index' in arguments:
            try:
                assert 0 < arguments.get('page_index') <= MAX_PAGE
            except (AssertionError, TypeError):
                return 0, Error.PARAMS_ERROR, None, None
        if 'page_size' in arguments:
            try:
                assert 0 < arguments.get('page_size') <= MAX_PAGE_SIZE
            except (AssertionError, TypeError):
                return 0, Error.PARAMS_ERROR, None, None

        return func(*args)

    return wrapped


def query_mongo_paginate(model, query, fields, sort, page=1, size=10, pop_id=True):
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
    total = model.s_col.count_documents(query)
    if fields:
        cursor = model.s_col.find(query, fields)
    else:
        cursor = model.s_col.find(query)
    # 排序
    if sort:
        sort.append(('_id', 1))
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
