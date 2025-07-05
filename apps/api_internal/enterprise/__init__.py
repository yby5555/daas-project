#!/usr/bin/env python
# -*- coding:utf-8 -*-
"""
    __init__.py.py
    ~~~~~~~~~~~~~~~~~~~~~~~
    

    
    :author: MartinFang
    :copyright: (c) 2025, Tungee
    :date created: 2025-04-24, 22:12:14
    :python version: 3.7
"""

from flask import Blueprint

enterprise_api = Blueprint('enterprise', __name__, url_prefix='/daas/enterprise')

from . import enterprise_certificate
enterprise_api.register_blueprint(enterprise_certificate.api)

from . import recruiting
enterprise_api.register_blueprint(recruiting.api)

from . import application
enterprise_api.register_blueprint(application.api)
