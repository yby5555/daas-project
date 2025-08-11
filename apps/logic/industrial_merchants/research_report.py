# -*- coding: utf-8 -*-
"""
   research_report.py
    ~~~~~~~
    
    研究报告处理逻辑
    
    :author: YangYongKeng
    :copyright: (c) 2025, Tungee
    :date created: 2025-08-07
    :python version: 3.8
"""

import logging
from dataclasses import fields
from datetime import datetime
import re

from apps.api_internal import ES_MAX_PAGE_SIZE, MAX_PAGE, MAX_PAGE_SIZE, Error
from apps.logic.industrial_merchants import query_mongo_paginate
from apps.model.industrial_merchants.research_report import ResearchReport
from apps.model.new_retail.commodity import Commodity
from apps.utils.id_helper import la_id_to_name_id, name_id_to_la_id


logger = logging.getLogger('default')

TUNGEE_STATIC_URL = "https://tungee-static.oss-cn-shenzhen.aliyuncs.com/"


def logic_research_report_search(query_field, page_index, page_size):
    """研究报告列表页查询

    字段	类型	是否必填	中文名	描述	默认值
    rpKeyword	string	否	研报关键词	模糊搜索（rpName/rpContent/rpKeywords/rpSummary）
    rpOrgName	string	否	机构名称	模糊搜索（rpOrgName/rpOrgShortName）
    rpCalIndustryList	string	否	研究行业	全等
    rpType	string	否	报告类型	全等
    rpPublishDate	string	否	发布时间	全等


    Args:
        query_field (dict): 查询字段
        page_index (int): 页数
        page_size (int): 每页数量
    """
    # 验证查询参数
    try:
        assert page_index > 0 and page_size <= ES_MAX_PAGE_SIZE
    except AssertionError:
        return 0, Error.PARAMS_ERROR, None
    
    must_list = []
    should_list = []

    # 关键词搜索
    if query_field.get('rpKeyword'):
        keyword = query_field['rpKeyword']
        must_list.append({
            'bool': {
                'should': [
                    {
                        'match_phrase': {
                            ResearchReport.Field.rpName: keyword
                        }
                    },
                    {
                        'match_phrase': {
                            ResearchReport.Field.rpContent: {
                                "query": keyword,
                                "slop": 5
                            }
                        }
                    },
                    {
                        'match_phrase': {
                            ResearchReport.Field.rpKeywords: keyword
                        }
                    },
                    {
                        'match_phrase': {
                            ResearchReport.Field.rpSummary: {
                                "query": keyword,
                                "slop": 3
                            }
                        }
                    }
                ]   
            }
        })

    # 机构名称
    if query_field.get('rpOrgName'):
        name = query_field['rpOrgName']
        must_list.append({
            'bool': {
                'should': [
                    {
                        'match_phrase': {
                            ResearchReport.Field.rpOrgName: name
                        }
                    },
                    {
                        'match_phrase': {
                            ResearchReport.Field.rpOrgShortName: name
                        }
                    }
                ]
            }
        })

    # 研究行业
    if query_field.get('rpCalIndustryList'):
        must_list.append({
            'term': {
                ResearchReport.Field.rpCalIndustryList: query_field['rpCalIndustryList']
            }
        })

    # 报告类型
    if query_field.get('rpType'):
        must_list.append({
            'term': {
                ResearchReport.Field.rpType: query_field['rpType']
            }
        })

    # 发布时间
    if query_field.get('rpPublishDate'):
        date_start, date_end = query_field[ResearchReport.Field.rpPublishDate]
        try:
            if date_start:
                assert re.match(r'^\d{4}-\d{2}-\d{2}$', date_start) and datetime.strptime(date_start, '%Y-%m-%d')
            if date_end:
                assert re.match(r'^\d{4}-\d{2}-\d{2}$', date_end) and datetime.strptime(date_end, '%Y-%m-%d')
        except:
            return 0, Error.PARAMS_ERROR, None
        date_range = {}
        if date_start:
            date_range['gte'] = date_start
        if date_end:
            date_range['lte'] = date_end
        if date_range:
            must_list.append({
                'range': {
                    ResearchReport.Field.rpPublishDate: date_range
                }
            })

    # 查询条件
    query = {
        "bool": {
            "must": must_list,
            "should": should_list
        }
    }
    logger.info(query)

    # 导出字段
    fields = [
        ResearchReport.Field.rpName,
        ResearchReport.Field.rpCover,
        ResearchReport.Field.rpOrgName,
        ResearchReport.Field.rpOrgShortName,
        ResearchReport.Field.nameId,
        ResearchReport.Field.rpPublishDate,
        ResearchReport.Field.rpCalIndustryList,
        ResearchReport.Field.rpType,
    ]

    # 排序条件
    sort = [
        {ResearchReport.Field.rpPublishDate: {"order": "desc"}},
    ]

    # 查询es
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

    es_data = ResearchReport.es_connector.search(search_params)

    # 处理结果
    total = es_data["hits"]["total"]["value"]
    hits = es_data["hits"]["hits"]
    result_list = list()
    for hit in hits:
        result = hit['_source']
        result['reportId'] = name_id_to_la_id(hit['_id'])
        if result.get(ResearchReport.Field.nameId):
            result[ResearchReport.Field.nameId] = name_id_to_la_id(result[ResearchReport.Field.nameId])
        if result.get(ResearchReport.Field.rpCover):
            result[ResearchReport.Field.rpCover] = TUNGEE_STATIC_URL + result[ResearchReport.Field.rpCover]

        result_list.append(result)
    
    if result_list:
        return 1, {}, {
            'dataList': result_list,
            'dataCount': len(result_list),
            'dataPage': page_index,
            'dataTotal': total
        }

    return 0, Error.GET_DATA_FAIL, None


def logic_research_report_details(report_id):
    """
    研报详情页
    Args:
        report_id:

    Returns:

    """
    try:
        report_id = la_id_to_name_id(report_id)
    except:
        return 0, Error.GET_DATA_FAIL, None, None

    details_fields = [
        ResearchReport.Field.rpName,
        ResearchReport.Field.rpOrgName,
        ResearchReport.Field.rpOrgShortName,
        ResearchReport.Field.nameId,
        ResearchReport.Field.rpPublishDate,
        ResearchReport.Field.rpCalIndustryList,
        ResearchReport.Field.rpType,
        ResearchReport.Field.rpUrl,
        ResearchReport.Field.rpPdf,
    ]
    es_data = ResearchReport.es_connector.get(report_id, details_fields)

    if es_data:
        result = es_data['_source']
        req_info = {}
        if result.get(ResearchReport.Field.nameId):
            result['nameId'] = name_id_to_la_id(result.pop(ResearchReport.Field.nameId))
            req_info['nameId'] = result['nameId']
        if result.get(ResearchReport.Field.rpPdf):
            result[ResearchReport.Field.rpPdf] = TUNGEE_STATIC_URL + result[ResearchReport.Field.rpPdf]

        return 1, {}, result, req_info
    else:
        return 0, Error.GET_DATA_FAIL, None, None
