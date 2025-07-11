"""新零售模块"""
from flask import Blueprint

new_retail_api = Blueprint('new_retail', __name__, url_prefix='/daas/new_retail')

from . import ecommerce
new_retail_api.register_blueprint(ecommerce.api)

from . import commodity
new_retail_api.register_blueprint(commodity.api)