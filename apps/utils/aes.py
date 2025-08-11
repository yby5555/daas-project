#!/usr/bin/env python
# -*- coding:utf-8 -*-
"""
    aes.py
    ~~~~~~~~~~~~~~~~~~~~~~~
    Description of this file
    
    :author: yatming
    :copyright: (c) 2025, Tungee
    :date created: 2025/8/12
    :python version: 3.6

"""
from base64 import b16encode, b16decode

from Crypto.Cipher import AES


class AESHelper(object):
    def __init__(self, key):
        self.key = self.add_to_16(key)

    @staticmethod
    def add_to_16(value):
        while len(value) % 16 != 0:
            value += '\0'

        return str.encode(value)

    @staticmethod
    def un_pad(text):
        return text[:-text[-1]]

    def encrypt(self, text):
        aes = AES.new(self.key, AES.MODE_ECB)  # 初始化加密器
        encrypt_aes = aes.encrypt(self.add_to_16(text))  # 先进行aes加密
        # 执行加密并转码返回bytes
        return str(b16encode(encrypt_aes), encoding='utf-8').strip()

    def decrypt(self, text):
        cipher = AES.new(self.key, AES.MODE_ECB)
        # 优先逆向解密base64成bytes
        base64_decrypted = b16decode(text.strip().encode(encoding='utf-8'))
        # 执行解密密并转码返回str
        return str(cipher.decrypt(base64_decrypted), encoding='utf-8').replace('\0', '')
