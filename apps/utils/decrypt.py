#!/usr/bin/env python
# -*- coding:utf-8 -*-
"""
    decrypt.py
    ~~~~~~~~~~~~~~~~~~~~~~~
    Description of this file
    
    :author: yatming
    :copyright: (c) 2025, Tungee
    :date created: 2025/8/13
    :python version: 3.6

"""


def decrypt_key(key: str):
    first = ''
    second = ''
    for i in range(len(key)):
        if i % 2:
            second += key[i]
        else:
            first += key[i]

    first = first[::-1]

    result = ''
    for i in range(len(first)):
        result += first[i]
        if i >= len(second): continue
        result += second[i]
    return result
