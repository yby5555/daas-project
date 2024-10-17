from apps.api_internal import Error
from apps.model.industrial_merchants.high_potential_group import HighPotentialGroup
from apps.logic.industrial_merchants.tag_info import query_mongo_paginate
from apps.utils.common import strQ2B
from apps.utils.id_helper import la_id_to_name_id, name_id_to_la_id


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
        HighPotentialGroup.Field.legalRepresentative,
        HighPotentialGroup.Field.regCapital,
        HighPotentialGroup.Field.address,
        HighPotentialGroup.Field.foundTime,
        HighPotentialGroup.Field.firstIndustriesV2,
        HighPotentialGroup.Field.secondIndustriesV2,
        HighPotentialGroup.Field.thirdIndustriesV2,
        HighPotentialGroup.Field.fourthIndustriesV2,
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
            HighPotentialGroup.Field.potentialSpecializedAndNewSMERecommendReason,
        ])
    elif potential_tag == HighPotentialGroup.Field.isPotentialSpecializedAndNewGiant:
        fields.extend([
            HighPotentialGroup.Field.isPotentialSpecializedAndNewGiant,
            HighPotentialGroup.Field.potentialSpecializedAndNewGiantRecommendReason,
        ])

    sort = [
        (HighPotentialGroup.Field.foundTime, -1),
        (HighPotentialGroup.Field.socialCreditCode, -1),
    ]

    result, total = query_mongo_paginate(
        HighPotentialGroup, query, fields, sort,offset=page_index - 1, limit=page_size, pop_id=False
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


def logic_high_potential_group_search(keyword, keyword_type):
    """
    高潜客群企业搜索
    Args:
        keyword:
        keyword_type:

    Returns:

    """
    # 验证查询参数
    try:
        assert keyword_type in [
            'nameId',
            HighPotentialGroup.Field.name,
            HighPotentialGroup.Field.socialCreditCode,
            HighPotentialGroup.Field.regNumber,
        ]
    except AssertionError:
        return 0, Error.PARAMS_ERROR, None

    # nameId转换
    try:
        if keyword_type == 'nameId':
            keyword = la_id_to_name_id(keyword)
            keyword_type = HighPotentialGroup.Field._id
    except:
        return 0, Error.PARAMS_ERROR, None

    # 名称中文括号转换成英文括号
    if keyword_type == HighPotentialGroup.Field.name:
        keyword = strQ2B(keyword)

    result = HighPotentialGroup.s_col.find_one({keyword_type: keyword})

    if result:
        result['nameId'] = name_id_to_la_id(result.pop(HighPotentialGroup.Field._id))
        return 1, None, result
    else:
        return 0, Error.GET_DATA_FAIL, None
