# -*- coding: utf-8 -*-
"""
    __init__.py
    ~~~~~~~
    
    
    
    :author: YangYongKeng
    :copyright: (c) 2025, Tungee
    :date created: 2025-10-28
    :python version: 3.8
"""
from flask import Blueprint


medical_api = Blueprint('medical', __name__, url_prefix='/daas/medical')

from . import hospital
medical_api.register_blueprint(hospital.api)
from . import info
medical_api.register_blueprint(info.api)