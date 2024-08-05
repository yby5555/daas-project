# -*- coding: utf-8 -*-
"""
    tungee_paas.py
    ~~~~~~~~~~~~~~~~~~~~~~~

    探迹paas相关接口

    :author: yx
    :copyright: (c) 2022, Tungee
    :date created: 2022-03-04
    :python version: 3.8

"""
from datetime import datetime
from hashlib import md5
from random import sample
from pdb import set_trace
from json import dumps
import string

import requests

from apps.model.company import Company
from ...configs import cluster_configs


class PaasApi(object):
    """tungee paas 接口对接类"""

    @classmethod
    def signature(cls, secret_key, params):
        # 签名
        keys = sorted(list(params.keys()))
        params_str = ''
        for key in keys:
            params_str += str(params[key])
        params_str += secret_key
        return md5(params_str.encode('utf-8')).hexdigest()

    @classmethod
    def sign(cls, secret_id, secret_key, params):
        # 加密
        params['accessToken'] = secret_id
        params['timestamp'] = datetime.utcnow().strftime("%Y-%m-%dT%H:%M:%S")
        params['signatureNonce'] = ''.join(
                sample(string.ascii_uppercase + string.digits, 16))
        params['signature'] = cls.signature(secret_key, params)

    @classmethod
    def create_company_user(cls, secret_id, secret_key, phone, 
                            name, role_id, department_ids, visible_products):
        """创建员工"""
        url = cluster_configs['tungee_pass.host'] + '/api/open-api/company-user/register'
        params = {
                'visible_products': visible_products,
                'phone': phone,
                'name': name,
                'role_id': role_id,
                'department_ids': department_ids,
                }
        cls.sign(secret_id, secret_key, params)
        rsp = requests.put(url=url, data=params)
        return rsp.json()

    @classmethod
    def search_enterprise_names(cls, secret_id, secret_key, enterprise_names, enterprise_code):
        """企业名称搜索"""
        url = cluster_configs['tungee_pass.host'] + '/api/open-api/enterprise/brief-enterprise-search'
        params = {
                'enterprise_names': enterprise_names,
                'enterprise_code': enterprise_code,
                }
        cls.sign(secret_id ,secret_key, params)
        rsp = requests.get(url=url, params=params)
        return rsp.json()

    @classmethod
    def login_without_password(cls, client_id, ticket):
        """免密登录"""
        url = cluster_configs['tungee_pass.host'] + '/api/tungee_paas/tungee/login-without-pwd'
        params = {
                'clientId': client_id,
                'ticket': ticket,
                }
        rsp = requests.get(url=url, params=params)
        return rsp.json()

    @classmethod
    def unlock_enterprise(cls, secret_id, secret_key, enterprise_ids):
        """
        ## 解锁企业id

            POST  `/api/open-api/common_rsync/enterprise/channel-unlock-enterprises`

        Params:
        * `transport_enterprise_ids` (str) - 企业id(多个以,分割)

        Returns
        * `stat` (int) - 状态
            * `0` - 失败
            * `1` - 成功
        """
        url = cluster_configs["tungee_pass.host"] + "/api/open-api/common_rsync/enterprise/channel-unlock-enterprises"
        params = {
            "transport_enterprise_ids": enterprise_ids
        }
        cls.sign(secret_id, secret_key, params)
        rsp = requests.post(url=url, params=params)
        return rsp.json()

    @classmethod
    def get_enterprise_business_dimension(cls, secret_id, secret_key, name, match_keyword, keyword_type):
        """
        ## 获取工商一维数据

            GET '/api/open-api/enterprise/business/detail'

        Params:
        * `name` (str) - 搜索关键字(企业名称|注册码|社会统一信用码)
        * `match_keyword` (str) *optional* 搜索关键字(企业名称|注册码|同一信用码|企业id)
        * `keyword_type` (str) *optional*
            `entity_name` 企业名称
            `entity_id`企业id
            `reg_num` 注册号
            `social_code` 统一社会信用代码

        Returns:
        * `code` (int) - 响应返回码
        * `msg` (str) - 请求返回信息
        * `total` (int) - 返回数据总数
        * `data` (list of dict)
            * `_id` (str)
            * `name` (string) - 企业名
            * `operStatus` (string) - 营业状态
            * `legalRepresentative` (string) - 企业法人
            * `regCapital` (dict) - 注册资本
                * `value` (float) - 值
                * `coinType` (string) - 币种
            * `enterpriseType` (string) - 公司类型
            * `foundTime` (string) - 成立日期(YYYY-MM-DD)
            * `businessTerm` (dict) - 营业期限
                * `min` (string) - 起始时间，YYYY-MM-DD
                * `max` (string) - 终止时间，YYYY-MM-DD
            * `licensingDate` (string) - 核准日期
            * `calEnterpriseScale` (str) - 公司规模
            * `industry` (dict) - 所属行业
                * `firstIndustry` - 一级行业
                * `secondIndustry` - 二级行业
                * `thirdIndustry` - 三级行业
                * `fourthIndustry` - 四级行业
            * `address`(string) - 企业地址
            * `business` (string) - 经营范围
            * `socialCreditCode` (string) - 统一社会信用代码
            * `regNumber` (string) - 注册号
            * `orgCode` (string) - 组织机构代码
            * `registrationAuthority` (string) - 登记机关
            * `addressValue` (str)
                * `province` *optional* (str)
                * `city` *optional* (str)
                * `district` *optional* (str)
                * `value` *optional* (str)

        Errors: ``
        """
        url = cluster_configs['tungee_pass.host'] + '/api/open-api/enterprise/business/detail'
        params = {
            "name": name,
            "match_keyword": match_keyword,
            "keyword_type": keyword_type,
        }
        cls.sign(secret_id, secret_key, params)
        rsp = requests.get(url=url, params=params)
        return rsp.json()

    def paas_post(self, company_id, url, body):
        """
        paas openapi post

        查找企业用户 获取token和密钥增加sign
        请求返回结果

        """
        url = cluster_configs['tungee_pass.host'] + url

        # 查找用户企业
        company = Company.s_col.find_one(company_id)

        # 增加签名
        self.sign(company[Company.SECRET_ID], company[Company.SECRET_KEY], body)
        rsp = requests.post(url=url, data=body)

        return rsp.json()

    def estate_search(self, company_id, params):
        """
        请求企业二次维度数据

        """
        return self.paas_post(
            company_id,
            "/api/open-api/estate/search",
            { "params": dumps(params) }
        )

    def get_doncus_leads(self, company_id, params):
        """
        获取线索的黑白名单

        """
        return self.paas_post(
            company_id,
            "/api/open-api/estate/leads/doncustags",
            { "params": dumps(params) }
        )

    def monitor_enterprise(self, company_id: str, enterpriseid: str, action: str):
        """
        异动监控 监控企业

        :param company_id: 公司ID
        :param enterpriseid: 需要监控的企业ID
        :param action: add 添加企业 del 删除企业

        """
        return self.paas_post(
            company_id,
            "/api/open-api/estate/montorenterprise",
            { "company_id": company_id, "enterpriseid": enterpriseid, "action": action }
        )

    def get_batch_enterprise(self, company_id: str, company_user_id: str):
        """
        获取批量查询的企业列表

        :param company_id: 企业ID
        :param company_user_id: 用户ID

        """
        return self.paas_post(
            company_id,
            "/api/open-api/estate/batchenterprise",
            { "company_user_id": company_user_id }
        )

    def get_unlockleads(self, company_id: str, params: str):
        """
        获取 企业解锁

        :param company_id: 企业ID
        :param params: 参数

        """
        return self.paas_post(
            company_id,
            "/api/open-api/estate/doncusleads",
            { "params": dumps(params) }
        )

    @classmethod
    def get_zhongdian_report_list(cls, secret_id, secret_key, params):
        """
        ## 获取中电需要的产业报告
            GET `/api/open-api/zhongdian/report/list`

        Params:
        * `report_type` (int)
            * `1` - 产业图谱分析
            * `2` - 区域分析

        * `search_word` (str) *optional* - 搜索的报告名称
        * `begin_time` (timestamp) *optional* - 开始时间，ms
        * `end_time` (timestamp) *optional* - 结束时间，ms
        * `start`
        * `end`
        * `status` (int)
            * `0` -失败；
            * `1` -成功；
            * `2` -生成中
        * `sortDirection` (int) *optional* -1逆序，1升序
        * `sortField` (str) *optional*
            * create_time

        Returns：
        * `stat` (int)
        * `total` (str) - 报告总数
        * `first_time` (bool) - 是否第一次创建报告
        * `datas` (list of dict) - 报告列表
            * `_id` (str)
            * `name` (str) - 报告名称
            * `create_time` (str)
            * `status` (int) - 生成状态：0-失败；1-成功；2-生成中
            * `creator` (str) - 创建人
            * `file_type` (str) - 文件类型
            * `download_url` (str)
            * `img` (str) - 封面
            * `industry` (str) - 标签
            * `download_url` (str)
        """
        url = cluster_configs["tungee_pass.host"] + "/api/open-api/zhongdian/report/list"
        cls.sign(secret_id, secret_key, params)
        rsp = requests.get(url=url, params=params)
        return rsp.status_code, rsp.json()

    @classmethod
    def get_zhongdian_report_model_list(cls, secret_id, secret_key, params):
        """
        ## 获取中电创建报告所需关联数据模型
            GET `/api/open-api/zhongdian/report/model-list`

        Params:
        * `report_type` (int)
            * `1` - 产业图谱分析
            * `2` - 区域分析

        Returns：
        * `stat` (int)
        * `data` (list of dict)
            * `_id` (str) - 模型id
            * `name` (str) - 模型名称
        """
        url = cluster_configs["tungee_pass.host"] + "/api/open-api/zhongdian/report/model-list"
        cls.sign(secret_id, secret_key, params)
        rsp = requests.get(url=url, params=params)
        return rsp.status_code, rsp.json()

    @classmethod
    def zhongdian_create_report(cls, secret_id, secret_key, params):
        """
        ## 中电创建报告
            POST `/api/open-api/zhongdian/report/create`

        Params:
        * `report_type` (int)
            * `1` - 产业图谱分析
            * `2` - 区域分析
        * `name` (str) - 报告名称
        * `_id` (str) - 模型id
        * `model_name` (str) - 模型名称

        Returns：
        * `stat` (int)
        """
        url = cluster_configs["tungee_pass.host"] + "/api/open-api/zhongdian/report/create"
        cls.sign(secret_id, secret_key, params)
        rsp = requests.post(url=url, data=params)
        return rsp.status_code, rsp.json()
