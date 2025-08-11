#!/usr/bin/env python
# -*- coding:utf-8 -*-
"""
    celery_config.py
    ~~~~~~~~~~~~~~~~~~~~~~~
    Description of this file
    
    :author: yatming
    :copyright: (c) 2025, Tungee
    :date created: 2025/8/11
    :python version: 3.6

"""
from celery import Celery, platforms
from celery.schedules import crontab

from apps.configs import cluster_configs

INCREMENT_TASK_QUEUE = 'kh.increment.queue'


class TaskName(object):
    KH_INCREMENT_PROCESS_TASK = 'kh_increment_process_task'


class BasicTaskConfig(object):
    CELERY_TASK_SERIALIZER = 'json'
    CELERY_RESULT_SERIALIZER = 'json'
    CELERYD_CONCURRENCY = 1
    CELERY_ACKS_LATE = True
    CELERY_IGNORE_RESULT = True
    CELERYD_PREFETCH_MULTIPLIER = 1
    CELERY_TIMEZONE = 'UTC'


class IncrementCeleryConfig(BasicTaskConfig):
    """
        常规任务队列配置
        """

    CELERY_IMPORTS = (
        'apps.async_task.tasks.increment_tasks'
    )

    CELERY_ROUTES = {
        TaskName.KH_INCREMENT_PROCESS_TASK: {
            'queue': INCREMENT_TASK_QUEUE,
            'routing_key': INCREMENT_TASK_QUEUE,
        }
    }

    CELERY_QUEUES = {
        INCREMENT_TASK_QUEUE: {
            'exchange': INCREMENT_TASK_QUEUE,
            'exchange_type': 'direct',
            'routing_key': INCREMENT_TASK_QUEUE,
        },
    }


def create_celery_instance(
        name, config,
        broker=cluster_configs["celery.default_celery_broker_url"]
):
    """
    创建Celery实例

    Args:
        name: celery名
        config: celery的配置
        broker: celery的broker

    Returns:
        celery_instance: celery实例

    """
    inst = Celery(name, broker=broker)
    inst.config_from_object(config)
    platforms.C_FORCE_ROOT = True  # running celery worker by rooter

    return inst
