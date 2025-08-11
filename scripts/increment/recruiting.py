#!/usr/bin/env python
# -*- coding:utf-8 -*-
"""
    recruiting.py
    ~~~~~~~~~~~~~~~~~~~~~~~
    Description of this file
    
    :author: yatming
    :copyright: (c) 2025, Tungee
    :date created: 2025/8/11
    :python version: 3.6

"""
import sys
import os

sys.path.insert(0, os.getcwd())

from apps.increment import IncrementTypes, RecruitingProcessor
from apps.model.enterprise.recruiting import Recruiting

increment_type = IncrementTypes.recruiting
oss_path = 'pytrans/increment/1754892108754.68993bedd5573d5b28931bb0-recruiting.json.recruiting.increment'
local_path = '/mnt/increment_downloads/test.increment.recruiting.json'


class TestRecruitingProcessor(RecruitingProcessor):
    db_module = Recruiting

    def download(self):
        global local_path
        self.local_path = local_path

    def delete_file(self):
        """
        不删除文件
        """
        pass


processor = TestRecruitingProcessor(oss_path, increment_type)
processor.run()
