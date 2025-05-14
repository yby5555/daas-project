#!/usr/bin/env python
# -*- coding:utf-8 -*-
"""
    enterprise_certificate.py
    ~~~~~~~~~~~~~~~~~~~~~~~
    

    
    :author: MartinFang
    :copyright: (c) 2025, Tungee
    :date created: 2025-04-24, 22:39:23
    :python version: 3.7
"""
import json
from copy import deepcopy
from apps.api_internal import Error, MAX_PAGE_SIZE, ES_MAX_PAGE_SIZE
from apps.utils.id_helper import la_id_to_name_id, name_id_to_la_id
from apps.model.enterprise.enterprise_certificate import EnterpriseCertificate
from apps.extensions.log import logger


def common_enterprise_certificate_handle(docs):
    """
    通用企业证书处理逻辑
    Args:
        docs:

    Returns:
    """
    if not docs:
        return None
    new_docs = []
    for doc in docs:
        doc.pop(EnterpriseCertificate.Field._id)
        new_docs.append(doc)

    return new_docs


def common_enterprise_certificate_mongo_search(model, search_query, fields, page_index=None, page_size=None):
    """
    企业证书通用mongo搜索
    Args:
        model:
        search_query:
        page_index:
        page_size:
        fields:

    Returns:
    """
    if page_size != None and page_index != None:
        skip = (page_index - 1) * page_size
        cursor = model.s_col.find(search_query, fields)
        total = model.s_col.count_documents(search_query)
        result_list = list(cursor.skip(skip).limit(page_size))
    else:
        total = model.s_col.count_documents(search_query)
        cursor = model.s_col.find(search_query, fields)
        result_list = list(cursor)
    return total, result_list


def handle_es_query(conf):
    """
    处理es筛选条件
    Args:
        conf:

    Returns:
    """
    filter_list = []  # 不参与评分的筛选条件
    must_list = []  # 参与评分的筛选条件
    must_not_list = []

    # 关键词
    match_keyword_search_list = []
    if conf.get('match_keyword'):
        match_keyword_search_list.append({
            "match_phrase": {
                'certCategory.short': conf['match_keyword']
            }
        })
        match_keyword_search_list.append({
            "match_phrase": {
                'certType.short': conf['match_keyword']
            }
        })

    if match_keyword_search_list:
        filter_list.append({
            'bool': {
                'should': match_keyword_search_list
            }
        })

    # 证书类别
    cert_type_search_list = []
    if conf.get('cert_type'):
        cert_type_list = json.loads(conf['cert_type'])
        for cert_type in cert_type_list:
            cert_type_search = []
            for index, cert_part in enumerate(cert_type.split(',')):
                if index == 0:
                    cert_type_search.append({
                        "term": {
                            EnterpriseCertificate.Field.certCategory: cert_part
                        }
                    })
                elif index == 1:
                    cert_type_search.append({
                        "term": {
                            EnterpriseCertificate.Field.certType: cert_part
                        }
                    })
            if cert_type_search:
                cert_type_search_list.append({
                    'bool': {
                        'filter': cert_type_search
                    }
                })
    if cert_type_search_list:
        filter_list.append({
            'bool': {
                'should': cert_type_search_list
            }
        })

        # for index, cert_type in enumerate(cert_type_list):
        #     if index == 0:
        #         filter_list.append({
        #             "term": {
        #                 EnterpriseCertificate.Field.certCategory: cert_type
        #             }
        #         })
        #     elif index == 1:
        #         filter_list.append({
        #             "term": {
        #                 EnterpriseCertificate.Field.certType: cert_type
        #             }
        #         })

    # 证书状态
    if conf.get('cert_status'):
        cert_status_list = conf['cert_status'].split(',')
        filter_list.append({
            'terms': {
                EnterpriseCertificate.Field.certStatus: cert_status_list
            }
        })

    # 证书编号
    if conf.get('cert_id'):
        filter_list.append({
            "term": {
                EnterpriseCertificate.Field.certId: conf['cert_id']
            }
        })

    # 证书分类
    if conf.get('cert_authority'):
        filter_list.append({
            "match_phrase": {
                EnterpriseCertificate.Field.certAuthority: conf['cert_authority']
            }
        })

    # 企业名
    if conf.get('name'):
        filter_list.append({
            'match_phrase': {
                EnterpriseCertificate.Field.name: conf['name']
            }
        })

    # 注册地址
    if conf.get('address'):
        address_list = conf['address'].split(',')
        for index, address in enumerate(address_list):
            if index == 0:
                filter_list.append({
                    "term": {
                        EnterpriseCertificate.Field.address_province: address
                    }
                })
            elif index == 1:
                filter_list.append({
                    "term": {
                        EnterpriseCertificate.Field.address_city: address
                    }
                })

    # 发证时间
    publish_time_range = {}
    if conf.get('cert_publish_time_start'):
        publish_time_range['gte'] = conf['cert_publish_time_start']
    if conf.get('cert_publish_time_end'):
        publish_time_range['lte'] = conf['cert_publish_time_end']
    if publish_time_range:
        filter_list.append({
            'range': {
                EnterpriseCertificate.Field.certPublishTime: publish_time_range
            }
        })

    # 证到期时间
    expire_time_range = {}
    if conf.get('cert_expire_time_start'):
        expire_time_range['gte'] = conf['cert_expire_time_start']
    if conf.get('cert_expire_time_end'):
        expire_time_range['lte'] = conf['cert_expire_time_end']
    if expire_time_range:
        filter_list.append({
            'range': {
                EnterpriseCertificate.Field.certExpireTime: expire_time_range
            }
        })

    bool_query = {
        "filter": filter_list,
        "must": must_list,
        "must_not": must_not_list,
    }

    return bool_query


def handle_enterprise_certificate_advance_search(conf, page_index, page_size, fields):
    """
    搜索企业证书
    Args:
        conf:
        page_index:
        page_size:
        fields:

    Returns:
    """
    query = {
        "bool": {
            "must": []
        }
    }
    bool_query = handle_es_query(conf=conf)
    query.update({
        "bool": bool_query
    })
    logger.info(query)
    # 排序条件
    sort = list()
    sort.append({
        EnterpriseCertificate.Field.certPublishTime: {
            "order": "desc"
        }
    })

    search_params = {
        "from": (page_index - 1) * page_size,
        "size": page_size,
        "query": query,  # 查询条件
        "_source": fields,
        "sort": sort,  # 排序规则
        "aggs": dict(),  # 目前搜索没有聚合条件
        "track_total_hits": True,  # 返回的total使用真实total，否则超过1w时，结果返回的total是 大于等于(gte)10000
        "track_scores": True,  # 是否无论如何也进行评分(有排序条件的时候，是不会计算评分的，_score为空)
    }

    enterprise_certificate_data = EnterpriseCertificate.es_connector.search(search_params)
    total = enterprise_certificate_data["hits"]["total"]["value"]
    hits = enterprise_certificate_data["hits"]["hits"]
    result_list = list()
    for hit in hits:
        result_list.append(hit['_source'])
    return total, result_list


def logic_enterprise_certificate_advance_search(conf, page_index, page_size):
    """
    企业证书高级筛选
    Args:
        conf:
        page_index:
        page_size:

    Returns:
    """
    # 验证查询参数
    try:
        assert page_index > 0 and page_size <= ES_MAX_PAGE_SIZE
    except AssertionError:
        return 0, Error.PARAMS_ERROR, None

    # 导出字段
    fields = [
        EnterpriseCertificate.Field.certCategory,
        EnterpriseCertificate.Field.certType,
        EnterpriseCertificate.Field.certId,
        EnterpriseCertificate.Field.certAuthority,
        EnterpriseCertificate.Field.certPublishTime,
        EnterpriseCertificate.Field.certExpireTime,
        EnterpriseCertificate.Field.name,
        EnterpriseCertificate.Field.addressValue,
        EnterpriseCertificate.Field.legalRepresentative,
        EnterpriseCertificate.Field.regCapital,
        EnterpriseCertificate.Field.socialCreditCode,
        EnterpriseCertificate.Field.enterpriseType,
        EnterpriseCertificate.Field.certStatus,
    ]

    total, result_list = handle_enterprise_certificate_advance_search(conf, page_index, page_size, fields)
    if result_list:
        return 1, None, {
            'dataList': result_list,
            'dataCount': len(result_list),
            'dataTotal': total
        }

    return 0, Error.GET_DATA_FAIL, None


def handle_enterprise_certificate_detail(result_list):
    """
    企业证书详情处理，多条证书合并为一条
    Args:
        result_list:

    Returns:
    """
    new_result = deepcopy(result_list[0])
    new_result.pop(EnterpriseCertificate.Field.name, None)
    new_result.pop(EnterpriseCertificate.Field.nameId, None)
    enterprise_list = []
    for result in result_list:
        enterprise = {}
        if result.get(EnterpriseCertificate.Field.name):
            enterprise['name'] = result[EnterpriseCertificate.Field.name]
        if result.get(EnterpriseCertificate.Field.nameId):
            enterprise['nameId'] = name_id_to_la_id(result[EnterpriseCertificate.Field.nameId])
        if enterprise:
            enterprise_list.append(enterprise)
    if enterprise_list:
        new_result[EnterpriseCertificate.Field.certEnterpriseList] = enterprise_list
    return new_result


def logic_enterprise_certificate_detail(cert_id):
    """
    企业证书详情
    Args:
        cert_id:

    Returns:
    """
    # 验证查询参数
    try:
        assert cert_id
    except AssertionError:
        return 0, Error.PARAMS_ERROR, None

    # 搜索条件
    search_query = {
        EnterpriseCertificate.Field.certId: cert_id
    }

    # 导出字段
    fields = [
        EnterpriseCertificate.Field.certId,
        EnterpriseCertificate.Field.name,
        EnterpriseCertificate.Field.nameId,
        EnterpriseCertificate.Field.certAuthority,
        EnterpriseCertificate.Field.certExpireTime,
        EnterpriseCertificate.Field.certPublishTime,
        EnterpriseCertificate.Field.certType,
        EnterpriseCertificate.Field.certStatus,
        EnterpriseCertificate.Field.certNameList,
        EnterpriseCertificate.Field.certAgentInfoList,
        EnterpriseCertificate.Field.certAlterInfoList,
        EnterpriseCertificate.Field.certAmbassadornList,
        EnterpriseCertificate.Field.certBasicInfoList,
        EnterpriseCertificate.Field.certAuthorityInfoList,
        EnterpriseCertificate.Field.certEnterpriseInfoList,
        EnterpriseCertificate.Field.certManufacturerInfoList,
        EnterpriseCertificate.Field.certOrgInfoList,
        EnterpriseCertificate.Field.certProductTypeAndLabList,
        EnterpriseCertificate.Field.certProducterInfoList,
        EnterpriseCertificate.Field.certRectificationInfoList,
        EnterpriseCertificate.Field.certSelfDeclarationInfoList,
        EnterpriseCertificate.Field.certSelfDeclarationOrgInfoList,
        EnterpriseCertificate.Field.certSelfDeclarationProductList,
    ]

    total, result_list = common_enterprise_certificate_mongo_search(EnterpriseCertificate, search_query, fields)
    result_list = common_enterprise_certificate_handle(result_list)
    if result_list:
        result = handle_enterprise_certificate_detail(result_list)
        return 1, None, result

    return 0, Error.GET_DATA_FAIL, None