import asyncio

from copy import deepcopy
from datetime import datetime
from hashlib import md5

import requests
from requests.exceptions import RequestException

from ..utils.time_helper import datetime2timestamp


def signature(params, salt):
    """签名"""
    message = '&'.join(['='.join(
        [str(_) for _ in item]) for item in sorted(params.items())])
    message = '%s&key=%s' % (message, salt)

    if isinstance(message, str):
        message = message.encode('utf-8')

    return md5(message).hexdigest()


class TPRequests(object):
    """三方请求requests
    """

    def __init__(self, salt, timeout=20):
        self.salt = salt
        self.timeout = timeout

    @staticmethod
    def remove_none_key(params):
        keys = list()
        for key, value in params.items():
            if value is None:
                keys.append(key)
        for key in keys:
            params.pop(key)
        return params

    @property
    def sign_timestamp(self):
        """签名时间戳"""
        return datetime2timestamp(datetime.utcnow())

    def get(self, url, params=None, **kwargs):
        if not params:
            params = {}
        else:
            params = self.remove_none_key(deepcopy(params))
        params['sign_timestamp'] = self.sign_timestamp
        headers = kwargs.pop('headers', {})
        headers['Sign-Value'] = signature(params, self.salt)
        if 'timeout' not in kwargs:
            kwargs['timeout'] = self.timeout
        try:
            rsp = requests.get(url, params, headers=headers, **kwargs)
        except RequestException as e:
            return e
        return rsp

    def post(self, url, data=None, json=None, **kwargs):
        if not data:
            data = {}
        else:
            data = self.remove_none_key(deepcopy(data))
        data['sign_timestamp'] = self.sign_timestamp
        headers = kwargs.pop('headers', {})
        headers['Sign-Value'] = signature(data, self.salt)
        if 'timeout' not in kwargs:
            kwargs['timeout'] = self.timeout
        try:
            rsp = requests.post(url, data, json, headers=headers, **kwargs)
        except RequestException as e:
            return e
        return rsp

    def put(self, url, data=None, **kwargs):
        if not data:
            data = {}
        else:
            data = self.remove_none_key(deepcopy(data))
        data['sign_timestamp'] = self.sign_timestamp
        headers = kwargs.pop('headers', {})
        headers['Sign-Value'] = signature(data, self.salt)
        if 'timeout' not in kwargs:
            kwargs['timeout'] = self.timeout
        try:
            rsp = requests.put(url, data, headers=headers, **kwargs)
        except RequestException as e:
            return e
        return rsp

    def delete(self, url, **kwargs):
        if 'params' not in kwargs:
            kwargs['params'] = {}
        kwargs['params']['sign_timestamp'] = self.sign_timestamp
        kwargs['params']['sign'] = signature(kwargs['params'], self.salt)
        headers = kwargs.pop('headers', {})
        headers['Sign-Value'] = signature(kwargs['params'], self.salt)
        if 'timeout' not in kwargs:
            kwargs['timeout'] = self.timeout
        try:
            rsp = requests.delete(url, headers=headers, **kwargs)
        except RequestException as e:
            return e
        return rsp


class TPApi(object):
    """三方api"""
    def __init__(self, host, salt):
        self.host = host
        self.salt = salt
        self.requests = TPRequests(salt)

    @staticmethod
    def check_response(response):
        """校验结果
        :return err_code:
            0: 操作成功
            1: 操作失败
            ...: 其他错误(由三方返回的err字段)
        :return data/err_msg: rsp.json()
        """
        if isinstance(response, RequestException):
            return 1, '请求异常: %s' % str(response)
        if response.status_code // 100 == 5:
            return 1, '服务器%s' % response.status_code
        elif response.status_code == 405:
            return 1, '服务器405'
        elif response.status_code // 100 == 4:
            try:
                if 'err' in response.json():
                    err = response.json()['err']
                else:
                    err = 1
                if err == 0:
                    err = 1
                if 'msg' in response.json():
                    msg = response.json()['msg']
                else:
                    msg = '未知错误，服务器%s' % response.status_code
                return err, msg
            except Exception:
                return 1, '未知错误，服务器%s' % response.status_code
        return 0, response.json()


class HTPRequests(TPRequests):
    def __init__(self, host, salt, timeout=10):
        super().__init__(salt, timeout)
        self.host = host

    def get(self, path, params=None, **kwargs):
        url = '%s%s' % (self.host, path)
        return super().get(url, params, **kwargs)

    def post(self, path, data=None, _json=None, **kwargs):
        url = '%s%s' % (self.host, path)
        return super().post(url, data, _json, **kwargs)

    def put(self, path, data=None, **kwargs):
        url = '%s%s' % (self.host, path)
        return super().put(url, data, **kwargs)

    def delete(self, path, **kwargs):
        url = '%s%s' % (self.host, path)
        return super().delete(url, **kwargs)


class AsyncRequest:
    async def gather(self, reqs):
        return await asyncio.gather(*reqs)

    def request(self, reqs):
        try:
            loop = asyncio.get_event_loop()
        except:
            loop = asyncio.new_event_loop()
            asyncio.set_event_loop(loop)

        return loop.run_until_complete(self.gather(reqs))


class CRMRequests(object):
    """用于转CRM标准接口的requests封装
    """

    def __init__(self, access_key, access_id, timeout=10):
        self.timeout = timeout
        self.access_key = access_key
        self.access_id = access_id

    @staticmethod
    def remove_none_key(params):
        keys = list()
        for key, value in params.items():
            if value is None:
                keys.append(key)
        for key in keys:
            params.pop(key)
        return params

    @property
    def sign_timestamp(self):
        """签名时间戳"""
        return datetime2timestamp(datetime.utcnow())

    def get(self, url, params=None, **kwargs):
        if params is None:
            params = {}
        else:
            params = self.remove_none_key(deepcopy(params))
        params['sign_timestamp'] = self.sign_timestamp
        headers = kwargs.pop('headers', {})
        headers['Sign-Value'] = signature(params, self.access_key)
        headers['Access-Id'] = self.access_id
        if 'timeout' not in kwargs:
            kwargs['timeout'] = self.timeout
        try:
            rsp = requests.get(url, params, headers=headers, **kwargs)
        except RequestException as e:
            return e
        return rsp

    def post(self, url, data=None, json=None, **kwargs):
        if data is None:
            data = {}
        else:
            data = self.remove_none_key(deepcopy(data))
        data['sign_timestamp'] = self.sign_timestamp
        headers = kwargs.pop('headers', {})
        headers['Sign-Value'] = signature(data, self.access_key)
        headers['Access-Id'] = self.access_id
        if 'timeout' not in kwargs:
            kwargs['timeout'] = self.timeout
        try:
            rsp = requests.post(url, data, json, headers=headers, **kwargs)
        except RequestException as e:
            return e
        return rsp

    def put(self, url, data=None, **kwargs):
        if data is None:
            data = {}
        else:
            data = self.remove_none_key(deepcopy(data))
        data['sign_timestamp'] = self.sign_timestamp
        headers = kwargs.pop('headers', {})
        headers['Sign-Value'] = signature(data, self.access_key)
        headers['Access-Id'] = self.access_id
        if 'timeout' not in kwargs:
            kwargs['timeout'] = self.timeout
        try:
            rsp = requests.put(url, data, headers=headers, **kwargs)
        except RequestException as e:
            return e
        return rsp

    def delete(self, url, **kwargs):
        if 'params' not in kwargs:
            kwargs['params'] = {}
        kwargs['params']['sign_timestamp'] = self.sign_timestamp
        headers = kwargs.pop('headers', {})
        headers['Sign-Value'] = signature(kwargs['params'], self.access_key)
        headers['Access-Id'] = self.access_id
        if 'timeout' not in kwargs:
            kwargs['timeout'] = self.timeout
        try:
            rsp = requests.delete(url, headers=headers, **kwargs)
        except RequestException as e:
            return e
        return rsp


class StanderCRMTPApi(object):
    """转crm标准api"""
    def __init__(self, host, access_key, access_id):
        self.host = host
        self.access_key = access_key
        self.access_id = access_id
        self.requests = CRMRequests(self.access_key, self.access_id)

    @staticmethod
    def check_response(response):
        """校验结果
        :return err_code:
            0: 操作成功
            1: 操作失败
            ...: 其他错误(由三方返回的err字段)
        :return data/err_msg: rsp.json()
        """
        if isinstance(response, RequestException):
            return 1, '请求异常: %s' % str(response)
        if response.status_code // 100 == 5:
            return 1, '服务器%s' % response.status_code
        elif response.status_code == 405:
            return 1, '服务器405'
        elif response.status_code // 100 == 4:
            try:
                if 'err' in response.json():
                    err = response.json()['err']
                else:
                    err = 1
                if err == 0:
                    err = 1
                if 'msg' in response.json():
                    msg = response.json()['msg']
                else:
                    msg = '未知错误，服务器%s' % response.status_code
                return err, msg
            except Exception:
                return 1, '未知错误，服务器%s' % response.status_code
        return 0, response.json()
