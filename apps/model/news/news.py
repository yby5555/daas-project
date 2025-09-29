#!/usr/bin/env python
# -*- coding:utf-8 -*-
"""
    news.py
    ~~~~~~~~~~~~~~~~~~~~~~~
    Description of this file
    
    :author: yatming
    :copyright: (c) 2025, Tungee
    :date created: 2025/10/11
    :python version: 3.6

"""
from pymongo import IndexModel

from apps.model.base import Base, KuanghuInnerBase
from apps.configs import cluster_configs
from apps.datasource.es import Connector, es_client


class News(Base):
    """
    """

    COL_NAME = 'daas_news'
    index = cluster_configs.get("es.news_index")

    es_connector = Connector(es_client, index)

    class Field(object):
        _id = "_id"
        uid = "uid"
        informationBrief = "informationBrief"
        informationHotScore = "informationHotScore"
        informationHotSource = "informationHotSource"
        informationHotTag = "informationHotTag"
        informationHotTitle = "informationHotTitle"
        informationHotDesc = "informationHotDesc"
        informationImageLink = "informationImageLink"
        informationLink = "informationLink"
        informationPublishTime = "informationPublishTime"
        informationSource = "informationSource"
        informationText = "informationText"
        informationTitle = "informationTitle"
        update_time = "update_time"

    @classmethod
    def create_indexes(cls):
        INDEXES = [
            IndexModel([(cls.Field.informationHotScore, -1)], sparse=True, background=True),
            IndexModel([(cls.Field.informationPublishTime, -1)], sparse=True, background=True),
        ]
        cls.p_col.create_indexes(INDEXES)
        return


class InnerNews(KuanghuInnerBase):
    """
    """

    COL_NAME = 'news'

    class Field(object):
        _id = "_id"
        uid = "uid"
        informationBrief = "informationBrief"
        informationHotScore = "informationHotScore"
        informationHotSource = "informationHotSource"
        informationHotTag = "informationHotTag"
        informationHotTitle = "informationHotTitle"
        informationImageLink = "informationImageLink"
        informationLink = "informationLink"
        informationPublishTime = "informationPublishTime"
        informationSource = "informationSource"
        informationText = "informationText"
        informationTitle = "informationTitle"
        update_time = "update_time"
