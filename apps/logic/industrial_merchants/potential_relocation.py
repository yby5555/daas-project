from apps.api_internal import Error, MAX_PAGE_SIZE, MAX_PAGE
from apps.logic.industrial_merchants import validate_params_search_by_enterprise
from apps.logic.industrial_merchants.tag_info import query_mongo_paginate
from apps.model.industrial_merchants.potential_relocation import PotentialRelocationGroup
from apps.utils.id_helper import name_id_to_la_id

lease_expire_mapping = {
    1: '0-1年',
    2: '1-2年',
    3: '2-3年',
    4: '3-4年',
    5: '4-5年',
}


def logic_potential_relocation_pagination(expand_type, province, city, district, page_index, page_size):
    """
    潜在搬迁翻页查询
    Args:
        expand_type: 潜在搬迁类型
            租赁临期企业
            人员扩张企业
            异址扩张企业
            异地中标企业
            法人变更企业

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
        assert expand_type in [
            '租赁临期企业',
            '人员扩张企业',
            '异址扩张企业',
            '异地中标企业',
            '法人变更企业',
        ]
    except:
        return 0, Error.PARAMS_ERROR, None

    query = {}
    if province:
        query.update({'address.province': province})
    if city:
        query.update({'address.city': city})
    if district:
        query.update({'address.district': district})

    fields = [
        PotentialRelocationGroup.Field._id,
        PotentialRelocationGroup.Field.name,
        PotentialRelocationGroup.Field.socialCreditCode,
        PotentialRelocationGroup.Field.regNumber,
        PotentialRelocationGroup.Field.address,
        PotentialRelocationGroup.Field.relocationRecommendReason,
    ]
    if expand_type == '租赁临期企业':
        query.update({
            PotentialRelocationGroup.Field.isLeaseExpireEnterprise: 1
        })
        fields.extend([
            PotentialRelocationGroup.Field.isLeaseExpireEnterprise,
            PotentialRelocationGroup.Field.nYearLeaseAboutToExpire,
        ])
    elif expand_type == '人员扩张企业':
        query.update({
            PotentialRelocationGroup.Field.isStaffExpandEnterprise: 1
        })
        fields.extend([
            PotentialRelocationGroup.Field.isStaffExpandEnterprise,
            PotentialRelocationGroup.Field.isStaffExpandIn3Month,
            PotentialRelocationGroup.Field.isStaffExpandIn6Month,
            PotentialRelocationGroup.Field.isStaffExpandIn12Month,
        ])
    elif expand_type == '异址扩张企业':
        query.update({
            PotentialRelocationGroup.Field.isDiffAreaExpandEnterprise: 1
        })
        fields.extend([
            PotentialRelocationGroup.Field.isDiffAreaExpandEnterprise,
            PotentialRelocationGroup.Field.recent3MonthExpandCities,
            PotentialRelocationGroup.Field.recent6MonthExpandCities,
            PotentialRelocationGroup.Field.recent12MonthExpandCities,
        ])
    elif expand_type == '异地中标企业':
        query.update({
            PotentialRelocationGroup.Field.isDiffAreaWinBidEnterprise: 1
        })
        fields.extend([
            PotentialRelocationGroup.Field.isDiffAreaWinBidEnterprise,
        ])
    elif expand_type == '法人变更企业':
        query.update({
            PotentialRelocationGroup.Field.isLegalRpAlterEnterprise: 1
        })
        fields.extend([
            PotentialRelocationGroup.Field.isLegalRpAlterEnterprise,
        ])

    sort = [
        (PotentialRelocationGroup.Field.socialCreditCode, -1),
    ]

    result, total = query_mongo_paginate(
        PotentialRelocationGroup, query, fields, sort, page=page_index, size=page_size, pop_id=False
    )
    for doc in result:
        doc['nameId'] = name_id_to_la_id(doc.pop(PotentialRelocationGroup.Field._id))
        if doc.get('nYearLeaseAboutToExpire'):
            doc['nYearLeaseAboutToExpire'] = lease_expire_mapping.get(doc['nYearLeaseAboutToExpire'])
            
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
def logic_potential_relocation_search(keyword, keyword_type):
    """
    潜在搬迁企业搜索
    Args:
        keyword:
        keyword_type:

    Returns:

    """
    if keyword_type == 'nameId':
        keyword_type = PotentialRelocationGroup.Field._id

    fields = [
        PotentialRelocationGroup.Field._id,
        PotentialRelocationGroup.Field.name,
        PotentialRelocationGroup.Field.socialCreditCode,
        PotentialRelocationGroup.Field.regNumber,
        PotentialRelocationGroup.Field.address,
        PotentialRelocationGroup.Field.isLeaseExpireEnterprise,
        PotentialRelocationGroup.Field.isStaffExpandEnterprise,
        PotentialRelocationGroup.Field.isDiffAreaExpandEnterprise,
        PotentialRelocationGroup.Field.isDiffAreaWinBidEnterprise,
        PotentialRelocationGroup.Field.isLegalRpAlterEnterprise,
        PotentialRelocationGroup.Field.relocationRecommendReason,
        PotentialRelocationGroup.Field.nYearLeaseAboutToExpire,
        PotentialRelocationGroup.Field.isStaffExpandIn3Month,
        PotentialRelocationGroup.Field.isStaffExpandIn6Month,
        PotentialRelocationGroup.Field.isStaffExpandIn12Month,
        PotentialRelocationGroup.Field.recent3MonthExpandCities,
        PotentialRelocationGroup.Field.recent6MonthExpandCities,
        PotentialRelocationGroup.Field.recent12MonthExpandCities,
    ]

    result = PotentialRelocationGroup.s_col.find_one({keyword_type: keyword}, fields)

    if result:
        # 字段补零
        for fill_zero_field in [
            PotentialRelocationGroup.Field.isLeaseExpireEnterprise,
            PotentialRelocationGroup.Field.isStaffExpandEnterprise,
            PotentialRelocationGroup.Field.isDiffAreaExpandEnterprise,
            PotentialRelocationGroup.Field.isDiffAreaWinBidEnterprise,
            PotentialRelocationGroup.Field.isLegalRpAlterEnterprise,
        ]:
            if result.get(fill_zero_field) is None:
                result[fill_zero_field] = 0
    
        if result.get('nYearLeaseAboutToExpire'):
            result['nYearLeaseAboutToExpire'] = lease_expire_mapping.get(result['nYearLeaseAboutToExpire'])
    
        result['nameId'] = name_id_to_la_id(result.pop(PotentialRelocationGroup.Field._id))
        req_info = {'nameId': result['nameId']}
        return 1, None, result, req_info
    else:
        return 0, Error.GET_DATA_FAIL, None, None
