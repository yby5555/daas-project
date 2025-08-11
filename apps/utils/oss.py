#!/usr/bin/env python
# -*- coding:utf-8 -*-
"""
    oss.py
    ~~~~~~~~~~~~~~~~~~~~~~~

    Description of this file

    :author: yx
    :copyright: (c) 2022, Tungee
    :date created: 2022-01-27
    :python version: 3.7

"""

import oss2


class OssHelper:
    bucket = None

    def __init__(self, bucketname, accessid, accesskey, endpoint):
        self.bucketname = bucketname
        self.accessid = accessid
        self.accesskey = accesskey
        self.endpoint = endpoint

    def get_oss_bucket(self):
        if self.bucket:
            return self.bucket

        auth = oss2.Auth(self.accessid, self.accesskey)
        self.bucket = oss2.Bucket(auth, self.endpoint, self.bucketname)

        return self.bucket

    def download_file(self, key, fpath):
        """
        通过key下载文件

        :param key: oss key
        :param fpath: 文件路径

        """
        bucket = self.get_oss_bucket()
        bucket.get_object_to_file(key, fpath)

    def get_file(self, key):
        """
        获取文件内容

        :param key:
        :param end_point:

        :return f: file object

        """
        return self.get_oss_bucket().get_object(key)

    def info(self, key: str):
        """
        获取文件信息

        :param key:
        :return f: file object

        """
        return self.get_oss_bucket().head_object(key)
