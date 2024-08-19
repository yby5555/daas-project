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


def main(key, key_type):
    param = {
        'keyword': key,
        'keywordType': key_type,
        'sign_timestamp': int(time.time()*1000)
    }
    headers = {
        'Sign-Value': signature(param, node_configs['server.salt'])
    }
    print(node_configs['server.salt'])
    print(param)
    print(headers)
    url = 'http://127.0.0.1:9898/internal_api/daas/search_stock_report'
    res = requests.post(url=url, params=param, headers=headers)
    print(res.content.decode('utf8'))
    print(json.dumps(res.text, ensure_ascii=False))

if __name__ == '__main__':
    key = sys.argv[1]
    key_type = sys.argv[2]
    main(key, key_type)
