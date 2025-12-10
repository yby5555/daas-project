from datetime import datetime

from apps.third_party.langchao.client import LangChaoClient
from apps.third_party.langchao.models import (
    EnterpriseCumulativeSales, 
    EnterpriseMonthlySales, 
    EnterpriseStoreDetails, 
    EcommerceEnterpriseScore, 
    StoreBasicInfo, 
    StoreCumulativeSales, 
    StoreMonthlySales, 
    EcommerceStoreReviews,
    StoreSalesBrand,
    StoreTop50Items
)


class LangChaoProxy:
    """浪潮API代理，负责数据持久化和API调用"""
    
    def __init__(self, langchao_client: LangChaoClient):
        """
        初始化代理类
        
        Args:
            langchao_api: 浪潮api客户端
            mongo_client: MongoDB客户端
        """
        self.langchao_client = langchao_client
        
    def get_enterprise_store_details(self, company_name: str, credit_code: str, data_month: str) -> dict:
        """企业店铺明细"""
        # 构造查询条件
        query = {}
        if company_name:
            query.update({EnterpriseStoreDetails.Field.companyName: company_name})
        if credit_code:
            query.update({EnterpriseStoreDetails.Field.creditCode: credit_code})
        if data_month:
            query.update({EnterpriseStoreDetails.Field.dataMonth: data_month})

        # 从数据库获取数据
        data = EnterpriseStoreDetails.s_col.find_one(query, {'_id': 0, 'creditCode': 0, 'companyName': 0})
        if data:
            enterprise_store_details = {
                'code': '666666',
                'message': '查询数据库成功',
                'data': data
            }
        else:
            # 从API获取数据
            enterprise_store_details = self.langchao_client.get_enterprise_store_details(company_name, credit_code, data_month)
            # 保存到数据库
            if enterprise_store_details.get('data'):
                for item in enterprise_store_details['data'].get('shopList', []):
                    if not company_name and item.get(EnterpriseStoreDetails.Field.companyName):
                        company_name = item[EnterpriseStoreDetails.Field.companyName]
                    if not credit_code and item.get('creditcode'):
                        credit_code = item['creditcode']
                    if company_name and credit_code:
                        break

                EnterpriseStoreDetails.p_col.update_one(
                    query,
                    {
                        "$set": {
                            **enterprise_store_details['data'],
                            EnterpriseStoreDetails.Field.companyName: company_name,
                            EnterpriseStoreDetails.Field.creditCode: credit_code,
                        }
                    },
                    upsert=True
                )

        return enterprise_store_details

    def get_ecommerce_enterprise_score(self, company_name: str, credit_code: str) -> dict:
        """电商企业评分"""
        # 构造查询条件
        query = {}
        if company_name:
            query.update({EcommerceEnterpriseScore.Field.companyName: company_name})
        if credit_code:
            query.update({EcommerceEnterpriseScore.Field.creditCode: credit_code})

        # 从数据库获取数据
        data = EcommerceEnterpriseScore.s_col.find_one(query, {'_id': 0})
        if data:
            ecommerce_enterprise_score = {
                'code': '666666',
                'message': '查询数据库成功',
                'data': data
            }
        else:
            # 从API获取数据
            ecommerce_enterprise_score = self.langchao_client.get_ecommerce_enterprise_score(company_name, credit_code)
            # 保存到数据库
            if ecommerce_enterprise_score.get('data'):
                EcommerceEnterpriseScore.p_col.update_one(
                    query,
                    {"$set": ecommerce_enterprise_score['data']},
                    upsert=True
                )

        return ecommerce_enterprise_score
        
    def get_enterprise_monthly_sales(self, company_name: str, credit_code: str, data_month: str) -> dict:
        """企业月销售情况"""
        # 构造查询条件
        query = {}
        if company_name:
            query.update({EnterpriseMonthlySales.Field.companyName: company_name})
        if credit_code:
            query.update({EnterpriseMonthlySales.Field.creditcode: credit_code})
        if data_month:
            query.update({EnterpriseMonthlySales.Field.dataMonth: data_month})

        # 从数据库获取数据
        data = EnterpriseMonthlySales.s_col.find_one(query, {'_id': 0})
        if data:
            enterprise_monthly_sales = {
                'code': '666666',
                'message': '查询数据库成功',
                'data': data
            }
        else:
            # 从API获取数据
            enterprise_monthly_sales = self.langchao_client.get_enterprise_monthly_sales(company_name, credit_code, data_month)
            # 保存到数据库
            if enterprise_monthly_sales.get('data'):
                EnterpriseMonthlySales.p_col.update_one(
                    query,
                    {"$set": enterprise_monthly_sales['data']},
                    upsert=True
                )

        return enterprise_monthly_sales
        
    def get_enterprise_cumulative_sales(self, company_name: str, credit_code: str, data_month: str) -> dict:
        """企业累计销售情况"""
        # 构造查询条件
        query = {}
        if company_name:
            query.update({EnterpriseCumulativeSales.Field.companyName: company_name})
        if credit_code:
            query.update({EnterpriseCumulativeSales.Field.creditcode: credit_code})
        if data_month:
            query.update({EnterpriseCumulativeSales.Field.dataMonth: data_month})

        # 从数据库获取数据
        data = EnterpriseCumulativeSales.s_col.find_one(query, {'_id': 0})
        if data:
            enterprise_cumulative_sales = {
                'code': '666666',
                'message': '查询数据库成功',
                'data': data
            }
        else:
            # 从API获取数据
            enterprise_cumulative_sales = self.langchao_client.get_enterprise_cumulative_sales(company_name, credit_code, data_month)
            # 保存到数据库
            if enterprise_cumulative_sales.get('data'):
                EnterpriseCumulativeSales.p_col.update_one(
                    query,
                    {"$set": enterprise_cumulative_sales['data']},
                    upsert=True
                )

        return enterprise_cumulative_sales
        
    def get_store_basic_info(self, platform_id: str, shop_id: str, shop_name: str, data_month: str) -> dict:
        """店铺基本信息"""
        # 构造查询条件
        query = {}
        if platform_id:
            query.update({StoreBasicInfo.Field.platformId: platform_id})
        if shop_id:
            query.update({StoreBasicInfo.Field.shopId: shop_id})
        if shop_name:
            query.update({StoreBasicInfo.Field.shopName: shop_name})
        if data_month:
            query.update({StoreBasicInfo.Field.dataMonth: data_month})

        # 从数据库获取数据
        data = StoreBasicInfo.s_col.find_one(query, {'_id': 0})
        if data:
            store_basic_info = {
                'code': '666666',
                'message': '查询数据库成功',
                'data': data
            }
        else:
            # 从API获取数据
            store_basic_info = self.langchao_client.get_store_basic_info(platform_id, shop_id, shop_name, data_month)
            # 保存到数据库
            if store_basic_info.get('data'):
                StoreBasicInfo.p_col.update_one(
                    query,
                    {"$set": store_basic_info['data']},
                    upsert=True
                )

        return store_basic_info
        
    def get_store_monthly_sales(self, platform_id: str, shop_id: str, data_month: str) -> dict:
        """店铺月销售情况"""
        # 构造查询条件
        query = {}
        if platform_id:
            query.update({StoreMonthlySales.Field.platformId: platform_id})
        if shop_id:
            query.update({StoreMonthlySales.Field.shopId: shop_id})
        if data_month:
            query.update({StoreMonthlySales.Field.dataMonth: data_month})

        # 从数据库获取数据
        data = StoreMonthlySales.s_col.find_one(query, {'_id': 0})
        if data:
            store_monthly_sales = {
                'code': '666666',
                'message': '查询数据库成功',
                'data': data
            }
        else:
            # 从API获取数据
            store_monthly_sales = self.langchao_client.get_store_monthly_sales(platform_id, shop_id, data_month)
            # 保存到数据库
            if store_monthly_sales.get('data'):
                StoreMonthlySales.p_col.update_one(
                    query,
                    {"$set": store_monthly_sales['data']},
                    upsert=True
                )

        return store_monthly_sales
        
    def get_store_cumulative_sales(self, platform_id: str, shop_id: str, data_month: str) -> dict:
        """店铺累计销售情况"""
        # 构造查询条件
        query = {}
        if platform_id:
            query.update({StoreCumulativeSales.Field.platformId: platform_id})
        if shop_id:
            query.update({StoreCumulativeSales.Field.shopId: shop_id})
        if data_month:
            query.update({StoreCumulativeSales.Field.dataMonth: data_month})

        # 从数据库获取数据
        data = StoreCumulativeSales.s_col.find_one(query, {'_id': 0})
        if data:
            store_cumulative_sales = {
                'code': '666666',
                'message': '查询数据库成功',
                'data': data
            }
        else:
            # 从API获取数据
            store_cumulative_sales = self.langchao_client.get_store_cumulative_sales(platform_id, shop_id, data_month)
            # 保存到数据库
            if store_cumulative_sales.get('data'):
                StoreCumulativeSales.p_col.update_one(
                    query,
                    {"$set": store_cumulative_sales['data']},
                    upsert=True
                )

        return store_cumulative_sales
        
    def get_ecommerce_store_reviews(self, platform_id: str, shop_id: str, data_month: str) -> dict:
        """店铺评价信息"""
        # 构造查询条件
        query = {}
        if platform_id:
            query.update({EcommerceStoreReviews.Field.platformId: platform_id})
        if shop_id:
            query.update({EcommerceStoreReviews.Field.shopId: shop_id})
        if data_month:
            query.update({EcommerceStoreReviews.Field.dataMonth: datetime.strptime(data_month, '%Y-%m-%d').strftime('%Y%m')})

        # 从数据库获取数据
        data = EcommerceStoreReviews.s_col.find_one(query, {'_id': 0})
        if data:
            ecommerce_store_reviews = {
                'code': '666666',
                'message': '查询数据库成功',
                'data': data
            }
        else:
            # 从API获取数据
            ecommerce_store_reviews = self.langchao_client.get_ecommerce_store_reviews(platform_id, shop_id, data_month)
            # 保存到数据库
            if ecommerce_store_reviews.get('data'):
                EcommerceStoreReviews.p_col.update_one(
                    query,
                    {"$set": ecommerce_store_reviews['data']},
                    upsert=True
                )

        return ecommerce_store_reviews
        
    def get_store_top50_items(self, platform_id: str, shop_id: str, data_month: str) -> dict:
        """店铺TOP50热销商品"""
        # 构造查询条件
        query = {}
        if platform_id:
            query.update({StoreTop50Items.Field.platformId: platform_id})
        if shop_id:
            query.update({StoreTop50Items.Field.shopId: shop_id})
        if data_month:
            query.update({StoreTop50Items.Field.dataMonth: datetime.strptime(data_month, '%Y-%m-%d').strftime('%Y%m')})

        # 从数据库获取数据
        data = StoreTop50Items.s_col.find_one(query, {'_id': 0})
        if data:
            store_top50_items = {
                'code': '666666',
                'message': '查询数据库成功',
                'data': data
            }
        else:
            # 从API获取数据
            store_top50_items = self.langchao_client.get_store_top50_items(platform_id, shop_id, data_month)
            # 保存到数据库
            if store_top50_items.get('data'):
                StoreTop50Items.p_col.update_one(
                    query,
                    {"$set": store_top50_items['data']},
                    upsert=True
                )

        return store_top50_items
        
    def get_store_sales_brand(self, platform_id: str, shop_id: str, data_month: str) -> dict:
        """店铺销售品牌信息"""
        # 构造查询条件
        query = {}
        if platform_id:
            query.update({StoreSalesBrand.Field.platformId: platform_id})
        if shop_id:
            query.update({StoreSalesBrand.Field.shopId: shop_id})
        if data_month:
            query.update({StoreSalesBrand.Field.dataMonth: datetime.strptime(data_month, '%Y-%m-%d').strftime('%Y%m')})

        # 从数据库获取数据
        data = StoreSalesBrand.s_col.find_one(query, {'_id': 0})
        if data:
            store_sales_brand = {
                'code': '666666',
                'message': '查询数据库成功',
                'data': data
            }
        else:
            # 从API获取数据
            store_sales_brand = self.langchao_client.get_store_sales_brand(platform_id, shop_id, data_month)
            # 保存到数据库
            if store_sales_brand.get('data'):
                StoreSalesBrand.p_col.update_one(
                    query,
                    {"$set": store_sales_brand['data']},
                    upsert=True
                )

        return store_sales_brand      