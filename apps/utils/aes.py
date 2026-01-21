# -*- coding: utf-8 -*-
"""
    aes
    ~~~

    AES模块.

    :author: Jason Wang
    :copyright: (c) 2017, Tungee
    :date created: 2017-03-14
    :python version: 3.5
"""
import binascii
from base64 import b64decode, b64encode
from hashlib import md5

from Crypto.Cipher import AES

from apps.utils.aes_configs import NAME_KEY, NAME_IV, CONTACT_KEY, CONTACT_IV


class AESCipher(object):
    """
    Usage:
        c = AESCipher('c_type').encrypt('message')
        m = AESCipher('c_type').decrypt(c)

    """
    LOCAL = True

    def __init__(self, c_type, iv):

        self.block_size = 16
        self.key = (md5(c_type.encode(encoding='utf-8')
                        ).hexdigest()).encode(encoding='utf-8')
        self.iv = self.add_to_16(iv.encode(encoding='utf-8'))
        self.cipher = AES.new(self.key, AES.MODE_CBC, self.iv)

    def add_to_16(self, value):
        while len(value) % self.block_size != 0:
            value += b'\0'
        return value  # 返回bytes

    def _pad(self, s):
        size = len(s)

        pad = ((self.block_size - size % self.block_size) *
               chr(self.block_size - size % self.block_size)).encode('utf8')

        return s + pad

    def _unpad(self, s):
        return s[:-ord(s[len(s) - 1:])]

    def encrypt(self, raw):
        raw = raw.encode('utf8')
        raw = self._pad(raw)
        if self.LOCAL:
            self.cipher = AES.new(self.key, AES.MODE_CBC, self.iv)

        ss = self.cipher.encrypt(raw)
        return b64encode(ss).decode('utf8')

    def decrypt(self, enc):
        enc = b64decode(enc)
        if self.LOCAL:
            self.cipher = AES.new(self.key, AES.MODE_CBC, self.iv)
        return self._unpad(self.cipher.decrypt(enc)).decode('utf8')


name_aes = AESCipher(c_type=NAME_KEY, iv=NAME_IV)
contact_aes = AESCipher(c_type=CONTACT_KEY, iv=CONTACT_IV)


def add_to_16(value):
    while len(value) % 16 != 0:
        value += b'\0'
    return value  # 返回bytes


if __name__ == '__main__':
    ss = name_aes.encrypt("zhangsan")
    ss_v2 = name_aes.encrypt("广州探迹科技有限公司")
    print(type(ss_v2))
    print(name_aes.decrypt(ss))
    print(name_aes.decrypt(ss_v2))
