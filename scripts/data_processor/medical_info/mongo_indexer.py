# -*- coding: utf-8 -*-
"""
    mongo_indexer.py
    ~~~~~~~
    
    # 执行命令
    python -m scripts.data_processor.medical_info.mongo_indexer
    
    :author: YangYongKeng
    :copyright: (c) 2025, Tungee
    :date created: 2025-11-11
    :python version: 3.8
"""
from apps.model.medical.medical_info import MedicalInfo


def main():
    MedicalInfo.create_indexes()


if __name__ == '__main__':
    main()