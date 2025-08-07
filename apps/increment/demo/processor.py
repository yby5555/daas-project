#!/usr/bin/env python
# -*- coding:utf-8 -*-
"""
    processor.py
    ~~~~~~~~~~~~~~~~~~~~~~~
    Description of this file
    
    :author: yatming
    :copyright: (c) 2025, Tungee
    :date created: 2025/8/11
    :python version: 3.6

"""
import json

from apps.increment import BaseProcessor
from apps.model.demo import Demo


class DemoProcessor(BaseProcessor):
    db_module = Demo

    def preprocess_doc(self, doc):
        doc = json.loads(doc)
        return doc
