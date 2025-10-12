from flask import Blueprint

api = Blueprint('internal_api', __name__)

ROLE_ERROR = 10000


class Error:
    UNKNOWN_ERROR = {
        "err": ROLE_ERROR + 1,
        "msg": "未知错误"
    }
    PARAMS_ERROR = {
        "err": ROLE_ERROR + 2,
        "msg": "参数有误"
    }
    GET_DATA_FAIL = {
        "err": ROLE_ERROR + 3,
        "msg": "获取数据失败"
    }


MAX_PAGE_SIZE = 10
ES_MAX_PAGE_SIZE = 50
OFFICE_SEARCH_MAX_PAGE_SIZE = 50
MAX_PAGE = 10000


from . import (
    daas,
    increment,
)

from .estate import estate_api
api.register_blueprint(estate_api)

from .listed_enterprise import api as listed_enterprise_api
api.register_blueprint(listed_enterprise_api)

from .industrial_merchants import industrial_merchants_api
api.register_blueprint(industrial_merchants_api)

from .macro_statistics import macro_statistics_api
api.register_blueprint(macro_statistics_api)

from .enterprise import enterprise_api
api.register_blueprint(enterprise_api)

from .new_retail import new_retail_api
api.register_blueprint(new_retail_api)

from .website import website_api
api.register_blueprint(website_api)

from .culture_tourism import culture_tourism_api
api.register_blueprint(culture_tourism_api)

from .auto_mcp import auto_mcp_api
api.register_blueprint(auto_mcp_api)
