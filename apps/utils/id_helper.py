#!/usr/bin/env python
# -*- coding:utf-8 -*-
"""
    _id_handler.py
    ~~~~~~~~~~~~~~~~~~~~~~~
    

    
    :author: MartinFang
    :copyright: (c) 2024, Tungee
    :date created: 2024-08-24, 16:13:56
    :python version: 3.7
"""

import binascii
from base64 import decodebytes, encodebytes


def name_id_to_la_id(result):
    if isinstance(result, (list, tuple)):
        return [binascii.b2a_hex(decodebytes(d.encode())).decode() for d in result]
    return binascii.b2a_hex(decodebytes(result.encode())).decode()


def la_id_to_name_id(result):
    if isinstance(result, (list, tuple)):
        return [encodebytes(binascii.a2b_hex(d)).decode().strip() for d in result]
    return encodebytes(binascii.a2b_hex(result)).decode().strip()
