#!/usr/bin/env python
# -*- coding:utf-8 -*-
"""
    mongo_indexer.py
    ~~~~~~~~~~~~~~~~~~~~~~~
    Description of this file
    
    :author: yatming
    :copyright: (c) 2025, Tungee
    :date created: 2025/10/13
    :python version: 3.6

"""
import os
import sys

sys.path.insert(0, os.getcwd())
from apps.extensions import logger
from apps.model.news.news import News


def main():
    News.create_indexes()
    return


if __name__ == '__main__':
    main()
