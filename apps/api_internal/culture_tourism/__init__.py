# -*- coding: utf-8 -*-
"""
    __init__.py
    ~~~~~~~
    
    
    
    :author: YangYongKeng
    :copyright: (c) 2025, Tungee
    :date created: 2025-09-10
    :python version: 3.8
"""
from flask import Blueprint


culture_tourism_api = Blueprint('culture_tourism', __name__, url_prefix='/daas/culture_tourism')

from . import tourist_attraction
culture_tourism_api.register_blueprint(tourist_attraction.api)

from . import accommodation
culture_tourism_api.register_blueprint(accommodation.api)

from . import travel_agency
culture_tourism_api.register_blueprint(travel_agency.api)
