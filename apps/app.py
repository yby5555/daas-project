from flask import Flask   

from .configs import node_configs

from .extensions.request import Request
from .extensions.response_handler import register_error_handler
from .logic.api_limit import limiter


def create_app():
    """
    Application factory, used to create application

    """
    flask_app = Flask(__name__)

    flask_app.request_class = Request

    flask_app.config['PORT'] = node_configs['server.port']
    flask_app.config['HOST'] = node_configs['server.host']
    flask_app.config['DEBUG'] = node_configs.get('server.debug', False)

    register_request_handler(flask_app)
    register_blueprints(flask_app)

    return flask_app


def register_request_handler(flask_app: Flask):
    """ register request handler """
    # 注册错误请求处理函数
    register_error_handler(flask_app)


def register_blueprints(flask_app: Flask):
    """
    register all blueprints for application

    """
    from .api import api
    from .api_internal import api as internal_api

    flask_app.register_blueprint(api, url_prefix='/api')
    flask_app.register_blueprint(internal_api, url_prefix='/internal_api')

    # from .api_internal.listed_enterprise.listed_enterprise import api as listed_enterprise_api
    # api.register_blueprint(listed_enterprise_api, url_prefix="/daas/listed_enterprise", name="industry_insights")


app = create_app()
limiter.init_app(app)
