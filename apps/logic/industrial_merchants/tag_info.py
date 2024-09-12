import functools

from apps.api_internal import Error, MAX_PAGE_SIZE
from apps.model.industrial_merchants.qualification import Qualification
from apps.model.industrial_merchants.rank_list import RankList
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

    total = RankList.s_col.count_documents(query)
    cursor = RankList.s_col.find(query, fields).sort(sort)

    result_list = []
    offset = page_index - 1
    for doc in cursor.skip(offset * page_size).limit(page_size):
        doc.pop(RankList.Field._id, None)
        company_name = doc.pop(RankList.Field.name, None) or doc.get(RankList.Field.rankingListCompanyName)
        doc[RankList.Field.rankingListCompanyName] = company_name
        result_list.append(doc)

    if result_list:
        return 1, None, {
            'dataList': result_list,
            'dataCount': len(result_list),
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

    total = RankList.s_col.count_documents(query)
    cursor = RankList.s_col.find(query, fields).sort(sort)

    result_list = []
    offset = page_index - 1
    for doc in cursor.skip(offset * page_size).limit(page_size):
        doc.pop(RankList.Field._id, None)
        company_name = doc.pop(RankList.Field.name, None) or doc.get(RankList.Field.rankingListCompanyName)
        doc[RankList.Field.rankingListCompanyName] = company_name
        result_list.append(doc)

    if result_list:
        return 1, None, {
            'dataList': result_list,
            'dataCount': len(result_list),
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
    ]

    query = {keyword_type: keyword}

    sort = [
        (Qualification.Field.publishDate, -1),
        (Qualification.Field.qualificationType, 1),
    ]

    total = Qualification.s_col.count_documents(query)
    cursor = Qualification.s_col.find(query, fields).sort(sort)

    result_list = []
    offset = page_index - 1
    for doc in cursor.skip(offset * page_size).limit(page_size):
        doc.pop(Qualification.Field._id, None)
        result_list.append(doc)

    if result_list:
        return 1, None, {
            'dataList': result_list,
            'dataCount': len(result_list),
            'dataPage': page_index,
            'dataTotal': total
        }
    else:
        return 0, Error.GET_DATA_FAIL, None
