#!/usr/bin/env python
# -*- coding:utf-8 -*-
"""
    increment.py
    ~~~~~~~~~~~~~~~~~~~~~~~
    接收增量的内部接口
    
    :author: yatming
    :copyright: (c) 2025, Tungee
    :date created: 2025/8/14
    :python version: 3.6

"""

from http import HTTPStatus
from flask import request

from . import api, Error
from ..async_task.celery_config import TaskName
from ..async_task.increment_celery import incr_celery_inst
from ..extensions import logger
from ..extensions.flask import jsonify
from ..logic.api_limit import limiter
from ..logic.permission import sign_auth


@api.route('/increment-accept', methods=['POST'])
@sign_auth
@limiter.exempt
def process_increment():
    """
    ## 接收增量消息

        POST `/internal_api/increment-accept`
        进程单独提出，在nginx转发到主进程的/internal_api/increment

    Params:
    * `increment_type` (str)
    * `key` (str)
    """

    args = request.form.to_dict()
    logger.info("receive increment message - args: %s" % str(args))
    increment_type = args.get("increment_type")
    key = args.get("key")

    incr_celery_inst.send_task(TaskName.KH_INCREMENT_PROCESS_TASK, [increment_type, key])

    return jsonify(stat=1), 200
