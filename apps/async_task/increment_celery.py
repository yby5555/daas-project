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

incr_celery_inst = create_celery_instance(
    name='daas_increment_celery',
    config=IncrementCeleryConfig
)
