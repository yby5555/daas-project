from flask import Blueprint

macro_statistics_api = Blueprint('macro_statistics', __name__, url_prefix='/daas/macro_statistics')

from . import city_macro_data
macro_statistics_api.register_blueprint(city_macro_data.api)
