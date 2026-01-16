# -*- coding: utf-8 -*-
"""
    enterprise_search.py
    ~~~~~~~
    
    
    
    :author: YangYongKeng
    :copyright: (c) 2025, Tungee
    :date created: 2025-12-20
    :python version: 3.8
"""
from functools import reduce
from typing import List, Union

from elasticsearch import Elasticsearch
from elasticsearch_dsl import Search, Q
from elasticsearch_dsl.query import Query, Bool

from apps.configs import cluster_configs
from apps.logic.enterprise_search.address_config import PROVINCE_NAME_MAP
from apps.logic.enterprise_search.enterprise_type_config import ENTERPRISE_TYPE_MAPPING, ENTERPRISE_TYPE_OTHER_MAPPING
from apps.model.enterprise_search import Enterprise, Recruiting


class Relation:
    """与/或条件"""
    MUST = 'must'
    SHOULD = 'should'


class Operation:
    """操作符"""
    # contain
    IN = 'in'
    # not contain
    NIN = 'nin'
    # equal
    EQ = 'eq'
    # not equal
    NEQ = 'neq'
    # have
    EXIST = 'exist'
    # not have
    NOT_EXIST = 'not_exist'
    # greater than and equal
    GTE = 'gte'
    # less than and equal
    LTE = 'lte'
    # gte/lte转换为range
    RANGE = 'range'


class AdvanceSearchQueryBuilder:
    """高筛语法查询构建器

    用于将业务层的多维度筛选条件，转换为优化后的 Elasticsearch bool 查询。
    """
    FILTER_CONDITIONS = ['term', 'range', 'exists', 'prefix']
    MUST_CONDITIONS = ['match', 'match_phrase', 'multi_match']
    SHOULD_CONDITIONS = []  # 根据业务定义

    # 多级查询字段
    multi_level_field_mapping = {
        Enterprise.Field.operStatus_v2: [
            'operStatus_v2.first',
            'operStatus_v2.second',
        ],
        'address': [
            Enterprise.Field.address_province,
            Enterprise.Field.address_city,
            Enterprise.Field.address_district,
        ],
        'industriesV2': [
            Enterprise.Field.firstIndustriesV2,
            Enterprise.Field.secondIndustriesV2,
            Enterprise.Field.thirdIndustriesV2,
            Enterprise.Field.fourthIndustriesV2,
        ],   
    }
    
    # 数值类字段放大比例
    field_scale_factors = {
        Enterprise.Field.regCapitalRmb: 10000,  # 万元->元
        Enterprise.Field.totalSubscriptionAmount: 10000,  # 万元->元
        Enterprise.Field.totalPayAmount: 10000,  # 万元->元
        Enterprise.Field.maxRatio: 0.01,  # % -> 0.00
    }

    @classmethod
    def build_query(cls, filter_condition: dict) -> Query:
        """构建查询

        Args:
            filter_condition: 筛选条件，例：{"must":[{"name":[{"in":["探迹","探域"]}]},{"operStatus_v2":[{"eq":[["营业"],["其他","迁出"]]}]}]}
        
        Returns:

        """
        sub_query_list = []
        filter_list = []

        if Relation.MUST in filter_condition:
            sub_condition_list = filter_condition[Relation.MUST]
        elif Relation.SHOULD in filter_condition:
            sub_condition_list = filter_condition[Relation.SHOULD]
        else:
            raise ValueError("relation operation not allow")
        
        for sub_condition in sub_condition_list:
            # 嵌套bool查询
            if Relation.MUST in sub_condition or Relation.SHOULD in sub_condition:
                sub_query = AdvanceSearchQueryBuilder.build_query(sub_condition)
                sub_query_list.append(sub_query)

            # 普通查询
            else:
                sub_query = AdvanceSearchQueryBuilder.parse_filter_condition(sub_condition)

                # 如果外层是MUST关系，且不是计分查询，放入filter
                if Relation.MUST in filter_condition and sub_query.name in AdvanceSearchQueryBuilder.FILTER_CONDITIONS:
                    filter_list.append(sub_query)

                # 取出Bool内层filter
                elif Relation.MUST in filter_condition and isinstance(sub_query, Bool) and sub_query.filter:
                    filter_list.extend(sub_query.filter)
                
                else:
                    sub_query_list.append(sub_query)
        
        if Relation.MUST in filter_condition:
            query = Q('bool', must=sub_query_list, filter=filter_list)
        else:
            query = Q('bool', should=sub_query_list)
        return query
    
    @classmethod
    def parse_filter_condition(cls, condition: dict) -> Query:
        """解析筛选条件

        {"name":[{"in":["探迹","探域"]}]

        Args:
            condition: 单维度条件

        Returns:
        
        """
        query_list = []
        for field, op_list in condition.items():
            field, op, values = AdvanceSearchQueryBuilder.preprocess(field, op_list)

            if field == Enterprise.Field.name:
                sub_query = AdvanceSearchQueryBuilder.name_search(op, values)
            elif field == Enterprise.Field.enterpriseType:
                sub_query = AdvanceSearchQueryBuilder.enterprise_type_search(op, values)
            elif field == Enterprise.Field.enterpriseScaleAlgV2:
                sub_query = AdvanceSearchQueryBuilder.enterprise_scale_alg_v2_search(values)
            elif field == Enterprise.Field.annualTurnoverAlgV2:
                sub_query = AdvanceSearchQueryBuilder.annual_turnover_alg_v2_search(values)
            elif field == Recruiting.Field.recruitingPublishedTime:
                sub_query = AdvanceSearchQueryBuilder.recruiting_published_time_search(op_list)
            else:
                sub_query = AdvanceSearchQueryBuilder.op_dispatch(field, op, values)
                    
            query_list.append(sub_query)

        return reduce(lambda x, y: x & y, query_list)
    
    @classmethod
    def preprocess(cls, field, op_list):
        """条件预处理

        1.把高筛语法解析成更简洁、扁平的结构

            {"name":[{"in":["探迹","探域"]}]
            >>>
            field: name
            op: in
            values: ["探迹","探域"]


            {"regCapitalRmb": [{"gte": 10000}]
            >>>
            field: regCapitalRmb
            op: range
            values: {"gte": 10000 * 10000}


        2.处理特殊维度

            {"address":[{"eq":[["广东","广州市"]]}]}
            >>>
            {"address":[{"eq":[["广东省","广州市"]]}]}
        
        Args:
            field (str): 字段名
            op_list (list of dict): 操作列表

        Returns:
            field (str): 字段名
            op (str): 操作符
            values (list of str): 值列表
        """
        if len(op_list) != 1:
            raise ValueError(f"unsupport op structure: {op_list}")

        op_item = op_list[0]
        try:
            if Operation.GTE in op_item or Operation.LTE in op_item:
                op = Operation.RANGE
                values = op_item
            else:
                (op, values), =op_item.items()
        except:
            raise ValueError(f"unsupport op structure: {op_list}")

        if field == 'address':
            for value in values:
                value[0] = PROVINCE_NAME_MAP.get(value[0], value[0])

        elif field in AdvanceSearchQueryBuilder.field_scale_factors:
            scale_factor = AdvanceSearchQueryBuilder.field_scale_factors[field]
            values = {k: v * scale_factor for k, v in values.items()}

        return field, op, values
    
    @classmethod
    def op_dispatch(cls, field, op, values):
        """查询操作分发

        Args:
            field: 单维度条件
            op_list: 查询操作

        Returns:

        """
        if op == Operation.IN:
            query = AdvanceSearchQueryBuilder.contain_any_search(field, values)
        elif op == Operation.NIN:
            query = AdvanceSearchQueryBuilder.not_contain_all_search(field, values)
        elif op == Operation.EQ:
            if field in AdvanceSearchQueryBuilder.multi_level_field_mapping:
                level_list = AdvanceSearchQueryBuilder.multi_level_field_mapping[field]
                query = AdvanceSearchQueryBuilder.multi_level_equal_any_search(level_list, values)
            else:
                query = AdvanceSearchQueryBuilder.equal_any_search(field, values)
        elif op == Operation.NEQ:
            if field in AdvanceSearchQueryBuilder.multi_level_field_mapping:
                level_list = AdvanceSearchQueryBuilder.multi_level_field_mapping[field]
                query = AdvanceSearchQueryBuilder.multi_level_not_equal_all_search(level_list, values)
            else:
                query = AdvanceSearchQueryBuilder.not_equal_all_search(field, values)
        elif op == Operation.EXIST:
            if field.startswith('has'):
                query = AdvanceSearchQueryBuilder.has_exist_search(field)
            else:
                query = AdvanceSearchQueryBuilder.exist_search(field)
        elif op == Operation.NOT_EXIST:
            if field.startswith('has'):
                query = AdvanceSearchQueryBuilder.not_has_exist_search(field)
            else:
                query = AdvanceSearchQueryBuilder.not_exist_search(field)
        elif op == Operation.RANGE:
            query = AdvanceSearchQueryBuilder.range_search(field, values)
        else:
            raise ValueError("unknown op type")

        return query

    @classmethod
    def contain_any_search(cls, field: str, value_list: Union[List[str], str]) -> Query:
        """包含任一查询

        组合text字段任一匹配关键词查询
        
        Args:
            field (str): text类型字段
            value_list (list of str): 关键词列表

        Returns:
            Query:

        """
        if isinstance(value_list, str):
            value_list = [value_list]

        # 构建should查询条件列表
        should_list = []
        for value in value_list:
            should_list.append(Q('match_phrase', **{field: {"query":value, "analyzer": "ik_smart"}}))

        # 合并所有should查询条件
        compound_clause = Q('bool', should=should_list)

        return compound_clause
    
    @classmethod
    def not_contain_all_search(cls, field: str, value_list: Union[List[str], str]) -> Query:
        """不包含所有查询

        组合text字段不包含所有关键词查询

        Args:
            field (str): text类型字段
            value_list (list of str): 关键词列表

        Returns:
            Query:
        
        """
        if isinstance(value_list, str):
            value_list = [value_list]

        # 构建must_not查询条件列表
        must_not_list = []
        for value in value_list:
            must_not_list.append(Q('match_phrase', **{field: {"query":value, "analyzer": "ik_smart"}}))

        # 合并所有must_not查询条件
        compound_clause = Q('bool', must_not=must_not_list)

        return compound_clause
    
    @classmethod
    def equal_any_search(cls, field: str, value_list: Union[List[str], str]) -> Query:
        """等于任一查询

        组合keyword字段等于任一关键词查询
        
        Args:
            field (str): keyword类型字段
            value_list (list of str): 关键词列表

        Returns:
            Query:

        """
        if isinstance(value_list, str):
            value_list = [value_list]

        # 构建should查询条件列表
        should_list = []
        for value in value_list:
            should_list.append(Q('term', **{field: value}))
        
        if len(should_list) == 1:
            compound_clause = should_list[0]
        else:
            # 合并所有should查询条件
            compound_clause = Q('bool', should=should_list)

        return compound_clause
        
    @classmethod
    def not_equal_all_search(cls, field: str, value_list: Union[List[str], str]) -> Query:
        """不等于所有查询

        组合keyword字段不等于所有关键词查询

        Args:
            field (str): keyword类型字段
            value_list (list of str): 关键词列表

        Returns:
            Query:
        
        """
        if isinstance(value_list, str):
            value_list = [value_list]

        # 构建must_not查询条件列表
        must_not_list = []
        for value in value_list:
            must_not_list.append(Q('term', **{field: value}))

        # 合并所有must_not查询条件
        compound_clause = Q('bool', must_not=must_not_list)

        return compound_clause
    
    @classmethod
    def multi_level_equal_any_search(cls, level_list: List[str], value_list: List[List[str]]) -> Query:
        """多级字段等于任一查询

        组合多级keyword字段等于任一多级关键词查询
        
        Args:
            level_list (list of str): 多级字段列表
            value_list (list of str): 多级关键词列表

        Returns:
            Query:

        """
        should_list = []
        for level_value in value_list:
            must_list = []
            for field, value in zip(level_list, level_value):
                q = Q('term', **{field: value})
                must_list.append(q)

            if len(must_list) == 1:
                must_clause = must_list[0]
            else:
                must_clause = reduce(lambda x, y: x & y, must_list)
            
            should_list.append(must_clause)

        if len(should_list) == 1:
            compound_clause = should_list[0]
        else:
            compound_clause = Q('bool', should=should_list)

        return compound_clause
    
    @classmethod
    def multi_level_not_equal_all_search(cls, level_list: List[str], value_list: List[List[str]]) -> Query:
        """多级字段不等于所有查询

        组合多级keyword字段不等于所有多级关键词查询
        
        Args:
            level_list (list of str): 多级字段列表
            value_list (list of str): 多级关键词列表

        Returns:
            Query:

        """
        must_not_list = []
        for level_value in value_list:
            must_list = []
            for field, value in zip(level_list, level_value):
                q = Q('term', **{field: value})
                must_list.append(q)

            must_clause = reduce(lambda x, y: x & y, must_list)
            must_not_list.append(must_clause)

        compound_clause = Q('bool', must_not=must_not_list)

        return compound_clause
    
    @classmethod
    def exist_search(cls, field: str) -> Query:
        """存在查询

        标签类型字段存在查询
        
        Args:
            field (str): 标签字段

        Returns:
            Query:

        """
        return Q('exists', field=field)
    
    @classmethod
    def not_exist_search(cls, field: str) -> Query:
        """不存在查询

        标签类型字段不存在查询
        
        Args:
            field (str): 标签字段

        Returns:
            Query:

        """
        return ~Q('exists', field=field)
    
    @classmethod
    def has_exist_search(cls, field: str) -> Query:
        """有查询

        hasXXX字段为1查询
        
        Args:
            field (str): 标签字段

        Returns:
            Query:

        """
        return Q('term', **{field: 1})
    
    @classmethod
    def not_has_exist_search(cls, field: str) -> Query:
        """没有查询

        hasXXX字段为0（不等于1）查询
        
        Args:
            field (str): 标签字段

        Returns:
            Query:

        """
        return ~Q('term', **{field: 1})
    
    @classmethod
    def range_search(cls, field, range_dict) -> Query:
        """范围值查询

        范围字段（数值、日期等）查询

        Args:
            field (str): 范围字段
            range_dict (dict): 

        Returns:
            Query:

        """
        return Q('range', **{field: range_dict})

    @classmethod
    def name_search(cls, op, value_list) -> Query:
        """企业名称搜索

        name替换成name.short查询
        
        Args:
            op: 操作符
            value_list: 值列表

        Returns:
            query: 查询语句
        """
        if op == Operation.IN:
            query = AdvanceSearchQueryBuilder.contain_any_search('name', value_list)
        elif op == Operation.NIN:
            query = AdvanceSearchQueryBuilder.not_contain_all_search('name', value_list)
        else:
            raise ValueError("unknown op type")

        return query
    
    @classmethod
    def enterprise_type_search(cls, op: str, value_list) -> Query:
        """企业类型搜索

        企业类型多级搜索
        
        Args:
            op: 操作符
            value_list: 值列表

        Returns:
            query: 查询语句
        """
        if op == Operation.EQ:
            q_list = []
            for keywords in value_list:
                if len(keywords) == 2:
                    # xxx其他
                    if keywords[1] == keywords[0] + "其他":
                        q = Q('terms', enterpriseType=ENTERPRISE_TYPE_OTHER_MAPPING[keywords[0]])
                    # 特定企业类型
                    else:
                        q = Q('term', enterpriseType=keywords[1])
                # 企业分类
                else:
                    q = Q('terms', enterpriseType=ENTERPRISE_TYPE_MAPPING[keywords[0]])
                
                q_list.append(q)
            
            # 等于任一
            query = reduce(lambda x, y: x | y, q_list)
            
        elif op == Operation.NEQ:
            q_list = []
            for keywords in value_list:
                if len(keywords) == 2:
                    # xxx其他
                    if keywords[1] == keywords[0] + "其他":
                        q = ~Q('terms', enterpriseType=ENTERPRISE_TYPE_OTHER_MAPPING[keywords[0]])
                    # 特定企业类型
                    else:
                        q = ~Q('term', enterpriseType=keywords[1])
                # 企业分类
                else:
                    q = ~Q('terms', enterpriseType=ENTERPRISE_TYPE_MAPPING[keywords[0]])
                
                q_list.append(q)

            # 不等于所有
            query = reduce(lambda x, y: x & y, q_list)

        else:
            raise ValueError("unknown op type")

        return query
    
    @classmethod
    def enterprise_scale_alg_v2_search(cls, range_dict):
        """
        公司规模范围查询
        
        Args:
            range_dict: 范围字典

        Returns:
            query: 查询语句
        """
        query_list = []
        for op, value in range_dict.items():
            if op == Operation.GTE:
                q = Q('range', enterpriseScaleAlgV2__min={'gte': value})
            elif op == Operation.LTE:
                q = Q('range', enterpriseScaleAlgV2__max={'lte': value})
            else:
                raise ValueError("unknown op type")
        
            query_list.append(q)

        return Q('bool', filter=query_list)
    
    @classmethod
    def annual_turnover_alg_v2_search(cls, range_dict):
        """
        年营业额范围查询
        
        Args:
            range_dict: 范围字典

        Returns:
            dict: 搜索结果
        """
        query_list = []
        for op, value in range_dict.items():
            if op == Operation.GTE:
                q = Q('range', annualTurnoverAlgV2__min={'gte': value})
            elif op == Operation.LTE:
                q = Q('range', annualTurnoverAlgV2__max={'lte': value})
            else:
                raise ValueError("unknown op type")
        
            query_list.append(q)

        return Q('bool', filter=query_list)
    
    @classmethod
    def recruiting_published_time_search(cls, op_list):
        """招聘岗位发布时间查询

        招聘子文档-招聘岗位发布时间查询
        
        Args:
            op_list: 操作列表

        Returns:
            dict: 搜索结果
        """
        query_list = []
        for op_item in op_list:
            if Operation.GTE in op_item or Operation.LTE in op_item:
                range_dict = {**op_item}
                sub_query = Q('nested',
                    path=Enterprise.Field.recruitingList,
                    query=AdvanceSearchQueryBuilder.range_search(
                        'recruitingList.recruitingPublishedTime', range_dict
                    )
                )
            else:
                raise ValueError("unknown op type")
            
            query_list.append(sub_query)
        
        return reduce(lambda x, y: x & y, query_list)

    
def main(): 
    import json
    from apps.model.enterprise_search import enterprise_search

    filter_condition = """

{"must": [
    {"operStatus_v2": [{"eq": [["营业"]]}]}, 
    {"enterpriseType": [{"eq": [["国有"], ["民营"]]}]}, 
    {"should": [{"name": [{"in": ["物流", "智慧停车", "停车管理", "自动驾驶", "智能驾驶", "无人车", "智能装备", "智能汽车", "导控", "智能科技", "自动化研究", "通讯设备", "航空科技", "导航", "车联网", "智驾", "环保机械", "通信器件", "智慧泊车", "智联网", "航空工业", "汽车"]}]}, 
        {"industriesV2": [{"eq": [["交通运输、仓储和邮政业", "道路运输业"], ["交通运输、仓储和邮政业", "水上运输业"], ["交通运输、仓储和邮政业", "航空运输业"]]}]}]}, 
        {"industriesV2": [{"eq": [["制造业"], ["交通运输、仓储和邮政业", "道路运输业"], ["交通运输、仓储和邮政业", "水上运输业"], ["交通运输、仓储和邮政业", "航空运输业"], ["信息传输、软件和信息技术服务业"], ["租赁和商务服务业"], ["科学研究和技术服务业"]]}]}, 
    {"hasMobile": [{"exist": "1"}]}, {"regCapitalRmb": [{"gte": 100, "lte":5000}]},
    {"enterpriseScaleAlgV2": [{"gte": "10000", "lte":"100000"}]}
    
]}


    """
    compound_clause = AdvanceSearchQueryBuilder.build_query(json.loads(filter_condition))

    search_clause = enterprise_search.query(compound_clause)

    response = search_clause.execute().to_dict()
    print(json.dumps(response, indent=2, ensure_ascii=False))
    print(json.dumps(search_clause.to_dict(), indent=2, ensure_ascii=False))


if __name__ == '__main__':
    main()