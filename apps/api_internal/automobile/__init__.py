# -*- coding: utf-8 -*-
"""
    __init__.py
    ~~~~~~~



    :author: YBY
    :copyright: (c) 2025, Tungee
    :date created: 2025-12-16
    :python version: 3.8
"""
from flask import Blueprint

automobile_api = Blueprint('automobile', __name__, url_prefix='/daas/automobile')

from . import automobile

automobile_api.register_blueprint(automobile.api)
