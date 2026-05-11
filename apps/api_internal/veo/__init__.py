# -*- coding: utf-8 -*-
"""
    __init__.py
    ~~~~~~~

    veo 接口蓝图
"""
from flask import Blueprint


veo_api = Blueprint('veo', __name__, url_prefix='/daas/veo')

from apps.logic.veo.errors import Error
from . import task

veo_api.register_blueprint(task.api)
