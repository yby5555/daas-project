import importlib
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


# 当前阶段先停用历史 internal_api 路由，
# 后续新增接口时再按需恢复或注册新的蓝图。
# from . import (
#     daas,
#     increment,
# )

# from .estate import estate_api
# api.register_blueprint(estate_api)
#
# from .listed_enterprise import listed_enterprise_api
# api.register_blueprint(listed_enterprise_api)
#
# from .industrial_merchants import industrial_merchants_api
# api.register_blueprint(industrial_merchants_api)
#
# from .macro_statistics import macro_statistics_api
# api.register_blueprint(macro_statistics_api)
#
# from .enterprise import enterprise_api
# api.register_blueprint(enterprise_api)
#
# from .new_retail import new_retail_api
# api.register_blueprint(new_retail_api)
#
# from .website import website_api
# api.register_blueprint(website_api)
#
# from .culture_tourism import culture_tourism_api
# api.register_blueprint(culture_tourism_api)
#
# from .auto_mcp import auto_mcp_api
# api.register_blueprint(auto_mcp_api)

# 历史业务蓝图已按要求全部停用。
# 需要启用新接口时，在这里追加新的蓝图配置即可。
internal_blueprint_configs = [
    ('apps.api_internal.veo', 'veo_api', '/daas/veo'),
    # ('apps.api_internal.estate', 'estate_api', '/daas/estate'),
    # ('apps.api_internal.listed_enterprise', 'listed_enterprise_api', '/daas/listed_enterprise'),
    # ('apps.api_internal.industrial_merchants', 'industrial_merchants_api', '/daas/industrial_merchants'),
    # ('apps.api_internal.macro_statistics', 'macro_statistics_api', '/daas/macro_statistics'),
    # ('apps.api_internal.enterprise', 'enterprise_api', '/daas/enterprise'),
    # ('apps.api_internal.new_retail', 'new_retail_api', '/daas/new_retail'),
    # ('apps.api_internal.website', 'website_api', '/daas/website'),
    # ('apps.api_internal.culture_tourism', 'culture_tourism_api', '/daas/culture_tourism'),
    # ('apps.api_internal.auto_mcp', 'auto_mcp_api', '/daas/auto_mcp'),
    # ('apps.api_internal.news', 'news_api', '/daas/news'),
    # ('apps.api_internal.medical', 'medical_api', '/daas/medical'),
    # ('apps.api_internal.agricultural', 'agricultural_api', '/daas/agricultural'),
    # ('apps.api_internal.enterprise_search', 'enterprise_search_api', '/daas/enterprise_search'),
    # ('apps.api_internal.automobile', 'automobile_api', '/daas/automobile'),
]


def register_blueprints_with_try(api, configs):
    """
    使用for循环和try-except批量注册蓝图

    :param api: Flask应用实例或API实例
    :param configs: 蓝图配置列表，每个元素是一个元组 (模块名, 蓝图变量名, url_prefix)
    """
    for config in configs:
        module_name, blueprint_name, url_prefix = config # 解包配置
        try:
            # 动态导入模块
            module = importlib.import_module(module_name)
            # 从模块中获取蓝图对象
            blueprint = getattr(module, blueprint_name)
            # 注册蓝图
            api.register_blueprint(blueprint, url_prefix=url_prefix, name=blueprint_name)
            print(f"成功注册蓝图: {module_name}.{blueprint_name} 到前缀 '{url_prefix}'")
        except ImportError as e:
            print(f"导入模块 {module_name} 失败: {e}")
        except AttributeError as e:
            print(f"在模块 {module_name} 中未找到蓝图对象 {blueprint_name}: {e}")
        except Exception as e:
            print(f"注册蓝图 {module_name}.{blueprint_name} 时发生未知错误: {e}")


register_blueprints_with_try(api, internal_blueprint_configs)
