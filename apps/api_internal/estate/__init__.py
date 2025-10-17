#!/usr/bin/env python
# -*- coding:utf-8 -*-
"""
    __init__.py.py
    ~~~~~~~~~~~~~~~~~~~~~~~
    

    
    :author: MartinFang
    :copyright: (c) 2024, Tungee
    :date created: 2024-08-28, 20:35:48
    :python version: 3.7
"""
from flask import Blueprint

estate_api = Blueprint('estate', __name__, url_prefix='/daas/estate')

from . import (
    estate,
    office,
    estate_data
)

estate_api.register_blueprint(estate.api)
estate_api.register_blueprint(office.api)
estate_api.register_blueprint(estate_data.api)