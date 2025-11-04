#!/usr/bin/env python
# -*- coding:utf-8 -*-
"""
    news.py
    ~~~~~~~~~~~~~~~~~~~~~~~
    Description of this file
    
    :author: yatming
    :copyright: (c) 2025, Tungee
    :date created: 2025/9/29
    :python version: 3.6

"""
from datetime import datetime

from apps.api_internal.news import news_api as api

from http import HTTPStatus
from flask import Blueprint, request

from apps.api_internal import Error
from apps.configs.news_configs import NEWS_SOURCES
from apps.extensions import logger
from apps.extensions.flask import jsonify
from apps.logic.api_limit import limiter
from apps.logic.news import logic_search_news, logic_get_hot_news
from apps.logic.permission import sign_auth
from apps.model.news.news import News
from apps.utils.id_helper import la_id_to_name_id


@limiter.limit("50 per second")
@api.route('/detail', methods=['GET'])
@sign_auth
def get_news_detail():
    """
    ## 获取资讯详情

    """

    news_id = request.args.get("_id")
    try:
        news_id = la_id_to_name_id(news_id)
        error = {'msg': '参数有误'}
    except:
        return jsonify(stat=0, **error), HTTPStatus.BAD_REQUEST

    doc = News.s_col.find_one({"_id": news_id}) or {}
    if isinstance(doc.get(News.Field.informationPublishTime), datetime):
        doc[News.Field.informationPublishTime] = doc[News.Field.informationPublishTime].astimezone()

    return jsonify(data=doc)


@limiter.limit("50 per second")
@api.route('/search', methods=['POST'])
@sign_auth
def search_news():
    """
    ## 搜索新闻

    """

    source = request.form.get('source')
    pub_date_start = request.form.get('pub_date_start')
    pub_date_end = request.form.get('pub_date_end')
    keyword = request.form.get('keyword')
    start = request.form.get('start', type=int, default=0)
    end = request.form.get('end', type=int, default=10)

    err, error, data = logic_search_news(keyword, pub_date_start, pub_date_end, source, start, end)
    if err != 1:
        return jsonify(stat=0, **error), HTTPStatus.BAD_REQUEST
    return jsonify(stat=1, data=data), HTTPStatus.OK


@limiter.limit("50 per second")
@api.route('/hot', methods=['GET'])
@sign_auth
def search_hot_news():
    """
    ## 热搜新闻

    """

    start = request.args.get('start', type=int, default=0)
    end = request.args.get('end', type=int, default=10)

    err, error, data = logic_get_hot_news(start, end)
    if err != 1:
        return jsonify(stat=0, **error), HTTPStatus.BAD_REQUEST
    return jsonify(stat=1, data=data), HTTPStatus.OK


@limiter.limit("50 per second")
@api.route('/search-config', methods=['GET'])
@sign_auth
def get_news_search_config():
    """
    ## 搜索配置

    """
    data = {
        "source": NEWS_SOURCES
    }
    return jsonify(stat=1, data=data), HTTPStatus.OK
