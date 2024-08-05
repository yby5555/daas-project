# -*- coding: utf-8 -*-
# @Time    : 2022/1/14 20:12
# @Author  : ziggy
# @File    : cgi_blueprint.py
from functools import wraps
from typing import cast

from flask import request, abort, Blueprint

from ..configs import node_configs
from .request import Request
from ..constants import exceptions
from ..external import signature


__all__ = ['CgiBlueprint']


def descriptor(login_required=False, auths=None, limits=None, no_request=None):
    """
    不产生作用，作为接口描述以及辅助传参
    Args:
        login_required: 是否需要登录，会判断header有没有用户信息参数
        auths: 权限校验
        limits:
        no_request:

    Returns:

    """
    def func_wrapper(func):
        @wraps(func)
        def wrapper(*args, **kwargs):
            r = cast(Request, request)

            if login_required:
                # 没有授权结果
                if not all([r.user_id, r.company_id]):
                    raise exceptions.DescriptorError('miss user info')

            if no_request:
                return func(*args, **kwargs)
            return func(r, *args, **kwargs)
        return wrapper
    return func_wrapper


def cgi_auth(func):
    """
    通用网关层接口签名装饰器
    """
    @wraps(func)
    def wrapper(*args, **kwargs):
        if not node_configs.get("server.islocal"):
            sign_value = request.headers.get('Sign-Value')
            if not sign_value:
                abort(401)

            params = cast(Request, request).payload
            if sign_value != signature(params, node_configs['server.salt']):
                abort(401, {'sub_msg': '签名错误', 'err': 20})

        return func(*args, **kwargs)

    return wrapper


class CgiBlueprint(Blueprint):
    def route(self, rule, **options):
        def decorator(f):
            endpoint = options.pop("endpoint", f.__name__)
            login_required = options.pop('_login_required', False)
            auths = options.pop('_auth', None)
            limits = options.pop('_limits', None)
            no_request = options.pop('_no_request', None)
            f = cgi_auth(f)
            f = descriptor(login_required=login_required,
                           auths=auths,
                           limits=limits,
                           no_request=no_request)(f)
            self.add_url_rule(rule, endpoint, f, **options)
            return f
        return decorator
