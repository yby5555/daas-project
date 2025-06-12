# -*- coding: utf-8 -*-
"""
    ecommerce.py
    ~~~~~~~
    
    电商模块处理逻辑
    
    :author: YangYongKeng
    :copyright: (c) 2025, Tungee
    :date created: 2025-06-11
    :python version: 3.8
"""
from datetime import datetime

from apps.api_internal import Error
from apps.model.industrial_merchants.daas_enterprise import DaasEnterprise
from apps.third_party.langchao import langchao_api
from apps.extensions import logger
from apps.utils.common import strQ2B
from apps.utils.id_helper import name_id_to_la_id


def validate_month_format(month: str) -> bool:
    try:
        # 尝试解析日期
        datetime.strptime(month, '%Y-%m-%d')
        return True
    except ValueError:
        try:
            # 尝试解析月份
            datetime.strptime(month, '%Y-%m')
            return True
        except ValueError:
            return False


def logic_get_enterprise_store_details(keyword, keyword_type, stats_month):
    """企业店铺明细

    Args:
        keyword (str): 企业名称/企业id/统一社会信用代码/注册号
        keyword_type (str): name/nameId/socialCreditCode/regNumber
        stats_month (str): 统计月份

    Returns:
        dict: 
        字段 类型 中文名 描述
        name String 企业名称
        socialCreditCode String 统一社会信用代码
        regNumber String 注册号
        legalRepresentative String 企业法人
        address String 企业地址   
        foundTime String 成立日期
        companyShopNum String 店铺数量
        shopList list of dict 店铺列表
        score Float 电商企业评分
        level String 电商企业评级
    """
    try:
        stats_month = datetime.strptime(stats_month, '%Y%m').strftime('%Y-%m')
    except (AssertionError, TypeError):
        return 0, Error.PARAMS_ERROR, None, None
    
    # 名称中文括号转换成英文括号
    if keyword_type == 'name':
        keyword = strQ2B(keyword)

    # 查询企业库
    enterprise_doc = DaasEnterprise.s_col.find_one(
        {keyword_type: keyword},
        [
            DaasEnterprise.Field._id,
            DaasEnterprise.Field.name,
            DaasEnterprise.Field.socialCreditCode,
            DaasEnterprise.Field.regNumber,
            DaasEnterprise.Field.legalRepresentative,
            DaasEnterprise.Field.address,
            DaasEnterprise.Field.foundTime,
        ]
    )
    if not enterprise_doc:
        return 0, Error.PARAMS_ERROR, None, None
    if not enterprise_doc.get(DaasEnterprise.Field.socialCreditCode) or not enterprise_doc.get(DaasEnterprise.Field.name):
        return 0, Error.GET_DATA_FAIL, None, None
    
    enterprise_doc['nameId'] = name_id_to_la_id(enterprise_doc.pop(DaasEnterprise.Field._id))
    req_info = {'nameId': enterprise_doc['nameId']}
    
    # 查询电商库
    enterprise_store_details = langchao_api.get_enterprise_store_details(
        company_name="",
        credit_code=enterprise_doc[DaasEnterprise.Field.socialCreditCode], 
        data_month=stats_month
    )

    company_name = enterprise_doc[DaasEnterprise.Field.name].replace("(", "（").replace(")", "）")
    ecommerce_enterprise_score = langchao_api.get_ecommerce_enterprise_score(
        company_name=company_name,
        credit_code=enterprise_doc[DaasEnterprise.Field.socialCreditCode]
    )
    
    # 结果处理
    for item in enterprise_store_details['data'].get('shopList', []):
        item['statsMonth'] = datetime.strptime(item['dataMonth'], '%Y-%m-%d').strftime('%Y%m')
        item.pop('dataMonth', None)
        item.pop('platformId', None)
        item.pop('creditcode', None)
        item.pop('companyName', None)

    result = {
        **enterprise_doc,
        **enterprise_store_details['data'],
        **ecommerce_enterprise_score['data'],
    }
    if result:
        return 1, None, result, req_info
    else:
        return 0, Error.GET_DATA_FAIL, None, None
