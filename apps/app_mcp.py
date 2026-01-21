#!/usr/bin/env python
# -*- coding:utf-8 -*-
"""
    app_mcp.py
    ~~~~~~~~~~~~~~~~~~~~~~~
    

    
    :author: MartinFang
    :copyright: (c) 2026, Tungee
    :date created: 2026-01-21, 15:33:25
    :python version: 3.7
"""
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
    register only auto_mcp blueprint for mcp service

    """
    from .api_internal.auto_mcp import auto_mcp_api
    flask_app.register_blueprint(auto_mcp_api, url_prefix='/internal_api')


app = create_app()
limiter.init_app(app)
