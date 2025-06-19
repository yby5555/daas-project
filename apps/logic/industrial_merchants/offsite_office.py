from apps.api_internal import Error, MAX_PAGE_SIZE, MAX_PAGE
from apps.logic.industrial_merchants import query_mongo_paginate, validate_params_search_by_enterprise
from apps.model.industrial_merchants.offsite_office_group import OffsiteOfficeGroup
from apps.utils.id_helper import name_id_to_la_id


def logic_offsite_office_group_pagination(selection_type, designated_area, page_index, page_size):
    """
    异地办公翻页逻辑
    Args:
        selection_type:
        designated_area:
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
        area_list = designated_area.split(',')
        assert 1 <= len(area_list) <= 3
    except:
        return 0, Error.PARAMS_ERROR, None

    try:
        assert selection_type in [0, 1]
    except:
        return 0, Error.PARAMS_ERROR, None

    if len(area_list) == 3:
        query = {OffsiteOfficeGroup.Field.regAddressDistrictNotActive: 1}
    elif len(area_list) == 2:
        query = {OffsiteOfficeGroup.Field.regAddressCityNotActive: 1}
    else:
        query = {OffsiteOfficeGroup.Field.regAddressProvinceNotActive: 1}

    # 在地不在册
    if selection_type == 0:
        for field, value in zip(
            [
                OffsiteOfficeGroup.Field.activeProvince,
                OffsiteOfficeGroup.Field.activeCity,
                OffsiteOfficeGroup.Field.activeDistrict
            ],
            area_list
        ):
            query.update({field: value})
    # 在册不在地
    else:
        for field, value in zip(
            [
                OffsiteOfficeGroup.Field.address + '.province',
                OffsiteOfficeGroup.Field.address + '.city',
                OffsiteOfficeGroup.Field.address + '.district'
            ],
            area_list
        ):
            query.update({field: value})

    fields = [
        OffsiteOfficeGroup.Field._id,
        OffsiteOfficeGroup.Field.name,
        OffsiteOfficeGroup.Field.regNumber,
        OffsiteOfficeGroup.Field.socialCreditCode,
        OffsiteOfficeGroup.Field.legalRepresentative,
        OffsiteOfficeGroup.Field.regCapital,
        OffsiteOfficeGroup.Field.foundTime,
        OffsiteOfficeGroup.Field.address,
        OffsiteOfficeGroup.Field.activeProvince,
        OffsiteOfficeGroup.Field.activeCity,
        OffsiteOfficeGroup.Field.activeDistrict,
        OffsiteOfficeGroup.Field.isNationwideLayout,
        OffsiteOfficeGroup.Field.isProductionSeparation,
        OffsiteOfficeGroup.Field.isProductionIntegration,
    ]

    sort = [
        (OffsiteOfficeGroup.Field.foundTime, -1),
        (OffsiteOfficeGroup.Field.socialCreditCode, -1),
    ]
    result, total = query_mongo_paginate(OffsiteOfficeGroup, query, fields, sort, page=page_index, size=page_size,
                                         pop_id=False)
    for doc in result:
        doc['nameId'] = name_id_to_la_id(doc.pop(OffsiteOfficeGroup.Field._id))
        if selection_type == 0:
            doc['isOnSiteNotInRegister'] = 1
        else:
            doc['isInRegisterNotOnSite'] = 1
        
        # 字段补零
        for fill_zero_field in [
            OffsiteOfficeGroup.Field.isNationwideLayout,
            OffsiteOfficeGroup.Field.isProductionSeparation,
            OffsiteOfficeGroup.Field.isProductionIntegration,
        ]:
            if doc.get(fill_zero_field) is None:
                doc[fill_zero_field] = 0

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
def logic_offsite_office_group_search(keyword, keyword_type):
    """
    异地办公企业搜索
    Args:
        keyword:
        keyword_type:

    Returns:

    """
    fields = [
        OffsiteOfficeGroup.Field._id,
        OffsiteOfficeGroup.Field.name,
        OffsiteOfficeGroup.Field.regNumber,
        OffsiteOfficeGroup.Field.socialCreditCode,
        OffsiteOfficeGroup.Field.address,
        OffsiteOfficeGroup.Field.activeProvince,
        OffsiteOfficeGroup.Field.activeCity,
        OffsiteOfficeGroup.Field.activeDistrict,
        OffsiteOfficeGroup.Field.regAddressProvinceNotActive,  # 注册地址_省不在活跃地址_省内
        OffsiteOfficeGroup.Field.regAddressCityNotActive,  # 注册地址_市不在活跃地址_市内
        OffsiteOfficeGroup.Field.regAddressDistrictNotActive,  # 注册地址_区不在活跃地址_区内
        OffsiteOfficeGroup.Field.isNationwideLayout,
        OffsiteOfficeGroup.Field.isProductionSeparation,
        OffsiteOfficeGroup.Field.isProductionIntegration,
    ]

    if keyword_type == 'nameId':
        keyword_type = OffsiteOfficeGroup.Field._id

    result = OffsiteOfficeGroup.s_col.find_one({keyword_type: keyword}, fields)

    if result:
        # 字段补零
        for fill_zero_field in [
            OffsiteOfficeGroup.Field.regAddressProvinceNotActive,  # 注册地址_省不在活跃地址_省内
            OffsiteOfficeGroup.Field.regAddressCityNotActive,  # 注册地址_市不在活跃地址_市内
            OffsiteOfficeGroup.Field.regAddressDistrictNotActive,  # 注册地址_区不在活跃地址_区内
            OffsiteOfficeGroup.Field.isNationwideLayout,
            OffsiteOfficeGroup.Field.isProductionSeparation,
            OffsiteOfficeGroup.Field.isProductionIntegration,
        ]:
            if result.get(fill_zero_field) is None:
                result[fill_zero_field] = 0

        result['nameId'] = name_id_to_la_id(result.pop(OffsiteOfficeGroup.Field._id))
        req_info = {'nameId': result['nameId']}
        return 1, None, result, req_info
    else:
        return 0, Error.GET_DATA_FAIL, None, None