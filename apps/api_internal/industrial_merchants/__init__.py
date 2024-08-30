from flask import Blueprint

industrial_merchants_api = Blueprint('industrial_merchants', __name__, url_prefix='/daas/industrial_merchants')

from . import tag_info
industrial_merchants_api.register_blueprint(tag_info.api)
