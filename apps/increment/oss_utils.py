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

from apps.utils.decrypt import decrypt_key
from apps.utils.oss import OssHelper

decrypt_access_key = decrypt_key(cluster_configs["oss"]["access_key"])

IncrementDataOss = OssHelper(
    cluster_configs["oss"]["bucket"],
    cluster_configs["oss"]["access_id"],
    decrypt_access_key,
    cluster_configs["oss"]["end_point"],
)
