# -*- coding: utf-8 -*-
"""
    innovation_ability.py
    ~~~~~~~



    :author: YangYongKeng
    :copyright: (c) 2024, Tungee
    :date created: 2024-11-14
    :python version: 3.6
"""
from apps.api_internal import Error, MAX_PAGE_SIZE, MAX_PAGE
from apps.logic.industrial_merchants import validate_params_search_by_enterprise, query_mongo_paginate
from apps.model.industrial_merchants.daas_enterprise import DaasEnterprise
from apps.model.industrial_merchants.technical_cooperation import TechnicalCooperation
from apps.model.industrial_merchants.technical_group import TechnicalGroup
from apps.model.industrial_merchants.technical_path import TechnicalPath
from apps.model.industrial_merchants.technical_transfer import TechnicalTransfer
from apps.utils.id_helper import name_id_to_la_id


@validate_params_search_by_enterprise
def logic_merchants_metrics_search(keyword, keyword_type):
    """
    招商维度指标查询
    Args:
        keyword:
        keyword_type:

    Returns:

    """
    fields = [
        DaasEnterprise.Field._id,
        DaasEnterprise.Field.name,
        DaasEnterprise.Field.socialCreditCode,
        DaasEnterprise.Field.regNumber,
        DaasEnterprise.Field.legalRepresentative,
        DaasEnterprise.Field.foundTime,
        DaasEnterprise.Field.regCapital,
        DaasEnterprise.Field.address,
        DaasEnterprise.Field.innovationAbility,
        DaasEnterprise.Field.innovationAbilityGrade,
    ]

    if keyword_type == 'nameId':
        keyword_type = DaasEnterprise.Field._id

    result = DaasEnterprise.s_col.find_one({keyword_type: keyword}, fields)

    if result and result.get(DaasEnterprise.Field.innovationAbility):
        result['nameId'] = name_id_to_la_id(result.pop(DaasEnterprise.Field._id))
        req_info = {'nameId': result['nameId']}
        return 1, None, result, req_info
    else:
        return 0, Error.GET_DATA_FAIL, None, None


def logic_merchants_metrics_pagination(
        innovation_ability_grade,
        invention_patent_grade,
        patent_growth_rate_grade,
        patent_layout_grade,
        tech_qualification_grade,
        industrial_layout_grade,
        industry_reputation_grade,
        page_index, page_size
):
    """
    招商画像筛选查询
    Args:
        innovation_ability_grade: 创新能力综合评级
        invention_patent_grade: 发明专利评级
        patent_growth_rate_grade: 专利增速评级
        patent_layout_grade: 专利布局评级
        tech_qualification_grade: 技术资质评级
        industrial_layout_grade: 产业布局评级
        industry_reputation_grade: 行业声望评级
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

    fields = [
        DaasEnterprise.Field._id,
        DaasEnterprise.Field.name,
        DaasEnterprise.Field.socialCreditCode,
        DaasEnterprise.Field.regNumber,
        DaasEnterprise.Field.legalRepresentative,
        DaasEnterprise.Field.foundTime,
        DaasEnterprise.Field.regCapital,
        DaasEnterprise.Field.address,
        DaasEnterprise.Field.innovationAbility,
        DaasEnterprise.Field.innovationAbilityGrade,
    ]

    query = {}
    for field, value in zip(
        [
            DaasEnterprise.Field.innovationAbilityGrade,
            DaasEnterprise.Field.innovationAbility + '.inventionPatentGrade',
            DaasEnterprise.Field.innovationAbility + '.patentGrowthRateGrade',
            DaasEnterprise.Field.innovationAbility + '.patentLayoutGrade',
            DaasEnterprise.Field.innovationAbility + '.techQualificationGrade',
            DaasEnterprise.Field.innovationAbility + '.industrialLayoutGrade',
            DaasEnterprise.Field.innovationAbility + '.industryReputationGrade',
        ],
        [
            innovation_ability_grade,
            invention_patent_grade,
            patent_growth_rate_grade,
            patent_layout_grade,
            tech_qualification_grade,
            industrial_layout_grade,
            industry_reputation_grade,
        ]
    ):
        if value:
            query.update({field: value})

    sort = [
        (DaasEnterprise.Field.foundTime, -1),
        (DaasEnterprise.Field.socialCreditCode, -1),
    ]

    result, total = query_mongo_paginate(
        DaasEnterprise, query, fields, sort, page=page_index, size=page_size, pop_id=False
    )
    for doc in result:
        doc['nameId'] = name_id_to_la_id(doc.pop(DaasEnterprise.Field._id))

    return 1, None, {
        'dataList': result,
        'dataCount': len(result),
        'dataPage': page_index,
        'dataTotal': total
    }


@validate_params_search_by_enterprise
def logic_technical_path(keyword, keyword_type, page_index, page_size):
    """
    技术路径查询
    Args:
        keyword:
        keyword_type:
        page_index:
        page_size:

    Returns:

    """
    enterprise_doc = DaasEnterprise.s_col.find_one(
        {keyword_type: keyword},
        [
            DaasEnterprise.Field._id,
            DaasEnterprise.Field.name,
            DaasEnterprise.Field.socialCreditCode,
            DaasEnterprise.Field.regNumber,
            DaasEnterprise.Field.legalRepresentative,
            DaasEnterprise.Field.regCapital,
            DaasEnterprise.Field.foundTime,
            DaasEnterprise.Field.address,
        ]
    )
    if not enterprise_doc:
        return 0, Error.GET_DATA_FAIL, None

    query = {
        TechnicalPath.Field.nameId: enterprise_doc[DaasEnterprise.Field._id]
    }

    fields = [
        TechnicalPath.Field.year,
        TechnicalPath.Field.patentTechCategory,
    ]

    sort = [
        (TechnicalPath.Field.year, -1),
    ]

    result, total = query_mongo_paginate(TechnicalPath, query, fields, sort, page=page_index, size=page_size)
    enterprise_doc[TechnicalPath.Field.nameId] = name_id_to_la_id(enterprise_doc.pop(DaasEnterprise.Field._id))

    return 1, None, {
        **enterprise_doc,
        'dataList': result,
        'dataCount': len(result),
        'dataPage': page_index,
        'dataTotal': total
    }


@validate_params_search_by_enterprise
def logic_technical_group(keyword, keyword_type, page_index, page_size):
    """
    技术族群查询
    Args:
        keyword:
        keyword_type:
        page_index:
        page_size:

    Returns:

    """
    enterprise_doc = DaasEnterprise.s_col.find_one(
        {keyword_type: keyword},
        [
            DaasEnterprise.Field._id,
            DaasEnterprise.Field.name,
            DaasEnterprise.Field.socialCreditCode,
            DaasEnterprise.Field.regNumber,
            DaasEnterprise.Field.legalRepresentative,
            DaasEnterprise.Field.regCapital,
            DaasEnterprise.Field.foundTime,
            DaasEnterprise.Field.address,
        ]
    )
    if not enterprise_doc:
        return 0, Error.GET_DATA_FAIL, None

    query = {
        TechnicalGroup.Field.nameId: enterprise_doc[DaasEnterprise.Field._id]
    }

    fields = [
        TechnicalGroup.Field.mainClass,  # 专利大类
        TechnicalGroup.Field.subClass,    # 专利小类
        TechnicalGroup.Field.mainGroup,  # 专利大组
        TechnicalGroup.Field.subGroup,    # 专利小组
        TechnicalGroup.Field.patentCount,  # 专利数量
        TechnicalGroup.Field.patentList,    # 专利列表
    ]

    sort = [
        (TechnicalGroup.Field.mainClass + '.label', 1),
        (TechnicalGroup.Field.subClass + '.label', 1),
        (TechnicalGroup.Field.mainGroup + '.label', 1),
        (TechnicalGroup.Field.subGroup + '.label', 1),
    ]

    result, total = query_mongo_paginate(TechnicalGroup, query, fields, sort, page=page_index, size=page_size)
    for doc in result:
        for patent in doc.get(TechnicalGroup.Field.patentList, []):
            patent['patentId'] = '_'.join(
                map(lambda i: name_id_to_la_id(i), patent['patentId'].split('_'))
            )
    enterprise_doc[TechnicalGroup.Field.nameId] = name_id_to_la_id(enterprise_doc.pop(DaasEnterprise.Field._id))

    return 1, None, {
        **enterprise_doc,
        'dataList': result,
        'dataCount': len(result),
        'dataPage': page_index,
        'dataTotal': total
    }


@validate_params_search_by_enterprise
def logic_technical_cooperation(keyword, keyword_type, page_index, page_size):
    """
    技术合作查询
    Args:
        keyword:
        keyword_type:
        page_index:
        page_size:

    Returns:

    """
    enterprise_doc = DaasEnterprise.s_col.find_one(
        {keyword_type: keyword},
        [
            DaasEnterprise.Field._id,
            DaasEnterprise.Field.name,
            DaasEnterprise.Field.socialCreditCode,
            DaasEnterprise.Field.regNumber,
            DaasEnterprise.Field.legalRepresentative,
            DaasEnterprise.Field.regCapital,
            DaasEnterprise.Field.foundTime,
            DaasEnterprise.Field.address,
        ]
    )
    if not enterprise_doc:
        return 0, Error.GET_DATA_FAIL, None

    query = {
        TechnicalCooperation.Field.nameId: enterprise_doc[DaasEnterprise.Field._id]
    }

    fields = [
        TechnicalCooperation.Field.partnerId,
        TechnicalCooperation.Field.partnerName,
        TechnicalCooperation.Field.patentList,
    ]

    sort = [
        (TechnicalCooperation.Field.partnerName, 1),
    ]

    result, total = query_mongo_paginate(TechnicalCooperation, query, fields, sort, page=page_index, size=page_size)
    enterprise_doc[TechnicalCooperation.Field.nameId] = name_id_to_la_id(enterprise_doc.pop(DaasEnterprise.Field._id))

    return 1, None, {
        **enterprise_doc,
        'dataList': result,
        'dataCount': len(result),
        'dataPage': page_index,
        'dataTotal': total
    }


@validate_params_search_by_enterprise
def logic_technical_transfer(keyword, keyword_type, page_index, page_size):
    """
    技术转让查询
    Args:
        keyword:
        keyword_type:
        page_index:
        page_size:

    Returns:

    """
    enterprise_doc = DaasEnterprise.s_col.find_one(
        {keyword_type: keyword},
        [
            DaasEnterprise.Field._id,
            DaasEnterprise.Field.name,
            DaasEnterprise.Field.socialCreditCode,
            DaasEnterprise.Field.regNumber,
            DaasEnterprise.Field.legalRepresentative,
            DaasEnterprise.Field.regCapital,
            DaasEnterprise.Field.foundTime,
            DaasEnterprise.Field.address,
        ]
    )
    if not enterprise_doc:
        return 0, Error.GET_DATA_FAIL, None

    query = {
        TechnicalTransfer.Field.transferorId: enterprise_doc[DaasEnterprise.Field._id]
    }

    fields = [
        TechnicalTransfer.Field.assigneeId,
        TechnicalTransfer.Field.assigneeName,
        TechnicalTransfer.Field.patentList,
    ]

    sort = [
        (TechnicalTransfer.Field.assigneeName, 1),
    ]

    result, total = query_mongo_paginate(TechnicalTransfer, query, fields, sort, page=page_index, size=page_size)
    for doc in result:
        if doc.get(TechnicalTransfer.Field.assigneeId):
            doc[TechnicalTransfer.Field.assigneeId] = name_id_to_la_id(doc[TechnicalTransfer.Field.assigneeId])

    enterprise_doc['nameId'] = name_id_to_la_id(enterprise_doc.pop(DaasEnterprise.Field._id))

    return 1, None, {
        **enterprise_doc,
        'dataList': result,
        'dataCount': len(result),
        'dataPage': page_index,
        'dataTotal': total
    }


@validate_params_search_by_enterprise
def logic_technical_assigned(keyword, keyword_type, page_index, page_size):
    """
    技术受让查询
    Args:
        keyword:
        keyword_type:
        page_index:
        page_size:

    Returns:

    """
    enterprise_doc = DaasEnterprise.s_col.find_one(
        {keyword_type: keyword},
        [
            DaasEnterprise.Field._id,
            DaasEnterprise.Field.name,
            DaasEnterprise.Field.socialCreditCode,
            DaasEnterprise.Field.regNumber,
            DaasEnterprise.Field.legalRepresentative,
            DaasEnterprise.Field.regCapital,
            DaasEnterprise.Field.foundTime,
            DaasEnterprise.Field.address,
        ]
    )
    if not enterprise_doc:
        return 0, Error.GET_DATA_FAIL, None

    query = {
        TechnicalTransfer.Field.assigneeId: enterprise_doc[DaasEnterprise.Field._id]
    }

    fields = [
        TechnicalTransfer.Field.transferorId,
        TechnicalTransfer.Field.transferorName,
        TechnicalTransfer.Field.patentList,
    ]

    sort = [
        (TechnicalTransfer.Field.transferorName, 1),
    ]

    result, total = query_mongo_paginate(TechnicalTransfer, query, fields, sort, page=page_index, size=page_size)
    for doc in result:
        if doc.get(TechnicalTransfer.Field.transferorId):
            doc[TechnicalTransfer.Field.transferorId] = name_id_to_la_id(doc[TechnicalTransfer.Field.transferorId])

    enterprise_doc['nameId'] = name_id_to_la_id(enterprise_doc.pop(DaasEnterprise.Field._id))

    return 1, None, {
        **enterprise_doc,
        'dataList': result,
        'dataCount': len(result),
        'dataPage': page_index,
        'dataTotal': total
    }
