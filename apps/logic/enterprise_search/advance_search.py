# -*- coding: utf-8 -*-
"""
    advance_search.py
    ~~~~~~~
    
    
    
    :author: YangYongKeng
    :copyright: (c) 2025, Tungee
    :date created: 2025-12-30
    :python version: 3.8
"""
import json
import logging

from apps.constants.common import ES_MAX_PAGE_SIZE
from apps.logic.enterprise_search.advance_search_query_builder import AdvanceSearchQueryBuilder
from apps.model.enterprise_search import enterprise_search
from apps.model.enterprise_search import Enterprise
from apps.utils.common import Error
from apps.utils.id_helper import name_id_to_la_id


logger = logging.getLogger('default')


def logic_advance_search(filter_condition, fields, start, end):
    """高级筛选查询逻辑

    Args:
        filter_condition: 筛选条件（高级筛选语法）
        fields: 返回的字段
        start: 数据索引-开始
        end: 数据索引-结束

    Returns:
        dict
        
    """
    try:
        filter_condition = json.loads(filter_condition)
    except:
        return 0, Error.PARAMS_ERROR, None, None
    
    try:
        if fields:
            fields = json.loads(fields)
            assert isinstance(fields, list)
        else:
            # if fields is None:
            #     fields = [
            #         'name', 'regCapital', 'homepage',
            #         'foundTime', 'contactNumber', 'legalRepresentative',
            #         'operator', 'socialCreditCode', 'regNumber', 'convertCount',
            #         'isTopEnterprise', 'isHighTechEnterprise', 'isGazelleEnterprise',
            #         'isUnicornEnterprise', 'calEnterpriseScale', 'financingSeries',
            #         'hasStock', 'stockDelisted', 'enterpriseScaleAlgValueV2', 'logo', 'hasKeyman',
            #     ]
            # if 'calEnterpriseScale' in fields:
            #     fields.append('calEnterpriseScaleAlg')
            #     fields.append('enterpriseScaleAlgValueV2')
            # if 'annualTurnover' in fields:
            #     fields.append('annualTurnoverAlg')
            #     fields.append('annualTurnoverAlgValueV2')
            # fields.append('isSpecializedAndNew')
            # fields.append('isSpecializedAndNewGiant')
            # fields.append('isTechnologic')
            # # 以下三个字段用于官网绿牌判断
            # fields.append("homepageReachability")
            # fields.append("homepageVerifyedByAttribute")
            # fields.append("homepageVerifyedByICP")
            # fields.append("hasHomepageVerified")
            # # 决策人标签
            # fields.append("hasKeyDecisionKp")
            # fields.append("hasFinalDecisionKp")

            fields = [
                Enterprise.Field.name,
                Enterprise.Field.regCapitalRmb,
                Enterprise.Field.socialCreditCode,
                Enterprise.Field.regNumber,
                Enterprise.Field.foundTime,
                Enterprise.Field.homepage,
                Enterprise.Field.hasStock,
                Enterprise.Field.isTopEnterprise,
                Enterprise.Field.isHighTechEnterprise,
                Enterprise.Field.isUnicornEnterprise,
                Enterprise.Field.isGazelleEnterprise,
                Enterprise.Field.isSpecializedAndNew,
                Enterprise.Field.isSpecializedAndNewGiant,
                Enterprise.Field.enterpriseScaleAlgV2,
                Enterprise.Field.annualTurnoverAlgV2,
                'address',
            ]
            
    except:
        return 0, Error.PARAMS_ERROR, None, None
    
    try:
        assert start <= 100000
        assert end > start
        assert end - start <= ES_MAX_PAGE_SIZE
    except:
        return 0, Error.PARAMS_ERROR, None, None

    # 捕获筛选条件解析错误
    try:
        compound_clause = AdvanceSearchQueryBuilder.build_query(filter_condition)
    except:
        return 0, Error.PARAMS_ERROR, None, None
    
    search_clause = enterprise_search.query(compound_clause).source(fields=fields)[start:end]
    
    es_data = search_clause.execute().to_dict()
    
    logger.info(
        'advance_search: {}; took: {} ms'.format(
            json.dumps(search_clause.to_dict(), ensure_ascii=False),
            es_data.get('took')
        )
    )
    total = es_data["hits"]["total"]["value"]
    hits = es_data["hits"]["hits"]
    result_list = list()
    for hit in hits:
        result = hit['_source']
        result['_id'] = name_id_to_la_id(hit['_id'])
        result_list.append(result)

    if result_list:
        result = {
            'dataList': result_list,
            'dataCount': len(result_list),
            'dataPage': int(start / (end - start) + 1),
            'dataTotal': total
        }
        return 1, {}, result, None

    return 0, Error.GET_DATA_FAIL, None, None



