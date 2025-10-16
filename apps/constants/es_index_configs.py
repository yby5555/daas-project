#!/usr/bin/env python
# -*- coding:utf-8 -*-
"""
    es_index_configs.py
    ~~~~~~~~~~~~~~~~~~~~~~~
    Description of this file
    
    :author: yatming
    :copyright: (c) 2025, Tungee
    :date created: 2025/10/14
    :python version: 3.6

"""


def default_index_setting(shards_num=5):
    """默认的ES索引配置"""
    return {
        # 分片数量
        'number_of_shards': shards_num,
        # 刷新时间
        'index.refresh_interval': -1,
        # 索引合并segment大小
        'index.merge.policy.max_merged_segment': '6gb',
        # 索引translog配置
        'index.translog.durability': 'async',
        'index.translog.sync_interval': '20s',
        'index.translog.flush_threshold_size': '1gb',
        'index.max_result_window': 200000,
        'index.number_of_replicas': 0,
        # 分析器
        # 1. 过滤空格、标点符号
        'analysis': {
            'analyzer': {
                'tg_short_text': {
                    'type': 'custom',
                    'tokenizer': 'ngram_tokenizer',
                },
                'tg_short_text_lowercase': {
                    'type': 'custom',
                    'tokenizer': 'ngram_tokenizer',
                    'filter': ['lowercase']
                },
                "pinyin_analyzer": {
                    "tokenizer": "pinyin_tokenizer"
                }
            },
            # ngram分词, 每个汉字、字母、数字为一个词
            'tokenizer': {
                'ngram_tokenizer': {
                    'type': 'ngram',
                    'min_gram': 1,
                    'max_gram': 1,
                    'token_chars': [
                        'letter',
                        'digit',
                        'punctuation'
                    ]
                },
                "pinyin_tokenizer": {
                    "ignore_pinyin_offset": "false",
                    "lowercase": "true",
                    "keep_original": "false",
                    "remove_duplicated_term": "false",
                    "keep_first_letter": "false",
                    "keep_separate_first_letter": "false",
                    "type": "pinyin",
                    "limit_first_letter_length": "16",
                    "keep_full_pinyin": "true"
                }
            }
        }
    }


class ESIndexConstant(object):
    """
    ES索引类型常量
    """
    # 是否有xx字段
    EXIST_INDEX = {
        'type': 'short',
        'doc_values': False
    }
    EXIST_INDEX_DOCVALUES = {
        'type': 'short',
        'doc_values': True
    }

    # 等于任一、不等于所有
    KEYWORD_INDEX = {
        "type": "keyword",
        'doc_values': False
    }

    KEYWORD_INDEX_DOCVALUES = {
        'type': 'keyword',
        'doc_values': True
    }
    NUMBER_INDEX_DOCVALUES = {
        'type': 'integer',
        'doc_values': True
    }

    FLOAT_INDEX_DOCVALUES = {
        'type': 'float',
        'doc_values': True
    }

    NESTED_INDEX = {
        "type": "nested",
        'doc_values': False
    }

    # 数字范围查询
    NUMBER_INDEX = {
        'type': 'integer',
        'doc_values': False
    }
    FLOAT_INDEX = {
        'type': 'float',
        'doc_values': False
    }
    LONG_INDEX = {
        'type': 'long',
        'doc_values': False
    }
    LONG_INDEX_DOCVALUES = {
        'type': 'long',
        'doc_values': True
    }
    DOUBLE_INDEX = {
        'type': 'double',
        'doc_values': False
    }
    DOUBLE_INDEX_DOCVALUES = {
        'type': 'double',
        'doc_values': True
    }

    # 日期范围查询
    DATE_INDEX = {
        'type': 'date',
    }

    # GEO
    GEO_INDEX = {
        'type': 'geo_point',
    }

    # 文本包含任一、文本不包含所有
    TG_SHORT_TEXT_INDEX = {
        'type': 'text',
        'analyzer': 'tg_short_text',
        'search_analyzer': 'tg_short_text'
    }

    TG_SHORT_TEXT_LOWER_CASE_INDEX = {
        'type': 'text',
        'analyzer': 'tg_short_text_lowercase',
        'search_analyzer': 'tg_short_text_lowercase',
    }

    IK_SMART_INDEX = {
        'type': 'text',
        'analyzer': 'ik_smart',
        'search_analyzer': 'ik_smart'
    }
    # 搜索查询使用使用smart indexing 使用max_word
    IK_MAX_WORD_INDEX = {
        'type': 'text',
        'analyzer': 'ik_max_word',
        'search_analyzer': 'ik_smart'
    }

    # 企业查询name.keyword 入库/查询会自动过滤关键词中的符号
    ENTERPRISE_QUERY_NAME_KEYWORD_TEXT_INDEX = {
        'type': 'text',
        'analyzer': 'enterprise_name_keyword',
        'search_analyzer': 'enterprise_name_keyword'
    }

    TEXT_INDEX = {
        "type": "text",
        "doc_values": False,
    }

    HANLP_TEXT_INDEX = {
        "type": "text",
        "analyzer": "hanlp_index",
        "search_analyzer": "hanlp_standard"
    }

    NO_INDEX = {
        "type": "object",
        "enabled": False,
    }

    BOOLEAN_INDEX = {
        "type": "boolean"
    }

    TG_SHORT_TEXT_LOWERCASE_OF_2_3NGRAM_INDEX = {
        'type': 'text',
        'analyzer': 'tg_short_text_lowercase_of_2_3ngram'
    }
