#!/usr/bin/env python
# -*- coding:utf-8 -*-
"""
    dispatcher.py
    ~~~~~~~~~~~~~~~~~~~~~~~
    Description of this file
    
    :author: yatming
    :copyright: (c) 2025, Tungee
    :date created: 2025/8/8
    :python version: 3.6

"""
from apps.extensions import logger
from apps.increment import IncrementTypes, ENABLED_INCREMENT_TYPES, PROCESS_MAP
from apps.model.increment.message import IncrementMessage


class Dispatcher(object):

    def __init__(self, increment_type=None, oss_path=None):
        self.increment_type = increment_type
        self.oss_path = oss_path

    def record_increment(self):
        IncrementMessage.log_message(self.increment_type, self.oss_path)

    def get_processor(self):
        return PROCESS_MAP.get(self.increment_type)(self.oss_path, self.increment_type)

    def dispatch_and_process_increment(self):
        logger.info('receive increment message - type: %s, path: %s' % (self.increment_type, self.oss_path))
        if self.increment_type not in ENABLED_INCREMENT_TYPES:
            return
        self.record_increment()
        processor = self.get_processor()
        processor.run()
