#!/usr/bin/env python
# -*- coding:utf-8 -*-
"""
    docs_process.py
    ~~~~~~~~~~~~~~~~~~~~~~~
    Description of this file
    
    :author: yatming
    :copyright: (c) 2025, Tungee
    :date created: 2025/10/14
    :python version: 3.6

"""
from hashlib import md5
import os
import sys

sys.path.insert(0, os.getcwd())

from apps.model.news.news import News
from apps.utils.id_helper import la_id_to_name_id


def filter_news(doc):
    if not doc.get(News.Field.informationTitle):
        return False
    if not doc.get(News.Field.informationBrief):
        return False
    if not doc.get(News.Field.informationText):
        return False
    return True


def pre_process_doc(doc):
    # 计算主键
    pub_time = doc[News.Field.informationPublishTime]
    title = doc[News.Field.informationTitle]
    source = doc[News.Field.informationSource]
    _id = md5('_'.join([title, source, str(pub_time)]).encode()).hexdigest()
    doc['_id'] = la_id_to_name_id(_id)
    return doc


def mongo_cut_fields(doc):
    fields = [
        News.Field._id,
        News.Field.informationBrief,
        News.Field.informationHotScore,
        News.Field.informationHotSource,
        News.Field.informationHotTag,
        News.Field.informationHotTitle,
        News.Field.informationHotDesc,
        # News.Field.informationImageLink,
        News.Field.informationLink,
        News.Field.informationPublishTime,
        News.Field.informationSource,
        News.Field.informationText,
        News.Field.informationTitle,
        News.Field.update_time,
    ]
    tmp_doc = {_: doc.get(_) for _ in fields if doc.get(_)}
    return tmp_doc


def es_cut_fields(doc):
    pass
