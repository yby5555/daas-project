#!/usr/bin/env python
# -*- coding:utf-8 -*-
"""
    es_indexer.py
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


from apps.constants.es_index_configs import ESIndexConstant, default_index_setting
from apps.datasource.es import es_client
from apps.extensions import logger
from apps.model.news.news import News


def get_mapping():
    mapping = {
        'properties': {
            News.Field.informationTitle: {
                'type': 'text',
                'analyzer': 'ik_max_word',
                'search_analyzer': 'ik_max_word',
                'fields': {
                    'keyword': ESIndexConstant.KEYWORD_INDEX,
                    'short': {
                        'type': 'text',
                        'analyzer': 'tg_short_text',
                        'search_analyzer': 'tg_short_text',
                        # Offsets are used by the unified highlighter to speed up highlighting
                        'index_options': 'offsets',
                    },
                }
            },
            News.Field.informationBrief: {
                'type': 'text',
                'analyzer': 'ik_max_word',
                'search_analyzer': 'ik_max_word',
                'fields': {
                    'keyword': ESIndexConstant.KEYWORD_INDEX,
                    'short': {
                        'type': 'text',
                        'analyzer': 'tg_short_text',
                        'search_analyzer': 'tg_short_text',
                        # Offsets are used by the unified highlighter to speed up highlighting
                        'index_options': 'offsets',
                    },
                }
            },
            News.Field.informationPublishTime: ESIndexConstant.DATE_INDEX,
            News.Field.informationSource: ESIndexConstant.KEYWORD_INDEX_DOCVALUES,
            News.Field.informationHotScore: {"type": "integer"},
            News.Field.informationLink: ESIndexConstant.KEYWORD_INDEX_DOCVALUES
        }
    }
    return mapping


def create_index():
    settings = default_index_setting()
    mapping = get_mapping()
    body = {
        'settings': settings,
        'mappings': mapping
    }
    rsp = es_client.indices.create(index=News.index, body=body, ignore=400)
    logger.info(rsp)
    return rsp


if __name__ == '__main__':
    create_index()
