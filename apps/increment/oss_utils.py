#!/usr/bin/env python
# -*- coding:utf-8 -*-
"""
    oss_utils.py
    ~~~~~~~~~~~~~~~~~~~~~~~
    Description of this file
    
    :author: yatming
    :copyright: (c) 2025, Tungee
    :date created: 2025/8/11
    :python version: 3.6

"""
from apps.configs import cluster_configs
from apps.utils.oss import OssHelper

IncrementDataOss = OssHelper(
    cluster_configs["oss"]["bucket"],
    cluster_configs["oss"]["access_id"],
    cluster_configs["oss"]["access_key"],
    cluster_configs["oss"]["end_point"],
)
