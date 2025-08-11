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
from apps.utils.aes import AESHelper
from apps.utils.oss import OssHelper

oss_aes = AESHelper(cluster_configs.get("oss.aes.key", "0000000000000000"))
decrypt_access_key = oss_aes.decrypt(cluster_configs["oss"]["access_key"])

IncrementDataOss = OssHelper(
    cluster_configs["oss"]["bucket"],
    cluster_configs["oss"]["access_id"],
    decrypt_access_key,
    cluster_configs["oss"]["end_point"],
)
