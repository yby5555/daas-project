# -*- coding: utf-8 -*-
"""
    __init__.py
    ~~~~~~~



    :author: YBY
    :copyright: (c) 2025, Tungee
    :date created: 2025-11-24
    :python version: 3.8
"""
from flask import Blueprint

agricultural_api = Blueprint('agricultural', __name__, url_prefix='/daas/agricultural')

from . import agricultural_statistics

agricultural_api.register_blueprint(agricultural_statistics.api)