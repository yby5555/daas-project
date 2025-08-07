#!/usr/bin/env python
# -*- coding:utf-8 -*-
"""
    __init__.py.py
    ~~~~~~~~~~~~~~~~~~~~~~~
    增量模块
    
    :author: yatming
    :copyright: (c) 2025, Tungee
    :date created: 2025/8/7
    :python version: 3.6

"""
import json
import os
from contextlib import suppress
from copy import deepcopy
from gc import collect

from pymongo import UpdateOne

from apps.configs import cluster_configs
from apps.extensions import logger
from .base import BaseProcessor
from apps.increment.recruiting.processor import RecruitingProcessor
from apps.model.base import Base
from apps.utils.oss import OssHelper


class IncrementTypes(object):
    recruiting = 'recruiting'


ENABLED_INCREMENT_TYPES = {
    IncrementTypes.recruiting
}

PROCESS_MAP = {
    IncrementTypes.recruiting: RecruitingProcessor
}
