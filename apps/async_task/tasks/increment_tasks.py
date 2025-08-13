#!/usr/bin/env python
# -*- coding:utf-8 -*-
"""
    increment_tasks.py
    ~~~~~~~~~~~~~~~~~~~~~~~
    Description of this file
    
    :author: yatming
    :copyright: (c) 2025, Tungee
    :date created: 2025/8/11
    :python version: 3.6

"""
from apps.async_task.celery_config import TaskName
from apps.async_task.increment_celery import incr_celery_inst
from apps.increment.dispatcher import Dispatcher


@incr_celery_inst.task(name=TaskName.KH_INCREMENT_PROCESS_TASK)
def process_increment(increment_type, oss_path):
    dispatcher = Dispatcher(increment_type, oss_path)
    dispatcher.dispatch_and_process_increment()
