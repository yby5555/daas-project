#!/usr/bin/env python
# -*- coding:utf-8 -*-
"""
    increment_celery.py
    ~~~~~~~~~~~~~~~~~~~~~~~
    Description of this file
    
    :author: yatming
    :copyright: (c) 2025, Tungee
    :date created: 2025/8/11
    :python version: 3.6

"""
from apps.async_task.celery_config import create_celery_instance, IncrementCeleryConfig
from apps.configs import cluster_configs
from apps.utils.decrypt import decrypt_key


def get_broker_url():
    user = cluster_configs['redis.user']
    pwd = decrypt_key(cluster_configs['redis.password'])
    host = cluster_configs['redis.host']
    port = cluster_configs['redis.port']
    database = cluster_configs['redis.database']
    if user and pwd:
        url = f"redis://{user}:{pwd}@{host}:{port}/{database}"
    elif pwd:
        url = f"redis://:{pwd}@{host}:{port}/{database}"
    else:
        url = f"redis://@{host}:{port}/{database}"
    return url


incr_celery_inst = create_celery_instance(
    name='daas_increment_celery',
    config=IncrementCeleryConfig,
    broker=get_broker_url()
)
