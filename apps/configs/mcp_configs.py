#!/usr/bin/env python
# -*- coding:utf-8 -*-
"""
    mcp_configs.py.py
    ~~~~~~~~~~~~~~~~~~~~~~~
    

    
    :author: MartinFang
    :copyright: (c) 2025, Tungee
    :date created: 2025-10-12, 17:39:50
    :python version: 3.7
"""


import yaml
import os

mcp_configs = yaml.safe_load(
    open(
        os.path.join(
            os.path.dirname(os.path.abspath(__file__)), 'mcp_configs.yaml'
        )
    )
)
