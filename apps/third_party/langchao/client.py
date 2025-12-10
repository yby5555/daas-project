"""
浪潮API客户端
"""

import base64
import hashlib
import hmac
import json
import time
import uuid
from datetime import datetime

import requests

from apps.third_party.langchao.encrypt_decrypt_util import EncryptDecryptUtil
from apps.configs.third_party_config import langchao_config


class LangChaoClient:
    """浪潮API客户端"""

    url = "https://dataapi.ydt365.cn/fsp-gateway/getData"

    def __init__(self, app_id, app_key) -> None:
        self.app_id = app_id  # 需要联系工作人员线下提供
        self.app_key = app_key  # 需要联系工作人员线下提供

    @staticmethod
    def generate_sign(data: str, key: str) -> str:
        """生成HMAC-SHA256签名"""
        key_bytes = key.encode("utf-8")
        data_bytes = data.encode("utf-8")
        signature = hmac.new(key_bytes, data_bytes, hashlib.sha256).digest()
        return base64.b64encode(signature).decode("utf-8")

    @staticmethod
    def generate_random_string() -> str:
        """生成16位随机字符串"""
        return str(uuid.uuid4()).replace("-", "")[:16]

    def json_post(self, service_id: str, data: dict) -> dict:
        """发送POST请求"""
        # 入参加密加签
        data_encrypt = EncryptDecryptUtil.generate_encrypt_request(
            json.dumps(data, separators=(",", ":"), ensure_ascii=False)
        )
        # 构建请求参数
        request_data = {
            "serviceId": service_id,
            "callDesc": "",
            "encryptData": {
                "encryptedData": data_encrypt["requestData"],
                "key": data_encrypt["key"],
                "signatureData": data_encrypt["signatureData"],
            },
        }

        app_id = self.app_id
        timestamp = str(int(time.time() * 1000))
        nonce = self.generate_random_string()
        text_sign = app_id + timestamp + nonce
        sign = self.generate_sign(text_sign, self.app_key)
        service_version = "1.1.0"

        # 接口请求头
        headers = {
            "appId": app_id,
            "nonce": nonce,
            "timestamp": timestamp,
            "sign": sign,
            "serviceVersion": service_version,
        }
        headers.update({
            "Content-Type": "application/json",
            "Accept": "application/json",
        })

        try:
            response = requests.post(
                self.url,
                json=request_data,
                headers=headers,
                timeout=60,
            )
            response_data = response.json()

            # 基础数据校验
            if not response_data:
                return {"code": -1, "message": "响应数据为空"}

            # 解密响应数据
            result = response_data.get("result", {})
            if not result:
                return response_data

            encrypted_result = result.get("encryptedData")
            sm4_key = result.get("key")
            signature_data = result.get("signatureData")

            # 解密和验证签名
            try:
                decrypted_result = EncryptDecryptUtil.decrypt_data(
                    encrypted_result, sm4_key, signature_data
                )
            except Exception as e:
                return {"code": -1, "message": f"数据解密失败: {str(e)}"}
                
        except requests.Timeout:
            return {"code": -1, "message": "请求超时"}
        except requests.ConnectionError:
            return {"code": -1, "message": "网络连接失败"}
        except Exception as e:
            return {"code": -1, "message": f"请求异常: {str(e)}"}

        return decrypted_result
    
    def get_ecommerce_enterprise_info(self, company_name: str, credit_code: str) -> dict:
        """电商企业信息

        查询最新月份的企业基本信息。

        Args:
            company_name (str): 企业名称
            credit_code (str): 统一社会信用代码

        Returns:
            dict:
            参数名 参数描述 数据类型 是否必须 备注
            keyno 统一社会信用代码 String 是
            companyname 企业名称 String 是
            regno 工商注册号 String 是
            orgcode 组织机构代码 String 是
            belongorg 登记机关 String 是
            opername 法定代表人 String 是
            orgtype 企业类型 String 是
            province 行政区划-省份 String 是
            city 行政区划-城市 String 是
            countyNew 行政区划-县区 String 是
            industry 国民经济行业门类 String 是
            subindustry 国民经济行业大类 String 是
            startdate 成立日期 String 是
            enddate 注销吊销日期 String 是
            status 登记状态 String 是
            registcapi 注册资本 String 是
            address 住所 String 是
            comscope 经营范围 String 是
            termstart 营业期限自 String 是
            termend 营业期限至 String 是
            verifydate 核准日期 String 是
            usedName 曾用名 String 是
            taxpayerQuality 纳税人资质 String 是
            insuredNum 参保人数 Number 是
            staffSize 人员规模 String 是
            contributedCapital 实缴资本 String 是
            taxPayerIdenNo 税号 String 是
            website 网址 String 是
            mail 邮箱 String 是
        """
        service_id = "DSF.JINAN.TYDSJXYGLYXGS.TYZX.QYJBXX.1002"
        
        # 请求参数
        request_params = {
            "companyName": company_name,
            "creditCode": credit_code
        }

        response_data = self.json_post(service_id, request_params)

        return response_data

    def get_enterprise_store_details(self, company_name: str, credit_code: str, data_month: str) -> dict:
        """企业店铺明细

        查询某一指定企业，在某月份有哪些店铺。

        Args:
            company_name (str): 企业名称
            credit_code (str): 统一社会信用代码
            data_month (str): 月份日期

        Returns:
            dict:
            参数名 参数描述 数据类型 是否必须 备注
            companyShopNum 店铺数（家） String 是
            shopList 店铺信息-start Array 是
            dataMonth 月份 String 是 格式：yyyy-MM- dd
            platformId 平台ID String 是
            platform 平台名称 String 是
            shopId 店铺ID String 是
            shopName 店铺名称ID String 是
            creditcode 统一社会信用代码 String 是
            companyName 企业名称 String 是
            shopList 店铺信息-end Array 是
        """
        service_id = "DSF.JINAN.TYDSJXYGLYXGS.TYZX.QYDPMX.1003"
        
        # 请求参数
        request_params = {
            "companyName": company_name,
            "creditCode": credit_code,
            "dataMonth": data_month
        }

        response_data = self.json_post(service_id, request_params)

        return response_data
    
    def get_enterprise_monthly_sales(self, company_name: str, credit_code: str, data_month: str) -> dict:
        """企业当月销售

        查询某一指定企业在某个月的销售量。

        Args:
            company_name (str): 企业名称
            credit_code (str): 统一社会信用代码
            data_month (str): 月份日期

        Returns:
            dict: 
            参数名 参数描述 数据类型 是否必须 备注
            dataMonth 月份 String 是 格式：yyyy-MM- dd
            creditcode 统一社会信用代码 String 是
            companyName 企业名称 String 是
            companySalesVolume 月销量（万件） Number 是
            companySalesAmount 月销售额（万元） Number 是
            companySalesVolumeYoy 月销量同比（%） Number 是
            companySalesAmountYoy 月销售额同比（%）Number 是
        """
        service_id = "DSF.JINAN.TYDSJXYGLYXGS.TYZX.QYDYXS.1004"
        
        # 请求参数
        request_params = {
            "companyName": company_name,
            "creditCode": credit_code,
            "dataMonth": data_month
        }

        response_data = self.json_post(service_id, request_params)

        return response_data
    
    def get_enterprise_cumulative_sales(self, company_name: str, credit_code: str, data_month: str) -> dict:
        """企业累计销售

        查询某一指定企业在当年、近 6/12个月的累计销售量。

        Args:
            company_name (str): 企业名称
            credit_code (str): 统一社会信用代码
            data_month (str): 月份日期

        Returns:
            dict: 
            参数名 参数描述 数据类型 是否必须 备注
            dataMonth 月份 String 是 格 式 ：yyyy-MM-dd
            creditcode 统一社会信用代码 String 是
            companyName 企业名称 String 是
            companySalesVolumeSum6 过去六个月累计销量（万件） String 是
            companySalesAmountSum6 过去六个月累计销售额（万元） String 是
            companySalesVolumeSum12 过去十二个月累计销量（万件） String 是
            companySalesAmountSum12 过去十二个月累计销售额（万元） String 是
            companySalesVolumeSumYoy 当年累计销量同比（%） String 是
            companySalesAmountSumYoy 当年累计销售额同比（%） String 是
            companySalesVolumeSum 当年累计销量（万件） String 是
            companySalesAmountSum 当年累计销售额（万元） String 是
        """
        service_id = "DSF.JINAN.TYDSJXYGLYXGS.TYZX.QYLJXS.1005"
        
        # 请求参数
        request_params = {
            "companyName": company_name,
            "creditCode": credit_code,
            "dataMonth": data_month
        }

        response_data = self.json_post(service_id, request_params)

        return response_data

    def get_ecommerce_enterprise_score(self, company_name: str, credit_code: str) -> dict:
        """电商企业评分

        查询某一电商企业综合评分及等级

        Args:
            company_name (str): 企业名称
            credit_code (str): 统一社会信用代码

        Returns:
            dict: 
            参数名 参数描述 数据类型 是否必须 备注
            score 企业评分 Float 是
            level 企业评分等级 String 是
        """
        service_id = "DSF.JINAN.TYDSJXYGLYXGS.ZXMX.DSQYPFMX.1016"
        
        # 请求参数
        request_params = {
            "companyName": company_name,
            "creditCode": credit_code,
        }

        response_data = self.json_post(service_id, request_params)

        # 处理电商企业评分接口返回的数据
        if response_data.get('data'):
            response_data['data'] = json.loads(response_data['data'])
        else:
            response_data['data'] = {}

        return response_data

    def get_store_basic_info(self, platform_id: str, shop_id: str, shop_name: str, data_month: str) -> dict:
        """店铺基本信息

        查询最新月份的店铺基本信息

        Args:
            platform_id (str): 平台id
            shop_id (str): 店铺id
            shop_name (str): 店铺名称
            data_month (str): 月份日期

        Returns:
            dict:
            参数名 参数描述 数据类型 是否必须 备注
            dataMonth 月份 String 是 格式：yyyy-MM-dd
            shopId 店铺id String 是
            shopName 店铺名称 String 是
            platformId 平台id String 是
            platform 平台名称 String 是
            creditcode 统一社会信用代码 String 是
            companyName 企业名称-最新 String 是
            shopItemNum 商品数（个） String 是
            isSelfRun 是否自营 String 是 枚举值：是、否
            shopUrl 店铺url String 是
            shopOpenDate 店铺开店时间 String 是 格式：yyyy-MM-dd
            shopOpenYears 店铺开店时长 String 是
            shopSatatus 店铺状态 String 是
            shopCloseDate 店铺关店时间 String 是 格式：yyyy-MM-dd
            mainBusiness 店铺主营（平台分类） String 是
            statMainBusiness 店铺主营（商务部分类） String 是 详见附录一(一级行业列)
            businessScope 店铺经营范围 String 是
            companyProvince 公司所在省份 String 是
            companyCity 公司所在城市 String 是
            companyCounty 公司所在区县 String 是
            companyAreaCode 公司所在地区代码 String 是
            shopProvince 店铺所在省份 String 是
            shopCity 店铺所在城市 String 是
            shopCounty 店铺所在区县 String 是
            shopAreaCode 店铺所在地区代码 String 是
            shopDeliveryProvince 店铺主要发货省份 String 是
            shopDeliveryCity 店铺主要发货城市 String 是
            shopDeliveryCounty 店铺主要发货区县 String 是
            shopDeliveryCode 店铺主要发货地区代码 String 是
        """
        service_id = "DSF.JINAN.TYDSJXYGLYXGS.TYZX.DPJBXX.1006"
        
        # 请求参数
        request_params = {
            "platformId": platform_id,
            "shopId": shop_id,
            "shopName": shop_name,
            "dataMonth": data_month
        }

        response_data = self.json_post(service_id, request_params)

        return response_data
    
    def get_store_monthly_sales(self, platform_id: str, shop_id: str, data_month: str) -> dict:
        """店铺当月销售

        查询某一指定店铺在某个月的销售量。

        Args:
            platform_id (str): 平台ID
            shop_id (str): 店铺ID
            data_month (str): 月份日期

        Returns:
            dict: 
            参数名 参数描述 数据类型 是否必须 备注
            dataMonth 月份 String 是 格式：yyyy-MM- dd
            shopId 店铺id String 是
            shopName 店铺名称 String 是
            platformId 平台id String 是
            platform 平台名称 String 是
            shopSalesVolume 月销量（万件） String 是
            shopSalesAmount 月销售额（万元） String 是
            shopSalesVolumeYoy 月销量同比（%） String 是
            shopSalesAmountYoy 月销售额同比（%）String 是
        """
        service_id = "DSF.JINAN.TYDSJXYGLYXGS.TYZX.DPDYXS.1007"
        
        # 请求参数
        request_params = {
            "platformId": platform_id,
            "shopId": shop_id,
            "dataMonth": data_month
        }

        response_data = self.json_post(service_id, request_params)

        return response_data
    
    def get_store_cumulative_sales(self, platform_id: str, shop_id: str, data_month: str) -> dict:
        """店铺累计销售

        查询某一指定店铺在当年、近 6/12个月的累计销售量。

        Args:
            platform_id (str): 平台ID
            shop_id (str): 店铺ID
            data_month (str): 月份日期

        Returns:
            dict: 
            参数名 参数描述 数据类型 是否必须 备注
            dataMonth 月份 String 是 格 式 ： yyyy-MM-dd
            shopId 店铺id String 是
            shopName 店铺名称 String 是
            platformId 平台id String 是
            platform 平台名称 String 是
            creditcode 统一社会信用代码 String 是
            companyName 企业名称-最新 String 是
            shopSalesVolumeSum6 近6个月累计销量（万件）String 是
            shopSalesAmountSum6 近6个月累计销售额（万元） String 是
            shopSalesVolumeSum12 近12个月累计销量（万件） String 是
            shopSalesAmountSum12 近12个月累计销售额（万元） String 是
            shopSalesVolumeSumYoy 年累计销量同比（%） String 是
            shopSalesAmountSumYoy 年累计销售额同比（%） String 是
            shopSalesVolumeSum 当年累计销量（万件） String 是
            shopSalesAmountSum 当年累计销售额（万元） String 是
        """
        service_id = "DSF.JINAN.TYDSJXYGLYXGS.TYZX.DPLJXS.1008"

        # 请求参数
        request_params = {
            "platformId": platform_id,
            "shopId": shop_id,
            "dataMonth": data_month
        }

        response_data = self.json_post(service_id, request_params)

        return response_data
    
    def get_ecommerce_store_reviews(self, platform_id: str, shop_id: str, data_month: str) -> dict:
        """电商店铺评价

        查询某一指定企业某月份下，在指定平台的下属店铺评分汇总信息

        Args:
            platform_id (str): 平台ID
            shop_id (str): 店铺ID
            data_month (str): 月份日期

        Returns:
            dict: 
            参数名 参数描述 数据类型 是否必须 备注
            dataMonth 月份 String 是 格式：yyyyyMM
            platformId 平台ID String 是
            platform 平台名称 String 是
            shopId 店铺ID String 是
            shopName 店铺名称 String 是
            creditCode 统一社会信用代码 String 是
            companyName 企业名称-最新 String 是
            shopProvince 店铺所在省份 String 是
            shopCity 店铺所在城市 String 是
            shopCounty 店铺所在区县 String 是
            shopAreaCode 店铺所在地区代码 String 是
            shopCompScore 综合评分 Number 是
            itemdescScore 评分-描述相符 Number 是
            serviceScore 评分-服务态度 Number 是
            deliveryScore 评分-物流服务 Number 是
            itemdescRank 与同行业相比排名-描述相符 Number 是
            serviceRank 与同行业相比排名-服务态度 Number 是
            deliveryRank 与同行业相比排名-物流服务 Number 是
        """
        service_id = "DSF.JINAN.TYDSJXYGLYXGS.ZXMX.DSDPPJXX.1236"

        # 请求参数
        request_params = {
            "platformId": platform_id,
            "shopId": shop_id,
            "dataMonth": data_month
        }

        response_data = self.json_post(service_id, request_params)

        return response_data
    
    def get_store_top50_items(self, platform_id: str, shop_id: str, data_month: str) -> dict:
        """店铺TOP50热销商品

        查询某一店铺某一月份的热销商品

        Args:
            platform_id (str): 平台ID
            shop_id (str): 店铺ID
            data_month (str): 月份日期

        Returns:
            dict: 
            参数名 参数描述 数据类型 是否必须 备注
            dataMonth 月份 String 是 格式：yyyyyMM
            platformId 平台ID String 是
            platform 平台名称 String 是
            shopId 店铺ID String 是
            shopName 店铺名称 String 是
            creditCode 统一社会信用代码 String 是
            companyName 企业名称-最新 String 是
            shopProvince 店铺所在省份 String 是
            shopCity 店铺所在城市 String 是
            shopCounty 店铺所在区县 String 是
            shopAreaCode 店铺所在地区代码 String 是
            zmxyCinfoList 热销商品信息列表 Array 是 热销商品信息-start
                itemId 商品id String 是
                itemName 商品名称 String 是
                itemPrice 商品价格 Number 是
                itemSalesVolume 商品月销量（件） Number 是
                itemSalesAmount 商品月销售额（元）Number 是
                statCateNameLv1 一级类目 String 是
                statCateNameLv2 二级类目 String 是
                statCateNameLv3 三级类目 String 是
                rk 热销排名 Number 是
            zmxyCinfoList 热销商品信息列表 Array 是 热销商品信息-end
        """
        service_id = "DSF.JINAN.TYDSJXYGLYXGS.ZXMX.DPTOP50RXSP.1237"

        # 请求参数
        request_params = {
            "platformId": platform_id,
            "shopId": shop_id,
            "dataMonth": data_month
        }

        response_data = self.json_post(service_id, request_params)

        return response_data
    
    def get_store_sales_brand(self, platform_id: str, shop_id: str, data_month: str) -> dict:
        """店铺销售品牌信息

        查询某一店铺最新月份的销售品牌信息

        Args:
            platform_id (str): 平台ID
            shop_id (str): 店铺ID
            data_month (str): 月份日期

        Returns:
            dict: 
            参数名 参数描述 数据类型 是否必须 备注
            dataMonth 月份 String 是 格式：yyyyyMM
            platformId 平台ID String 是
            platform 平台名称 String 是
            shopId 店铺ID String 是
            shopName 店铺名称 String 是
            creditCode 统一社会信用代码 String 是
            companyName 企业名称-最新 String 是
            shopProvince 店铺所在省份 String 是
            shopCity 店铺所在城市 String 是
            shopCounty 店铺所在区县 String 是
            shopAreaCode 店铺所在地区代码 String 是
            brandSalesList 店铺品牌维度-start Array 是 店铺品牌维度-start
                brandNameStd 品牌标准名称 String 是
                salesVolume 相关商品当月销售量（件） Number 是
                salesAmount 相关商品当月销售额（元） Number 是
                salesVolumeSum 相关商品累计销售量（件） Number 是
                salesAmountSum 相关商品累计销售额（元） Number 是
            brandSalesList 店铺品牌维度-end Array 是 店铺品牌维度-end
        """
        service_id = "DSF.JINAN.TYDSJXYGLYXGS.ZXMX.DPXSPPXX.1238"

        # 请求参数
        request_params = {
            "platformId": platform_id,
            "shopId": shop_id,
            "dataMonth": data_month
        }

        response_data = self.json_post(service_id, request_params)

        return response_data


def main():
    langchao_api = LangChaoClient(langchao_config['app_id'], langchao_config['app_key'])

    # 发送请求
    print("发送请求时间")
    print(datetime.now())

    # request_params = {
    #     "companyName": "阿迪达斯体育（中国）有限公司",
    #     "creditCode": "91320594660088829J",
    #     "dataMonth": "2025-04"
    # }
    # print("请求参数：")
    # print(json.dumps(request_params, separators=(",", ":"), ensure_ascii=False))

    # response_data = langchao_api.get_enterprise_store_details(
    #     company_name='广州佳食鲜贸易有限公司', 
    #     credit_code='91440113MADRXWPF4C',
    #     data_month='2025-11'
    # )
    response_data = langchao_api.get_store_basic_info(
        platform_id="27",
        shop_id="",
        shop_name="广州佳食鲜贸易有限公司个人护理专营店",
        data_month=''
    )
    # response_data = langchao_api.get_enterprise_cumulative_sales(
    #     company_name=request_params['companyName'], 
    #     credit_code=request_params['creditCode'], 
    #     data_month=request_params['dataMonth']
    # )
    # response_data = langchao_api.get_enterprise_cumulative_sales(
    #     company_name="", credit_code="91320594660088829J", data_month="2025-05"
    # )
    
    # response_data = langchao_api.get_store_sales_brand(
    #     platform_id='1', shop_id='2211842372764', data_month='2025-05-01'
    # )
    # response_data = langchao_api.get_ecommerce_enterprise_score(
    #     company_name="阿迪达斯体育（中国）有限公司", credit_code="91320594660088829J"
    # )

    # 处理响应
    print("收到结果时间")
    print(datetime.now())

    print("解密后的结果：")
    print(response_data)
    print(json.dumps(response_data, ensure_ascii=False, indent=4))


if __name__ == "__main__":
    main()
