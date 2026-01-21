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

from apps.model.base import Base, KuanghuInnerBase, StaticBase
from apps.configs import cluster_configs
from apps.datasource.es import Connector, es_client


class News(StaticBase):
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


class NewsIncrementSyncTime(StaticBase):
    COL_NAME = 'news_sync_time'
    DEFAULT_ID = "DEFAULT_NEWS_SYNC_ID"

    class Field(object):
        sync_time = 'sync_time'
        status = 'status'

    class StatusField(object):
        running = 1
        finished = 0

    @classmethod
    def get_sync_time(cls):
        doc = cls.s_col.find_one(cls.DEFAULT_ID)
        return doc.get(cls.Field.sync_time)

    @classmethod
    def update_document(cls, status, sync_time=None):
        update_doc = {cls.Field.status: status}
        if sync_time:
            update_doc[cls.Field.sync_time] = sync_time
        cls.p_col.update_one(
            {"_id": cls.DEFAULT_ID},
            {"$set": update_doc},
            upsert=True
        )

    @classmethod
    def increment_is_runnable(cls):
        doc = cls.p_col.find_one({"_id": cls.DEFAULT_ID})
        if not doc:
            return True
        return doc.get(cls.Field.status) != cls.StatusField.running
