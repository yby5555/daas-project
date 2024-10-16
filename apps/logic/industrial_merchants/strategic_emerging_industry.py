from apps.api_internal import Error
from apps.logic.industrial_merchants.tag_info import query_mongo_paginate
from apps.model.industrial_merchants.strategic_emerging_industry import StrategicEmergingIndustry
from apps.utils.common import strQ2B
from apps.utils.id_helper import name_id_to_la_id, la_id_to_name_id


def logic_strategic_emerging_industry_search(keyword, keyword_type):
    """
    战略新兴产业企业搜索
    """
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

    if keyword_type == 'nameId':
        keyword_type = '_id'

    result = StrategicEmergingIndustry.s_col.find_one({keyword_type: keyword})

    if result:
        result['nameId'] = name_id_to_la_id(result.pop(StrategicEmergingIndustry.Field._id))
        return 1, None, result
    else:
        return 0, Error.GET_DATA_FAIL, None


def logic_strategic_emerging_industry_pagination(domain, first, page_index, page_size):
    """
    战略新兴产业翻页查询
    Args:
        domain:
        first:
        page_index:
        page_size:

    Returns:

    """
    query = {}
    if domain:
        query.update({'strategicEmergingIndustry.domain': domain})
    if first:
        query.update({'strategicEmergingIndustry.first': first})

    if not query:
        return 0, Error.PARAMS_ERROR, None

    result, total = query_mongo_paginate(
        StrategicEmergingIndustry, query, None, None,
        offset=page_index - 1, limit=page_size
    )

    if result:
        return 1, None, {
            'dataList': result,
            'dataCount': len(result),
            'dataPage': page_index,
            'dataTotal': total
        }
    else:
        return 0, Error.GET_DATA_FAIL, None
