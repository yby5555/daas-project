"""
权限鉴定相关逻辑
"""
from calendar import timegm
from datetime import datetime, timedelta
from functools import wraps

from hashlib import md5
from flask import request
from werkzeug.exceptions import abort

from apps.utils.common import parse_form_to_dict
from ..configs import node_configs


def datetime2timestamp(dt):
    return int(timegm(dt.timetuple()) * 1000 + dt.microsecond / 1e3)


def signature(params, salt):
    """
    签名

    """
    message = '&'.join(['='.join(
        [str(_) for _ in item]) for item in sorted(params.items())])
    message = '%s&key=%s' % (message, salt)

    if isinstance(message, str):
        message = message.encode('utf-8')

    return md5(message).hexdigest()


def sign_auth(func):
    """
    签名校验
    :param func:
    :return:
    """
    @wraps(func)
    def wrapper(*args, **kwargs):
        sign_value = request.headers.get('Sign-Value')
        if request.method in ['GET', 'DELETE']:
            params = request.args.to_dict()
        else:
            params = parse_form_to_dict(request.form)
        cal_sign = signature(params, node_configs['server.salt'])
        sign_timestamp = params.get('sign_timestamp')
        if not sign_timestamp or not sign_timestamp.isdigit():
            abort(400, 11)
        sign_timestamp = int(sign_timestamp)
        # 签名必须在80s内
        min_timestamp = datetime2timestamp(
            datetime.utcnow() - timedelta(seconds=80))
        if sign_timestamp < min_timestamp:
            abort(400, 11)
        if sign_value != cal_sign:
            abort(400, 11)

        return func(*args, **kwargs)

    return wrapper
