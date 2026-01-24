#!/usr/bin/env python
# -*- coding:utf-8 -*-
"""
    test_internal_api.py
    ~~~~~~~~~~~~~~~~~~~~~~~
    

    
    :author: MartinFang
    :copyright: (c) 2024, Tungee
    :date created: 2024-08-19, 14:43:14
    :python version: 3.7
"""

import sys
import json
import time
import requests
from apps.logic.permission import signature
from apps.configs import node_configs

def new_test_get(endpoint, params):
    params['sign_timestamp'] = int(time.time()*1000)
    headers = {
        'Sign-Value': signature(params, node_configs['server.salt'])
    }
    url = 'http://192.168.10.131:9898/internal_api/daas/{}'.format(endpoint)
    res = requests.get(url=url, params=params, headers=headers)
    return res.json()

def new_test_post(endpoint, params):
    params['sign_timestamp'] = int(time.time()*1000)
    headers = {
        'Sign-Value': signature(params, node_configs['server.salt'])
    }
    url = 'http://192.168.10.131:9898/internal_api/daas/{}'.format(endpoint)
    res = requests.post(url=url, data=params, headers=headers)
    return res.json()


def test_get(endpoint, params):
    params['sign_timestamp'] = int(time.time()*1000)
    headers = {
        'Sign-Value': signature(params, node_configs['server.salt'])
    }
    url = 'http://127.0.0.1:9898/internal_api/daas/{}'.format(endpoint)
    res = requests.get(url=url, params=params, headers=headers)
    return res.json()


def test_post(endpoint, params):
    params['sign_timestamp'] = int(time.time()*1000)
    headers = {
        'Sign-Value': signature(params, node_configs['server.salt'])
    }
    url = 'http://127.0.0.1:9898/internal_api/daas/{}'.format(endpoint)
    res = requests.post(url=url, data=params, headers=headers)
    return res.json()


def main(key, key_type, page_index, page_size):
    param = {
        'matchKeyword': key,
        'keywordType': key_type,
        'pageIndex': page_index,
        'pageSize': page_size,
        'sign_timestamp': int(time.time()*1000)
    }
    headers = {
        'Sign-Value': signature(param, node_configs['server.salt'])
    }
    print(param)
    print(headers)
    url = 'http://127.0.0.1:9898/internal_api/daas/listed_enterprise/stock_report/report_balance_search'
    res = requests.get(url=url, params=param, headers=headers)
    with open('test_resport.json', 'w')as w:
        w.write(res.content.decode('utf8'))


if __name__ == '__main__':
    key = sys.argv[1]
    key_type = sys.argv[2]
    page_index = sys.argv[3]
    page_size = sys.argv[4]
    main(key, key_type, page_index, page_size)
