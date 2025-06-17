#!/usr/bin/env python
# -*- coding:utf-8 -*-
"""
    recruiting.py
    ~~~~~~~~~~~~~~~~~~~~~~~
    

    
    :author: MartinFang
    :copyright: (c) 2025, Tungee
    :date created: 2025-06-16, 15:01:32
    :python version: 3.7
"""
import json
from copy import deepcopy
from apps.api_internal import Error, MAX_PAGE_SIZE, ES_MAX_PAGE_SIZE
from apps.utils.id_helper import la_id_to_name_id, name_id_to_la_id
from apps.model.enterprise.recruiting import Recruiting
from apps.extensions.log import logger
from apps.configs.recruiting_source_config import RECRUITING_SOURCE_REVERSE_MAPPING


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

    # 企业名
    if conf.get(Recruiting.Field.name):
        filter_list.append({
            "term": {
                Recruiting.Field.name+'.keyword': conf[Recruiting.Field.name]
            }
        })

    # 企业id
    if conf.get(Recruiting.Field.nameId):
        filter_list.append({
            "term": {
                Recruiting.Field.nameId: conf[Recruiting.Field.nameId]
            }
        })

    # 企业注册号
    if conf.get(Recruiting.Field.regNumber):
        filter_list.append({
            "term": {
                Recruiting.Field.nameId: la_id_to_name_id(conf[Recruiting.Field.nameId])
            }
        })

    # 企业社会信用代码
    if conf.get(Recruiting.Field.socialCreditCode):
        filter_list.append({
            "term": {
                Recruiting.Field.socialCreditCode: conf[Recruiting.Field.socialCreditCode]
            }
        })

    # 招聘岗位名
    if conf.get('recruiting_name'):
        filter_list.append({
            "match_phrase": {
                Recruiting.Field.recruitingName: conf['recruiting_name']
            }
        })

    # 岗位描述
    if conf.get('recruiting_desc'):
        filter_list.append({
            "match_phrase": {
                Recruiting.Field.recruitingDesc: conf['recruiting_desc']
            }
        })

    # 来源等于任一
    if conf.get('rec_source_in'):
        rec_source_in_list = conf['rec_source_in'].split(',')
        filter_list.append({
            'terms': {
                Recruiting.Field.recruitingSource: rec_source_in_list
            }
        })

    # 不等于所有
    if conf.get('rec_source_nin'):
        rec_source_nin_list = conf['rec_source_nin'].split(',')
        must_not_list.append({
            'terms': {
                Recruiting.Field.recruitingSource: rec_source_nin_list
            }
        })

    # 学历要求
    if conf.get('recruiting_education'):
        recruiting_education_list = conf['recruiting_education'].split(',')
        filter_list.append({
            'terms': {
                Recruiting.Field.recruitingEducation: recruiting_education_list
            }
        })

    # 岗位类型
    if conf.get('recruiting_type'):
        filter_list.append({
            "term": {
                Recruiting.Field.recruitingType: conf['recruiting_type']
            }
        })

    # 岗位人数
    if conf.get('recruiting_count_max'):
        filter_list.append({
            'range': {
                Recruiting.Field.recruitingCount + '.min': {
                    'lte': conf['recruiting_count_max']
                }
            }
        })

    if conf.get('recruiting_count_min'):
        filter_list.append({
            'range': {
                Recruiting.Field.recruitingCount + '.max': {
                    'gte': conf['recruiting_count_min']
                }
            }
        })

    # 岗位薪水
    if conf.get('working_salary_max'):
        filter_list.append({
            'range': {
                Recruiting.Field.workingSalary + '.min': {
                    'lte': conf['working_salary_max']
                }
            }
        })

    if conf.get('working_salary_min'):
        filter_list.append({
            'range': {
                Recruiting.Field.workingSalary + '.max': {
                    'gte': conf['working_salary_min']
                }
            }
        })

    # 工作经验
    if conf.get('working_seniority_max'):
        filter_list.append({
            'range': {
                Recruiting.Field.workingSeniority + '.min': {
                    'lte': conf['working_seniority_max']
                }
            }
        })

    if conf.get('working_seniority_min'):
        filter_list.append({
            'range': {
                Recruiting.Field.workingSeniority + '.max': {
                    'gte': conf['working_seniority_min']
                }
            }
        })

    # 岗位发布时间
    rec_pub_time_range = {}
    if conf.get('rec_pub_time_start'):
        rec_pub_time_range['gte'] = conf['rec_pub_time_start']
    if conf.get('rec_pub_time_end'):
        rec_pub_time_range['lte'] = conf['rec_pub_time_end']
    if rec_pub_time_range:
        filter_list.append({
            'range': {
                Recruiting.Field.recruitingPublishedTime: rec_pub_time_range
            }
        })

    # 招聘地点
    if conf.get('recruiting_district'):
        recruiting_district_list = conf['recruiting_district'].split(',')
        for index, recruiting_district in enumerate(recruiting_district_list):
            if index == 0:
                filter_list.append({
                    "term": {
                        Recruiting.Field.recruitingDistrict+'.province': recruiting_district
                    }
                })
            elif index == 1:
                filter_list.append({
                    "term": {
                        Recruiting.Field.recruitingDistrict+'.city': recruiting_district
                    }
                })

    # 工作地址
    if conf.get('working_address'):
        working_address_list = conf['working_address'].split(',')
        for index, working_address in enumerate(working_address_list):
            if index == 0:
                filter_list.append({
                    "term": {
                        Recruiting.Field.workingAddress+'.province': working_address
                    }
                })
            elif index == 1:
                filter_list.append({
                    "term": {
                        Recruiting.Field.workingAddress+'.city': working_address
                    }
                })

    bool_query = {
        "filter": filter_list,
        "must": must_list,
        "must_not": must_not_list,
    }

    return bool_query


def handle_enterprise_recruiting_advance_search(conf, page_index, page_size, fields):
    """
    搜索企业招聘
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
        Recruiting.Field.recruitingPublishedTime: {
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

    enterprise_certificate_data = Recruiting.es_connector.search(search_params)
    total = enterprise_certificate_data["hits"]["total"]["value"]
    hits = enterprise_certificate_data["hits"]["hits"]
    result_list = list()
    for hit in hits:
        result_list.append(hit['_source'])
    return total, result_list


def handle_enterprise_recruiting_advance_search_result_list(result_list):
    """
    处理企业招聘高筛数据结果
    Args:
        result_list:

    Returns:
    """
    name_id = result_list[0][Recruiting.Field.nameId]
    new_result_list = list()
    for result in result_list:
        # result.pop(Recruiting.Field._id, None)
        if result.get(Recruiting.Field.recruitingSource):
            translate_source = RECRUITING_SOURCE_REVERSE_MAPPING.get(result[Recruiting.Field.recruitingSource])
            if translate_source:
                result[Recruiting.Field.recruitingSource] = translate_source
        new_result_list.append(result)
    return name_id, new_result_list


def logic_enterprise_recruiting_advance_search(conf, keyword_type, match_keyword, page_index, page_size):
    """
    企业招聘高级筛选
    Args:
        conf:
        keyword_type:
        match_keyword:
        page_index:
        page_size:

    Returns:
    """
    # 验证查询参数
    try:
        assert page_index > 0 and page_size <= ES_MAX_PAGE_SIZE
        assert match_keyword
        assert keyword_type in [
            Recruiting.Field.nameId,
            Recruiting.Field.name,
            Recruiting.Field.socialCreditCode,
            Recruiting.Field.regNumber,
        ]
    except AssertionError:
        return 0, Error.PARAMS_ERROR, None, None

    # 导出字段
    fields = [
        Recruiting.Field.name,
        Recruiting.Field.nameId,
        Recruiting.Field.recruitingSource,
        Recruiting.Field.recruitingName,
        Recruiting.Field.recruitingCity,
        Recruiting.Field.recruitingPublishedTime,
        Recruiting.Field.recruitingDesc,
        Recruiting.Field.recruitingEducation,
        Recruiting.Field.workingSeniority,
        Recruiting.Field.recruitingCount,
        Recruiting.Field.recruitingDistrict,
        Recruiting.Field.workingAddress,
        Recruiting.Field.workingSalary,
    ]

    total, result_list = handle_enterprise_recruiting_advance_search(conf, page_index, page_size, fields)
    if result_list:
        name_id, new_result_list = handle_enterprise_recruiting_advance_search_result_list(result_list)
        req_info = {'nameId': name_id_to_la_id(name_id)}
        return 1, None, {
            'dataList': new_result_list,
            'dataCount': len(new_result_list),
            'dataTotal': total
        }, req_info

    return 0, Error.GET_DATA_FAIL, None, None