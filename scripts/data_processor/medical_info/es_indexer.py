# -*- coding: utf-8 -*-
"""
    es_indexer.py
    ~~~~~~~
    
    
    
    :author: YangYongKeng
    :copyright: (c) 2025, Tungee
    :date created: 2025-11-20
    :python version: 3.8
"""
from apps.constants.es_index_configs import default_index_setting
from apps.datasource.es import es_client
from apps.extensions import logger
from apps.model.medical.medical_info import MedicalInfo


def main():
    settings = default_index_setting()
    mapping = MedicalInfo.es_mappings()
    body = {
        'settings': settings,
        'mappings': mapping
    }
    rsp = es_client.indices.create(index=MedicalInfo.index, body=body, ignore=400)
    logger.info(rsp)
    return rsp


if __name__ == '__main__':
    main()
