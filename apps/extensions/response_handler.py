# -*- coding: utf-8 -*-
# @Time    : 2021/12/22 17:08
# @Author  : ziggy
# @File    : response_handler.py
import typing as _t
import traceback

from flask import jsonify, request
import ujson

from .request import Request
from .log import logger
from ..constants import exceptions

__all__ = ['register_error_handler']


def register_error_handler(app):
    app.register_error_handler(400, handle_400)
    app.register_error_handler(401, handle_401)
    app.register_error_handler(403, handle_403)
    app.register_error_handler(404, handle_404)
    app.register_error_handler(405, handle_405)
    app.register_error_handler(429, handle_429)
    app.register_error_handler(Exception, handle_exception)

    @app.after_request
    def error_log_handler(response):
        """Process after request"""
        try:
            if response.status_code in (400, 401, 403, 404, 429, 500, 503):
                payload = _t.cast(Request, request).payload
                if isinstance(response.data, bytes):
                    rsp_data = response.data.decode()
                else:
                    rsp_data = str(response.data)

                try:
                    rsp_data = ujson.loads(rsp_data)
                except:
                    pass

                log_data = {
                    'msg': '请求%s' % response.status_code,
                    'response': {
                        'status_code': response.status_code,
                        'data': rsp_data
                    },
                    'request': {
                        'params': payload,
                        'method': request.method,
                        'url': request.url
                    }
                }
                logger.warning(log_data, logger_name='error')
        except:
            logger.error(traceback.format_exc(), logger_name='server_error')
        return response


def handle_400(e):
    """捕获abort(400)错误"""
    rsp = {
        'msg': '参数错误',
        'err': 400
    }
    if isinstance(e.description, int):
        rsp['err'] = e.description
    if isinstance(e.description, dict):
        rsp.update(e.description)
    return jsonify(**rsp), 400


def handle_401(e):
    """捕获abort(401)错误"""
    rsp = {
        'msg': '未提供认证信息',
        'err': 401
    }
    if isinstance(e.description, int):
        rsp['err'] = e.description
    elif isinstance(e.description, dict):
        rsp.update(e.description)
    return jsonify(**rsp), 401


def handle_403(e):
    """捕获abort(403)错误"""
    rsp = {
        'err': 403,
        'msg': '拒绝访问'
    }
    if isinstance(e.description, int):
        rsp['err'] = e.description
    if isinstance(e.description, dict):
        rsp.update(e.description)
    return jsonify(**rsp), 403


def handle_404(e):
    """捕获abort(404)错误"""
    rsp = {
        'msg': '请求资源不存在',
        'err': 404
    }
    if isinstance(e.description, dict):
        rsp.update(e.description)
    return jsonify(**rsp), 404


def handle_405(e):
    """捕获abort(405)错误"""
    rsp = {
        'msg': '请求方法错误',
        'err': 405
    }
    return jsonify(**rsp), 405


def handle_429(e):
    """捕获abort(429)频率限制错误"""
    rsp = {
        'msg': '请求过于频繁',
        'err': 429
    }
    return jsonify(**rsp), 429


def handle_meltdown_exception(e):
    """Called when exception occurred"""
    traceback.print_exc()
    rsp = {
        'msg': '服务暂时无法使用，请稍后再试',
        'err': 503
    }
    return jsonify(**rsp), 503


def handle_downgrade_exception(e):
    """Called when exception occurred"""
    traceback.print_exc()
    rsp = {
        'msg': '服务器繁忙，请稍后再试',
        'err': 503
    }
    return jsonify(**rsp), 503


def handle_exception(e):
    """Called when exception occurred"""
    if isinstance(e, exceptions.ConcurrentLockError):
        # 并发获取锁超时
        rsp = {
            'err': 13,
            'msg': '请求频繁，请稍后再试',
        }
        return jsonify(**rsp), 400
    elif isinstance(e, exceptions.DescriptorError):
        rsp = {
            'err': 14,
            'msg': '网关错误',
            'sub_msg': '请检查接口配置'
        }
        return jsonify(**rsp), 400
    elif isinstance(e, exceptions.ParamsError):
        rsp = {
            'err': 12,
            'sub_msg': f'参数错误: {e}',
            'msg': '参数错误'
        }
        return jsonify(**rsp), 400
    else:
        rsp = {
            'msg': '服务器错误',
            'err': 500
        }
        traceback.print_exc()
        return jsonify(**rsp), 500
