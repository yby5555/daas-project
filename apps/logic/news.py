#!/usr/bin/env python
# -*- coding:utf-8 -*-
"""
    news.py
    ~~~~~~~~~~~~~~~~~~~~~~~
    咨询大数据 - 逻辑层
    
    :author: yatming
    :copyright: (c) 2025, Tungee
    :date created: 2025/9/29
    :python version: 3.6

"""
from datetime import datetime, timedelta

from apps.configs.news_configs import NEWS_HOT_TAG_MAPPING
from apps.model.news.news import News
from apps.utils.id_helper import name_id_to_la_id
from apps.api_internal import Error
from apps.utils.time_helper import datetime2string


def get_news_sort_list(keyword):
    # 列表页默认返回排序规则：有图标->有名称->有网站描述->流量最大值从高到低
    cmd = [
        {News.Field.informationPublishTime: {'order': 'desc', 'missing': '_last'}},
        # {News.Field.informationLink: {'order': 'desc', 'missing': '_last'}},
    ]
    if keyword:
        cmd.insert(1, {'_score': {'order': 'desc'}})

    return cmd


def get_keyword_command(keyword):
    should_list = list()
    # 标题
    should_list.append({"term": {"informationTitle.keyword": {"value": keyword, "boost": 100}}})
    should_list.append({"match_phrase": {"informationTitle.short": {'query': keyword, 'boost': 10}}})
    # 简介
    should_list.append({"match_phrase": {"informationBrief.short": {'query': keyword, 'boost': 10}}})
    command = {"bool": {"should": should_list}}
    return command


def get_news_query_command(keyword, pub_date_start, pub_date_end, source, start=0, end=10):
    must_list = list()
    if keyword:
        keyword_command = get_keyword_command(keyword)
        must_list.append(keyword_command)
    if any([pub_date_start, pub_date_end]):
        upgrade_time_range_query = {"range": {News.Field.informationPublishTime: dict()}}
        if pub_date_start:
            upgrade_time_range_query["range"][News.Field.informationPublishTime]["gte"] = pub_date_start
        if pub_date_end:
            upgrade_time_range_query["range"][News.Field.informationPublishTime]["lte"] = pub_date_end
        must_list.append(upgrade_time_range_query)
    if source:
        must_list.append({"term": {News.Field.informationSource: source}})
    body = {
        'query': {'bool': {'must': must_list}},
        'sort': get_news_sort_list(keyword),
        'from': 0,
        'size': 2000,
        'track_total_hits': True
    }
    return body


def logic_search_news(keyword, pub_date_start, pub_date_end, news_source, start, end):
    fields = [
        News.Field.informationText,
        News.Field.informationBrief,
        News.Field.informationSource,
        News.Field.informationTitle,
        News.Field.informationPublishTime,
        News.Field.informationLink,
    ]
    query = get_news_query_command(keyword, pub_date_start, pub_date_end, news_source, start, end)
    rsp = News.es_connector.search(query, _source=fields)
    total = rsp['hits']['total']['value']
    hits = rsp['hits']['hits']
    rtn_dict = dict()
    rtn_data = list()
    for doc in hits:
        source = doc['_source']
        _id = name_id_to_la_id(doc['_id'])
        _score = doc['_score']
        _tmp_dict = {
            '_id': _id,
            '_score': _score,
            **source,
        }
        news_title = _tmp_dict[News.Field.informationTitle]
        if _tmp_dict[News.Field.informationTitle] in rtn_dict:
            continue
        rtn_dict[news_title] = _tmp_dict
    # 应用层去重固定返回前100条数据，并动态计算total值
    if rtn_dict:
        total = len(rtn_dict) if len(rtn_dict) <= 500 else total
        for doc in list(rtn_dict.values())[:500]:
            rtn_data.append(doc)
        return 1, None, {
            'dataList': rtn_data,
            'dataCount': len(rtn_data),
            'dataTotal': total
        }
    return 0, Error.GET_DATA_FAIL, None


def process_hot_tag(source):
    if News.Field.informationHotTag in source:
        tag = source[News.Field.informationHotTag]
        source[News.Field.informationHotTag] = NEWS_HOT_TAG_MAPPING.get(tag)


def logic_get_hot_news(start, end):
    now = datetime.utcnow()
    query = {
        News.Field.informationHotScore: {"$exists": True},
        News.Field.update_time: {"$gte": now - timedelta(days=15)}
    }
    fields = [
        News.Field.informationHotTitle, News.Field.informationPublishTime,
        News.Field.informationHotSource, News.Field.informationHotScore,
        News.Field.informationHotDesc, News.Field.informationLink,
        News.Field.informationHotTag, News.Field.informationBrief,
        News.Field.informationText, News.Field.update_time,
        News.Field.informationSource,
    ]
    # 读全部 - 应用层去重，交给前端进行分页
    cursor = News.s_col.find(query, fields).sort([(News.Field.informationHotScore, -1)])
    # total = News.s_col.count_documents(query)
    rtn_dict = dict()
    rtn_data = list()
    for doc in cursor:
        process_hot_tag(doc)
        _id = name_id_to_la_id(doc['_id'])
        doc['_id'] = _id
        news_hot_title = doc[News.Field.informationHotTitle]
        update_time = doc.get(News.Field.update_time)
        if update_time and isinstance(update_time, datetime):
            doc[News.Field.update_time] = datetime2string(update_time, "%Y-%m-%d %H:%M:%S")
        if rtn_dict.get(news_hot_title):
            continue
        rtn_dict[doc[News.Field.informationHotTitle]] = doc

    if rtn_dict:
        total = len(rtn_dict)
        for doc in rtn_dict.values():
            rtn_data.append(doc)
        return 1, None, {
            'dataList': rtn_data,
            'dataCount': len(rtn_data),
            'dataTotal': total
        }
    return 0, Error.GET_DATA_FAIL, None
