from apps.api_internal import Error, MAX_PAGE_SIZE, MAX_PAGE
from apps.logic.industrial_merchants import validate_params_search_by_enterprise
from apps.logic.industrial_merchants.tag_info import query_mongo_paginate
from apps.model.industrial_merchants.high_potential_group import HighPotentialGroup
from apps.utils.id_helper import name_id_to_la_id


def logic_high_potential_group_pagination(potential_tag, province, city, district, page_index, page_size):
    """
    高潜客群翻页查询
    Args:
        potential_tag:
        province:
        city:
        district:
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

    try:
        assert potential_tag in [
            HighPotentialGroup.Field.isPotentialHighTechEnterprise,
            HighPotentialGroup.Field.isPotentialInnovativeSME,
            HighPotentialGroup.Field.isPotentialSpecializedAndNewSME,
            HighPotentialGroup.Field.isPotentialSpecializedAndNewGiant,
        ]
    except:
        return 0, Error.PARAMS_ERROR, None

    query = {potential_tag: 1}
    if province:
        query.update({'address.province': province})
    if city:
        query.update({'address.city': city})
    if district:
        query.update({'address.district': district})

    fields = [
        HighPotentialGroup.Field._id,
        HighPotentialGroup.Field.name,
        HighPotentialGroup.Field.socialCreditCode,
        HighPotentialGroup.Field.regNumber,
    ]
    if potential_tag == HighPotentialGroup.Field.isPotentialHighTechEnterprise:
        fields.extend([
            HighPotentialGroup.Field.isPotentialHighTechEnterprise,
            HighPotentialGroup.Field.potentialHighTechRecommendInfo,
        ])
    elif potential_tag == HighPotentialGroup.Field.isPotentialInnovativeSME:
        fields.extend([
            HighPotentialGroup.Field.isPotentialInnovativeSME,
            HighPotentialGroup.Field.potentialInnovativeSMERecommendInfo,
        ])
    elif potential_tag == HighPotentialGroup.Field.isPotentialSpecializedAndNewSME:
        fields.extend([
            HighPotentialGroup.Field.isPotentialSpecializedAndNewSME,
            HighPotentialGroup.Field.potentialSpecializedAndNewSMERecommendInfo,
        ])
    elif potential_tag == HighPotentialGroup.Field.isPotentialSpecializedAndNewGiant:
        fields.extend([
            HighPotentialGroup.Field.isPotentialSpecializedAndNewGiant,
            HighPotentialGroup.Field.potentialSpecializedAndNewGiantRecommendInfo,
        ])

    sort = [
        (HighPotentialGroup.Field.foundTime, -1),
        (HighPotentialGroup.Field.socialCreditCode, -1),
    ]

    result, total = query_mongo_paginate(
        HighPotentialGroup, query, fields, sort, page=page_index, size=page_size, pop_id=False
    )
    for doc in result:
        doc['nameId'] = name_id_to_la_id(doc.pop(HighPotentialGroup.Field._id))

    if result:
        return 1, None, {
            'dataList': result,
            'dataCount': len(result),
            'dataPage': page_index,
            'dataTotal': total
        }
    else:
        return 0, Error.GET_DATA_FAIL, None


@validate_params_search_by_enterprise
def logic_high_potential_group_search(keyword, keyword_type):
    """
    高潜客群企业搜索
    Args:
        keyword:
        keyword_type:

    Returns:

    """
    if keyword_type == 'nameId':
        keyword_type = HighPotentialGroup.Field._id

    fields = [
        HighPotentialGroup.Field._id,
        HighPotentialGroup.Field.name,
        HighPotentialGroup.Field.socialCreditCode,
        HighPotentialGroup.Field.regNumber,
        HighPotentialGroup.Field.legalRepresentative,
        HighPotentialGroup.Field.isPotentialHighTechEnterprise,
        HighPotentialGroup.Field.potentialHighTechRecommendInfo,
        HighPotentialGroup.Field.isPotentialInnovativeSME,
        HighPotentialGroup.Field.potentialInnovativeSMERecommendInfo,
        HighPotentialGroup.Field.isPotentialSpecializedAndNewSME,
        HighPotentialGroup.Field.potentialSpecializedAndNewSMERecommendInfo,
        HighPotentialGroup.Field.isPotentialSpecializedAndNewGiant,
        HighPotentialGroup.Field.potentialSpecializedAndNewGiantRecommendInfo,
    ]

    result = HighPotentialGroup.s_col.find_one({keyword_type: keyword}, fields)

    if result:
        result['nameId'] = name_id_to_la_id(result.pop(HighPotentialGroup.Field._id))
        req_info = {'nameId': result['nameId']}
        return 1, None, result, req_info
    else:
        return 0, Error.GET_DATA_FAIL, None, None
