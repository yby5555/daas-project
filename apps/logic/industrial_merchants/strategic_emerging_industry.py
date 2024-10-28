from apps.api_internal import Error, MAX_PAGE, MAX_PAGE_SIZE
from apps.logic.industrial_merchants import validate_params_search_by_enterprise
from apps.logic.industrial_merchants.tag_info import query_mongo_paginate
from apps.model.industrial_merchants.strategic_emerging_industry import StrategicEmergingIndustry
from apps.utils.id_helper import name_id_to_la_id


@validate_params_search_by_enterprise
def logic_strategic_emerging_industry_search(keyword, keyword_type):
    """
    战略新兴产业企业搜索
    """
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
    # 验证翻页参数
    try:
        assert 0 < page_index <= MAX_PAGE
        assert 0 < page_size <= MAX_PAGE_SIZE
    except (AssertionError, TypeError):
        return 0, Error.PARAMS_ERROR, None

    query = {}
    if domain:
        query.update({'strategicEmergingIndustry.domain': domain})
    if first:
        query.update({'strategicEmergingIndustry.first': first})

    if not query:
        return 0, Error.PARAMS_ERROR, None

    result, total = query_mongo_paginate(
        StrategicEmergingIndustry, query, None, None, page=page_index, size=page_size
    )

    return 1, None, {
        'dataList': result,
        'dataCount': len(result),
        'dataPage': page_index,
        'dataTotal': total
    }
