#!/usr/bin/env python
# -*- coding:utf-8 -*-
"""
    message.py
    ~~~~~~~~~~~~~~~~~~~~~~~
    Description of this file
    
    :author: yatming
    :copyright: (c) 2025, Tungee
    :date created: 2025/8/8
    :python version: 3.6

"""
from datetime import datetime

from bson.objectid import ObjectId
from pymongo import IndexModel, DESCENDING

from ..base import Base


class IncrementMessage(Base):
    """
    * `_id` (str)
    """

    class Field(object):
        create_time = 'create_time'
        oss_path = 'oss_path'
        increment_type = 'increment_type'

    COL_NAME = "increment_message"

    INDEXES = [
        IndexModel([(Field.create_time, DESCENDING)], unique=False, background=True, expireAfterSeconds=60*60*24*14),
        IndexModel([(Field.increment_type, DESCENDING)], unique=False, background=True),
    ]

    @classmethod
    def create_indexes(cls):
        cls.p_col.create_indexes(cls.INDEXES)

    @classmethod
    def log_message(cls, increment_type, oss_path):
        _id = str(ObjectId())
        doc = {
            '_id': _id,
            cls.Field.create_time: datetime.utcnow(),
            cls.Field.increment_type: increment_type,
            cls.Field.oss_path: oss_path
        }
        cls.p_col.insert_one(doc)
        return True
