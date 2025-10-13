#!/usr/bin/env python
# -*- coding:utf-8 -*-
"""
    mcp_tools_detail_insert_es.py
    ~~~~~~~~~~~~~~~~~~~~~~~
    

    
    :author: MartinFang
    :copyright: (c) 2025, Tungee
    :date created: 2025-09-25, 21:23:47
    :python version: 3.7
"""

import sys
from alephllm.utils.io import read_json
from apps.configs.mcp_configs import mcp_configs
from apps.mcp_server.auto_mcp.utils.chains import StoreChain


def main(input_path):
    datas = list(read_json(input_path))
    chain = StoreChain(config=mcp_configs['retriver'])
    chain.invoke(datas=datas)


if __name__ == '__main__':
    input_path = sys.argv[1]
    main(input_path)
