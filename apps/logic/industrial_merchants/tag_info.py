import functools

from apps.api_internal import Error, MAX_PAGE_SIZE
from apps.model.industrial_merchants.daas_enterprise import DaasEnterprise
from apps.model.industrial_merchants.qualification import Qualification
from apps.model.industrial_merchants.rank_list import RankList
from apps.utils.common import strQ2B
from apps.utils.id_helper import la_id_to_name_id, name_id_to_la_id


def validate_params_search_by_enterprise(func):
    """
    验证根据企业信息查询的参数
    Args:
        func: 接口逻辑处理函数

    Returns:

    """

    @functools.wraps(func)
    def wrapped(keyword, keyword_type, page_index, page_size):
        # 验证查询参数
        try:
            assert keyword_type in [
                RankList.Field.name,
                RankList.Field.nameId,
                RankList.Field.socialCreditCode,
                RankList.Field.regNumber,
            ]
        except AssertionError:
            return 0, Error.PARAMS_ERROR, None

        # 验证翻页参数
        try:
            assert page_index > 0 and page_size <= MAX_PAGE_SIZE
        except (AssertionError, TypeError):
            return 0, Error.PARAMS_ERROR, None

        # nameId转换
        try:
            if keyword_type == RankList.Field.nameId:
                keyword = la_id_to_name_id(keyword)
        except:
            return 0, Error.PARAMS_ERROR, None

        # 名称中文括号转换成英文括号
        if keyword_type == RankList.Field.name:
            keyword = strQ2B(keyword)

        return func(keyword, keyword_type, page_index, page_size)

    return wrapped


def query_mongo_paginate(model, query, fields, sort, offset, limit, pop_id=True):
    """
    通用翻页查询
    Args:
        model:
        query:
        fields:
        sort:
        offset:
        limit:
        pop_id:

    Returns:

    """
    total = model.s_col.count_documents(query)
    if fields:
        cursor = model.s_col.find(query, fields)
    else:
        cursor = model.s_col.find(query)
    # 排序
    if sort:
        cursor = cursor.sort(sort)
    # 翻页
    if offset:
        cursor = cursor.skip(offset)
    if limit:
        cursor = cursor.limit(limit)

    result = []
    for doc in cursor:
        if pop_id:
            doc.pop('_id', None)
        result.append(doc)

    return result, total


@validate_params_search_by_enterprise
def logic_ranking_list_search(keyword, keyword_type, page_index, page_size):
    """
    企业榜单搜索
    """
    fields = [
        RankList.Field.rankingListType,
        RankList.Field.rankingListName,
        RankList.Field.rankingListYear,
        RankList.Field.rankingListLevel,
        RankList.Field.rankingListInstitution,
        RankList.Field.rankingListCompanyName,
        RankList.Field.rank,
        RankList.Field.name,
        RankList.Field.socialCreditCode,
        RankList.Field.regNumber,
    ]

    if keyword_type == RankList.Field.name:
        query = {
            '$or': [
                {RankList.Field.name: keyword},
                {RankList.Field.rankingListCompanyName: keyword},
            ]
        }
    else:
        query = {
            keyword_type: keyword
        }

    sort = [
        (RankList.Field.rankingListYear, -1),
        (RankList.Field.rankingListType, 1),
    ]
    result, total = query_mongo_paginate(RankList, query, fields, sort, offset=page_index - 1, limit=page_size)
    for doc in result:
        company_name = doc.pop(RankList.Field.name, None) or doc.get(RankList.Field.rankingListCompanyName)
        doc[RankList.Field.rankingListCompanyName] = company_name

    if result:
        return 1, None, {
            'dataList': result,
            'dataCount': len(result),
            'dataPage': page_index,
            'dataTotal': total
        }
    else:
        return 0, Error.GET_DATA_FAIL, None


def logic_ranking_list_pagination(rank_list_type, rank_list_year, page_index, page_size):
    """
    榜单翻页
    """
    # 验证翻页参数
    try:
        assert page_index > 0 and page_size <= MAX_PAGE_SIZE
    except (AssertionError, TypeError):
        return 0, Error.PARAMS_ERROR, None

    fields = [
        RankList.Field.rankingListType,
        RankList.Field.rankingListName,
        RankList.Field.rankingListYear,
        RankList.Field.rankingListLevel,
        RankList.Field.rankingListInstitution,
        RankList.Field.rankingListCompanyName,
        RankList.Field.rank,
        RankList.Field.name,
        RankList.Field.socialCreditCode,
        RankList.Field.regNumber,
    ]

    query = {}
    if rank_list_type:
        query.update({RankList.Field.rankingListType: rank_list_type})
    if rank_list_year:
        query.update({RankList.Field.rankingListYear: rank_list_year})

    sort = [
        (RankList.Field.rankingListYear, -1),
        (RankList.Field.rankingListType, 1),
        (RankList.Field.rank, 1),
    ]

    result, total = query_mongo_paginate(RankList, query, fields, sort, offset=page_index - 1, limit=page_size)
    for doc in result:
        company_name = doc.pop(RankList.Field.name, None) or doc.get(RankList.Field.rankingListCompanyName)
        doc[RankList.Field.rankingListCompanyName] = company_name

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
def logic_qualification_search(keyword, keyword_type, page_index, page_size):
    fields = [
        Qualification.Field.qualificationClasses,
        Qualification.Field.qualificationType,
        Qualification.Field.qualificationLevel,
        Qualification.Field.publishYear,
        Qualification.Field.publishDate,
        Qualification.Field.agency,
        Qualification.Field.greenProducts,
        Qualification.Field.highTechIndustryList,
        Qualification.Field.name,
        Qualification.Field.socialCreditCode,
        Qualification.Field.regNumber,
    ]

    query = {keyword_type: keyword}

    sort = [
        (Qualification.Field.publishDate, -1),
        (Qualification.Field.qualificationType, 1),
    ]

    result, total = query_mongo_paginate(Qualification, query, fields, sort, offset=page_index - 1, limit=page_size)

    if result:
        return 1, None, {
            'dataList': result,
            'dataCount': len(result),
            'dataPage': page_index,
            'dataTotal': total
        }
    else:
        return 0, Error.GET_DATA_FAIL, None


def logic_qualification_paginate(qualification_class, qualification_type, publish_year, page_index, page_size):
    """
    资质查询翻页
    Args:
        qualification_class:
        qualification_type:
        publish_year:
        page_index:
        page_size:

    Returns:

    """
    fields = [
        Qualification.Field.qualificationClasses,
        Qualification.Field.qualificationType,
        Qualification.Field.qualificationLevel,
        Qualification.Field.publishYear,
        Qualification.Field.publishDate,
        Qualification.Field.agency,
        Qualification.Field.greenProducts,
        Qualification.Field.highTechIndustryList,
        Qualification.Field.name,
        Qualification.Field.socialCreditCode,
        Qualification.Field.regNumber,
    ]

    query = {}
    if qualification_class:
        query.update({Qualification.Field.qualificationClasses: qualification_class})
    if qualification_type:
        query.update({Qualification.Field.qualificationType: qualification_type})
    if publish_year:
        query.update({Qualification.Field.publishYear: publish_year})

    sort = [
        (Qualification.Field.publishDate, -1),
        (Qualification.Field.qualificationType, 1),
    ]

    result, total = query_mongo_paginate(Qualification, query, fields, sort, offset=page_index - 1, limit=page_size)

    if result:
        return 1, None, {
            'dataList': result,
            'dataCount': len(result),
            'dataPage': page_index,
            'dataTotal': total
        }
    else:
        return 0, Error.GET_DATA_FAIL, None


def logic_enterprise_scale_pagination(
        enterprise_size, is_industry, is_service, is_wholesale_retail, is_acmd_catering,
        page_index, page_size
):
    """
    根据企业规模查询
    Args:
        enterprise_size:
        is_industry:
        is_service:
        is_wholesale_retail:
        is_acmd_catering:
        page_index:
        page_size:

    Returns:

    """
    fields = [
        DaasEnterprise.Field._id,
        DaasEnterprise.Field.name,
        DaasEnterprise.Field.socialCreditCode,
        DaasEnterprise.Field.regNumber,
        DaasEnterprise.Field.enterpriseSize,
        DaasEnterprise.Field.isAboveScaleIndustry,
        DaasEnterprise.Field.isAboveScaleService,
        DaasEnterprise.Field.isAboveScaleWholesaleRetail,
        DaasEnterprise.Field.isAboveScaleAccommodationCatering,
    ]

    query = {}
    if enterprise_size:
        query.update({DaasEnterprise.Field.enterpriseSize: enterprise_size})
    if is_industry:
        query.update({DaasEnterprise.Field.isAboveScaleIndustry: 1})
    if is_service:
        query.update({DaasEnterprise.Field.isAboveScaleService: 1})
    if is_wholesale_retail:
        query.update({DaasEnterprise.Field.isAboveScaleWholesaleRetail: 1})
    if is_acmd_catering:
        query.update({DaasEnterprise.Field.isAboveScaleAccommodationCatering: 1})

    total = DaasEnterprise.s_col.count_documents(query)

    # 获取分页游标（上一页的最后一条）
    # page_cursor = request.cookies.get('page_cursor')
    # if page_cursor:
    #     query[DaasEnterprise.Field._id] = {'$gt': la_id_to_name_id(page_cursor)}

    cursor = DaasEnterprise.s_col.find(
        query, fields
    ).sort([(DaasEnterprise.Field._id, 1)]).skip(page_index - 1).limit(page_size)

    result = []
    for doc in cursor:
        doc['nameId'] = name_id_to_la_id(doc.pop(DaasEnterprise.Field._id))
        result.append(doc)

    if result:
        return 1, None, {
            'dataList': result,
            'dataCount': len(result),
            'dataPage': page_index,
            'dataTotal': total
        }
    else:
        return 0, Error.GET_DATA_FAIL, None


def logic_enterprise_scale_search(keyword, keyword_type):
    """
    企业规模搜索接口
    Args:
        keyword:
        keyword_type:

    Returns:

    """
    # 验证查询参数
    try:
        assert keyword_type in [
            RankList.Field.name,
            RankList.Field.nameId,
            RankList.Field.socialCreditCode,
            RankList.Field.regNumber,
        ]
    except AssertionError:
        return 0, Error.PARAMS_ERROR, None

    # nameId转换
    try:
        if keyword_type == RankList.Field.nameId:
            keyword = la_id_to_name_id(keyword)
    except:
        return 0, Error.PARAMS_ERROR, None

    # 名称中文括号转换成英文括号
    if keyword_type == RankList.Field.name:
        keyword = strQ2B(keyword)

    fields = [
        DaasEnterprise.Field._id,
        DaasEnterprise.Field.name,
        DaasEnterprise.Field.socialCreditCode,
        DaasEnterprise.Field.regNumber,
        DaasEnterprise.Field.enterpriseSize,
        DaasEnterprise.Field.isAboveScaleIndustry,
        DaasEnterprise.Field.isAboveScaleService,
        DaasEnterprise.Field.isAboveScaleWholesaleRetail,
        DaasEnterprise.Field.isAboveScaleAccommodationCatering,
    ]

    result = DaasEnterprise.s_col.find_one({keyword_type: keyword}, fields)
    result['nameId'] = name_id_to_la_id(result.pop(DaasEnterprise.Field._id))

    if result:
        return 1, None, result
    else:
        return 0, Error.GET_DATA_FAIL, None


def logic_merchants_tags_pagination(tag, page_index, page_size):
    """
    商机指标查询接口
    Args:
        tag:
        page_index:
        page_size:

    Returns:

    """
    # 验证翻页参数
    try:
        assert page_index > 0 and page_size <= MAX_PAGE_SIZE
    except (AssertionError, TypeError):
        return 0, Error.PARAMS_ERROR, None

    # 验证查询标签
    try:
        assert tag in [
            'nYearLeaseAboutToExpire1',
            'nYearLeaseAboutToExpire2',
            'nYearLeaseAboutToExpire3',
            'nYearLeaseAboutToExpire4',
            'nYearLeaseAboutToExpire5',
            DaasEnterprise.Field.isStaffExpandIn3Month,
            DaasEnterprise.Field.isStaffExpandIn6Month,
            DaasEnterprise.Field.isStaffExpandIn12Month,
            DaasEnterprise.Field.isFoundSubsidiaryIn3Month,
            DaasEnterprise.Field.isCancelSubsidiaryIn3Month,
            DaasEnterprise.Field.isFoundBranchIn3Month,
            DaasEnterprise.Field.isCancelBranchIn3Month,
            DaasEnterprise.Field.isExpandNewCityIn3Month,
            DaasEnterprise.Field.isExpandNewCityIn6Month,
            DaasEnterprise.Field.isExpandNewCityIn12Month,
            DaasEnterprise.Field.isNewFinancingIn3Month,
            DaasEnterprise.Field.isNewFinancingIn6Month,
            DaasEnterprise.Field.isNewFinancingIn12Month,
            DaasEnterprise.Field.isDiffAreaWinBidIn3Month,
            DaasEnterprise.Field.isDiffAreaWinBidIn6Month,
            DaasEnterprise.Field.isDiffAreaWinBidIn12Month,
            DaasEnterprise.Field.isLegalRpAlterIn3Month,
            DaasEnterprise.Field.isLegalRpAlterIn6Month,
            DaasEnterprise.Field.isLegalRpAlterIn12Month,
            DaasEnterprise.Field.qualificationIn6MonthList,
            DaasEnterprise.Field.qualificationIn12MonthList,
            DaasEnterprise.Field.isRegCapInc30PercentIn1Month,
            DaasEnterprise.Field.isRegCapInc30PercentIn3Month,
            DaasEnterprise.Field.isRegCapDec30PercentIn1Month,
            DaasEnterprise.Field.isRegCapDec30PercentIn3Month,
            DaasEnterprise.Field.isNewTrademarkIn1Month,
            DaasEnterprise.Field.isNewTrademarkIn3Month,
            DaasEnterprise.Field.isRegAddressAlterIn1Month,
            DaasEnterprise.Field.isRegAddressAlterIn3Month,
        ]
    except (AssertionError,):
        return 0, Error.PARAMS_ERROR, None

    fields = [
        DaasEnterprise.Field._id,
        DaasEnterprise.Field.name,
        DaasEnterprise.Field.socialCreditCode,
        DaasEnterprise.Field.regNumber,
        DaasEnterprise.Field.nYearLeaseAboutToExpire,
        DaasEnterprise.Field.isStaffExpandIn3Month,
        DaasEnterprise.Field.isStaffExpandIn6Month,
        DaasEnterprise.Field.isStaffExpandIn12Month,
        DaasEnterprise.Field.isFoundSubsidiaryIn3Month,
        DaasEnterprise.Field.isCancelSubsidiaryIn3Month,
        DaasEnterprise.Field.isFoundBranchIn3Month,
        DaasEnterprise.Field.isCancelBranchIn3Month,
        DaasEnterprise.Field.isExpandNewCityIn3Month,
        DaasEnterprise.Field.isExpandNewCityIn6Month,
        DaasEnterprise.Field.isExpandNewCityIn12Month,
        DaasEnterprise.Field.isNewFinancingIn3Month,
        DaasEnterprise.Field.isNewFinancingIn6Month,
        DaasEnterprise.Field.isNewFinancingIn12Month,
        DaasEnterprise.Field.isDiffAreaWinBidIn3Month,
        DaasEnterprise.Field.isDiffAreaWinBidIn6Month,
        DaasEnterprise.Field.isDiffAreaWinBidIn12Month,
        DaasEnterprise.Field.isLegalRpAlterIn3Month,
        DaasEnterprise.Field.isLegalRpAlterIn6Month,
        DaasEnterprise.Field.isLegalRpAlterIn12Month,
        DaasEnterprise.Field.qualificationIn6MonthList,
        DaasEnterprise.Field.qualificationIn12MonthList,
        DaasEnterprise.Field.isRegCapInc30PercentIn1Month,
        DaasEnterprise.Field.isRegCapInc30PercentIn3Month,
        DaasEnterprise.Field.isRegCapDec30PercentIn1Month,
        DaasEnterprise.Field.isRegCapDec30PercentIn3Month,
        DaasEnterprise.Field.isNewTrademarkIn1Month,
        DaasEnterprise.Field.isNewTrademarkIn3Month,
        DaasEnterprise.Field.isRegAddressAlterIn1Month,
        DaasEnterprise.Field.isRegAddressAlterIn3Month,
    ]

    if tag.startswith('nYearLeaseAboutToExpire'):
        query = {'nYearLeaseAboutToExpire': int(tag[-1])}
    else:
        query = {tag: 1}

    total = DaasEnterprise.s_col.count_documents(query)

    # 获取分页游标（上一页的最后一条）
    # page_cursor = request.cookies.get('page_cursor')
    # if page_cursor:
    #     query[DaasEnterprise.Field._id] = {'$gt': la_id_to_name_id(page_cursor)}

    cursor = DaasEnterprise.s_col.find(
        query, fields
    ).sort([(DaasEnterprise.Field._id, 1)]).skip(page_index - 1).limit(page_size)

    result = []
    for doc in cursor:
        doc['nameId'] = name_id_to_la_id(doc.pop(DaasEnterprise.Field._id))
        result.append(doc)

    if result:
        return 1, None, {
            'dataList': result,
            'dataCount': len(result),
            'dataPage': page_index,
            'dataTotal': total
        }
    else:
        return 0, Error.GET_DATA_FAIL, None


def logic_merchants_tags_search(keyword, keyword_type):
    """
    商机指标搜索接口
    Args:
        keyword:
        keyword_type:

    Returns:

    """
    # 验证查询参数
    try:
        assert keyword_type in [
            RankList.Field.name,
            RankList.Field.nameId,
            RankList.Field.socialCreditCode,
            RankList.Field.regNumber,
        ]
    except AssertionError:
        return 0, Error.PARAMS_ERROR, None

    # nameId转换
    try:
        if keyword_type == RankList.Field.nameId:
            keyword = la_id_to_name_id(keyword)
    except:
        return 0, Error.PARAMS_ERROR, None

    # 名称中文括号转换成英文括号
    if keyword_type == RankList.Field.name:
        keyword = strQ2B(keyword)

    fields = [
        DaasEnterprise.Field._id,
        DaasEnterprise.Field.name,
        DaasEnterprise.Field.socialCreditCode,
        DaasEnterprise.Field.regNumber,
        DaasEnterprise.Field.nYearLeaseAboutToExpire,
        DaasEnterprise.Field.isStaffExpandIn3Month,
        DaasEnterprise.Field.isStaffExpandIn6Month,
        DaasEnterprise.Field.isStaffExpandIn12Month,
        DaasEnterprise.Field.isFoundSubsidiaryIn3Month,
        DaasEnterprise.Field.isCancelSubsidiaryIn3Month,
        DaasEnterprise.Field.isFoundBranchIn3Month,
        DaasEnterprise.Field.isCancelBranchIn3Month,
        DaasEnterprise.Field.isExpandNewCityIn3Month,
        DaasEnterprise.Field.isExpandNewCityIn6Month,
        DaasEnterprise.Field.isExpandNewCityIn12Month,
        DaasEnterprise.Field.isNewFinancingIn3Month,
        DaasEnterprise.Field.isNewFinancingIn6Month,
        DaasEnterprise.Field.isNewFinancingIn12Month,
        DaasEnterprise.Field.isDiffAreaWinBidIn3Month,
        DaasEnterprise.Field.isDiffAreaWinBidIn6Month,
        DaasEnterprise.Field.isDiffAreaWinBidIn12Month,
        DaasEnterprise.Field.isLegalRpAlterIn3Month,
        DaasEnterprise.Field.isLegalRpAlterIn6Month,
        DaasEnterprise.Field.isLegalRpAlterIn12Month,
        DaasEnterprise.Field.qualificationIn6MonthList,
        DaasEnterprise.Field.qualificationIn12MonthList,
        DaasEnterprise.Field.isRegCapInc30PercentIn1Month,
        DaasEnterprise.Field.isRegCapInc30PercentIn3Month,
        DaasEnterprise.Field.isRegCapDec30PercentIn1Month,
        DaasEnterprise.Field.isRegCapDec30PercentIn3Month,
        DaasEnterprise.Field.isNewTrademarkIn1Month,
        DaasEnterprise.Field.isNewTrademarkIn3Month,
        DaasEnterprise.Field.isRegAddressAlterIn1Month,
        DaasEnterprise.Field.isRegAddressAlterIn3Month,
    ]

    result = DaasEnterprise.s_col.find_one({keyword_type: keyword}, fields)
    result['nameId'] = name_id_to_la_id(result.pop(DaasEnterprise.Field._id))

    if result:
        return 1, None, result
    else:
        return 0, Error.GET_DATA_FAIL, None
