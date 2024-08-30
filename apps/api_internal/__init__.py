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


from . import (
    daas,
        )
from .listed_enterprise import api as listed_enterprise_api
api.register_blueprint(listed_enterprise_api)





from .industrial_merchants import industrial_merchants_api

api.register_blueprint(industrial_merchants_api, url_prefix='/daas/industrial_merchants')
