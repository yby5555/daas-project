from datetime import datetime
from typing import List, Optional
from pymongo import ASCENDING, DESCENDING, IndexModel
from pymongo.collection import Collection
from pymongo.read_preferences import ReadPreference

from apps.datasource.mongo import get_mongodb
from apps.configs.third_party_config import langchao_config


mongodb = get_mongodb(
    database=langchao_config['mongodb.database'],
    host=langchao_config['mongodb.host'],
    is_auth=langchao_config['mongodb.is_auth'],
    auth_mechanism=langchao_config.get(
        'mongodb.auth_mechanism', 'SCRAM-SHA-1'),
    user=langchao_config['mongodb.user'],
    pwd=langchao_config['mongodb.pwd'],
    is_replica=langchao_config['mongodb.is_replica'],
    replica=langchao_config['mongodb.replica'],
)


class BaseModel:
    """基础模型类"""
    p_col: Collection  # 主库集合
    s_col: Collection  # 从库集合

    # 索引定义
    INDEXES: List[IndexModel] = []

    def __init_subclass__(cls):
        # 必须要有Field
        assert hasattr(cls, 'collection_name'), "`BaseModel`的子类必须包含`collection_name`用以声明表名"

        collection_name = getattr(cls, 'collection_name')

        # 创建主从集合
        cls.p_col = Collection(
            mongodb, collection_name, read_preference=ReadPreference.PRIMARY_PREFERRED
        )
        cls.s_col = Collection(
            mongodb, collection_name, read_preference=ReadPreference.SECONDARY_PREFERRED
        )

        # 创建索引
        if hasattr(cls, 'INDEXES') and cls.INDEXES:
            cls.create_indexes()

    @classmethod
    def create_indexes(cls):
        """创建索引"""
        cls.p_col.create_indexes(indexes=cls.INDEXES)
    


class EnterpriseStoreDetails(BaseModel):
    """企业店铺明细"""
    collection_name = "enterprise_store_details"

    class Field:
        companyName = 'companyName'
        creditCode = 'creditCode'
        dataMonth = 'dataMonth'
        companyShopNum = 'companyShopNum'  # 店铺数（家）
        shopList = 'shopList'  # 店铺信息

    # 定义索引
    INDEXES = [
        IndexModel([
            ('companyName', ASCENDING), ('dataMonth', DESCENDING)
        ], background=True),
        IndexModel([
            ('creditCode', ASCENDING), ('dataMonth', DESCENDING)
        ], background=True),
    ]


class EcommerceEnterpriseScore(BaseModel):
    """电商企业评分"""
    collection_name = "ecommerce_enterprise_score"

    class Field:
        companyName = 'companyName'
        creditCode = 'creditCode'
        score = 'score'  # 企业评分
        level = 'level'  # 企业评分等级

    # 定义索引
    INDEXES = [
        IndexModel([('companyName', ASCENDING)], background=True),
        IndexModel([('creditCode', ASCENDING)], background=True),
    ]


class EnterpriseMonthlySales(BaseModel):
    """企业月销售情况"""
    collection_name = "enterprise_monthly_sales"

    class Field:
        dataMonth = "dataMonth"
        companyName = "companyName"
        creditcode = "creditcode"
        companySalesAmount = "companySalesAmount"  # 月销售额（万元）
        companySalesAmountYoy = "companySalesAmountYoy"  # 月销售额同比（%）
        companySalesVolume = "companySalesVolume"  # 月销量（万件）
        companySalesVolumeYoy = "companySalesVolumeYoy"  # 月销量同比（%）

    # 定义索引
    INDEXES = [
        IndexModel([
            ('companyName', ASCENDING), ('dataMonth', DESCENDING)
        ], background=True),
        IndexModel([
            ('creditcode', ASCENDING), ('dataMonth', DESCENDING)
        ], background=True),
    ]

class EnterpriseCumulativeSales(BaseModel):
    """企业累计销售情况"""
    collection_name = "enterprise_cumulative_sales"

    class Field:
        dataMonth = "dataMonth"
        companyName = "companyName"
        creditcode = "creditcode"
        companySalesVolumeSum6 = "companySalesVolumeSum6"  # 过去六个月累计销量（万件）
        companySalesAmountSum6 = "companySalesAmountSum6"  # 过去六个月累计销售额（万元）
        companySalesVolumeSum12 = "companySalesVolumeSum12"  # 过去十二个月累计销量（万件）
        companySalesAmountSum12 = "companySalesAmountSum12"  # 过去十二个月累计销售额（万元）
        companySalesVolumeSumYoy = "companySalesVolumeSumYoy"  # 当年累计销量同比（%）
        companySalesAmountSumYoy = "companySalesAmountSumYoy"  # 当年累计销售额同比（%）
        companySalesAmountSum = "companySalesAmountSum"  # 当年累计销量（万件）
        companySalesVolumeSum = "companySalesVolumeSum"  # 当年累计销售额（万元）

    # 定义索引
    INDEXES = [
        IndexModel([
            ('companyName', ASCENDING), ('dataMonth', DESCENDING)
        ], background=True),
        IndexModel([
            ('creditcode', ASCENDING), ('dataMonth', DESCENDING)
        ], background=True),
    ]

class StoreBasicInfo(BaseModel):
    """店铺基本信息"""
    collection_name = "store_basic_info"

    class Field:
        dataMonth = "dataMonth"  # 月份
        shopId = "shopId"  # 店铺id
        shopName = "shopName"  # 店铺名称
        platformId = "platformId"  # 平台id
        platform = "platform"  # 平台名称
        creditcode = "creditcode"  # 统一社会信用代码
        companyName = "companyName"  # 企业名称
        shopItemNum = "shopItemNum"  # 商品数（个）
        isSelfRun = "isSelfRun"  # 是否自营
        shopUrl = "shopUrl"  # 店铺url
        shopOpenDate = "shopOpenDate"  # 店铺开店时间
        shopOpenYears = "shopOpenYears"  # 店铺开店时长
        shopSatatus = "shopSatatus"  # 店铺状态
        shopCloseDate = "shopCloseDate"  # 店铺关店时间
        mainBusiness = "mainBusiness"  # 店铺主营（平台分类）
        statMainBusiness = "statMainBusiness"  # 店铺主营（商务部分类）
        businessScope = "businessScope"  # 店铺经营范围
        companyProvince = "companyProvince"  # 公司所在省份
        companyCity = "companyCity"  # 公司所在城市
        companyCounty = "companyCounty"  # 公司所在区县
        companyAreaCode = "companyAreaCode"  # 公司所在地区代码
        shopProvince = "shopProvince"  # 店铺所在省份
        shopCity = "shopCity"  # 店铺所在城市
        shopCounty = "shopCounty"  # 店铺所在区县
        shopAreaCode = "shopAreaCode"  # 店铺所在地区代码
        shopDeliveryProvince = "shopDeliveryProvince"  # 店铺主要发货省份
        shopDeliveryCity = "shopDeliveryCity"  # 店铺主要发货城市
        shopDeliveryCounty = "shopDeliveryCounty"  # 店铺主要发货区县
        shopDeliveryCode = "shopDeliveryCode"  # 店铺主要发货地区代码

    # 定义索引
    INDEXES = [
        IndexModel([
            ('shopId', ASCENDING), 
            ('platformId', ASCENDING), 
            ('dataMonth', DESCENDING)
        ], background=True)
    ]

class StoreMonthlySales(BaseModel):
    """店铺月销售情况"""
    collection_name = "store_monthly_sales"

    class Field:
        dataMonth = "dataMonth"  # 月份
        shopId = "shopId"  # 店铺id
        shopName = "shopName"  # 店铺名称
        platformId = "platformId"  # 平台id
        platform = "platform"  # 平台名称
        shopSalesVolume = "shopSalesVolume"  # 月销量（万件）
        shopSalesAmount = "shopSalesAmount"  # 月销售额（万元）
        shopSalesVolumeYoy = "shopSalesVolumeYoy"  # 月销量同比（%）
        shopSalesAmountYoy = "shopSalesAmountYoy"  # 月销售额同比（%）

    # 定义索引
    INDEXES = [
        IndexModel([
            ('shopId', ASCENDING), 
            ('platformId', ASCENDING), 
            ('dataMonth', DESCENDING)
        ], background=True)
    ]

class StoreCumulativeSales(BaseModel):
    """店铺累计销售情况"""
    collection_name = "store_cumulative_sales"

    class Field:
        dataMonth = "dataMonth"  # 月份
        shopId = "shopId"  # 店铺id
        shopName = "shopName"  # 店铺名称
        platformId = "platformId"  # 平台id
        platform = "platform"  # 平台名称
        creditcode = "creditcode"  # 统一社会信用代码
        companyName = "companyName"  # 企业名称-最新
        shopSalesVolumeSum6 = "shopSalesVolumeSum6"  # 近6个月累计销量（万件）
        shopSalesAmountSum6 = "shopSalesAmountSum6"  # 近6个月累计销售额（万元）
        shopSalesVolumeSum12 = "shopSalesVolumeSum12"  # 近12个月累计销量（万件）
        shopSalesAmountSum12 = "shopSalesAmountSum12"  # 近12个月累计销售额（万元）
        shopSalesVolumeSumYoy = "shopSalesVolumeSumYoy"  # 年累计销量同比（%）
        shopSalesAmountSumYoy = "shopSalesAmountSumYoy"  # 年累计销售额同比（%）
        shopSalesVolumeSum = "shopSalesVolumeSum"  # 当年累计销量（万件）
        shopSalesAmountSum = "shopSalesAmountSum"  # 当年累计销售额（万元）

    # 定义索引
    INDEXES = [
        IndexModel([
            ('shopId', ASCENDING), 
            ('platformId', ASCENDING), 
            ('dataMonth', DESCENDING)
        ], background=True)
    ]

class EcommerceStoreReviews(BaseModel):
    """店铺评价信息"""
    collection_name = "ecommerce_store_reviews"

    class Field:
        dataMonth = "dataMonth"  # 月份
        platformId = "platformId"  # 平台ID
        platform = "platform"  # 平台名称
        shopId = "shopId"  # 店铺ID
        shopName = "shopName"  # 店铺名称
        creditCode = "creditCode"  # 统一社会信用代码
        companyName = "companyName"  # 企业名称-最新
        shopProvince = "shopProvince"  # 店铺所在省份
        shopCity = "shopCity"  # 店铺所在城市
        shopCounty = "shopCounty"  # 店铺所在区县
        shopAreaCode = "shopAreaCode"  # 店铺所在地区代码
        shopCompScore = "shopCompScore"  # 综合评分
        itemdescScore = "itemdescScore"  # 评分-描述相符
        serviceScore = "serviceScore"  # 评分-服务态度
        deliveryScore = "deliveryScore"  # 评分-物流服务
        itemdescRank = "itemdescRank"  # 与同行业相比排名-描述相符
        serviceRank = "serviceRank"  # 与同行业相比排名-服务态度
        deliveryRank = "deliveryRank"  # 与同行业相比排名-物流服务

    # 定义索引
    INDEXES = [
        IndexModel([
            ('shopId', ASCENDING), 
            ('platformId', ASCENDING), 
            ('dataMonth', DESCENDING)
        ], background=True)
    ]

class StoreTop50Items(BaseModel):
    """店铺TOP50热销商品"""
    collection_name = "store_top50_items"

    class Field:
        dataMonth = "dataMonth"  # 月份
        platformId = "platformId"  # 平台ID
        platform = "platform"  # 平台名称
        shopId = "shopId"  # 店铺ID
        shopName = "shopName"  # 店铺名称
        creditCode = "creditCode"  # 统一社会信用代码
        companyName = "companyName"  # 企业名称
        shopProvince = "shopProvince"  # 店铺所在省份
        shopCity = "shopCity"  # 店铺所在城市
        shopCounty = "shopCounty"  # 店铺所在区县
        shopAreaCode = "shopAreaCode"  # 店铺所在地区代码
        zmxyCinfoList = "zmxyCinfoList"  # 热销商品信息

    # 定义索引
    INDEXES = [
        IndexModel([
            ('shopId', ASCENDING), 
            ('platformId', ASCENDING), 
            ('dataMonth', DESCENDING)
        ], background=True)
    ]

class StoreSalesBrand(BaseModel):
    """店铺销售品牌信息"""
    collection_name = "store_sales_brand"

    class Field:
        dataMonth = "dataMonth"  # 月份
        platformId = "platformId"  # 平台ID
        platform = "platform"  # 平台名称
        shopId = "shopId"  # 店铺ID
        shopName = "shopName"  # 店铺名称
        creditCode = "creditCode"  # 统一社会信用代码
        companyName = "companyName"  # 企业名称
        shopProvince = "shopProvince"  # 店铺所在省份
        shopCity = "shopCity"  # 店铺所在城市
        shopCounty = "shopCounty"  # 店铺所在区县
        shopAreaCode = "shopAreaCode"  # 店铺所在地区代码
        brandSalesList = "brandSalesList"  # 店铺品牌维度

    # 定义索引
    INDEXES = [
        IndexModel([
            ('shopId', ASCENDING), 
            ('platformId', ASCENDING), 
            ('dataMonth', DESCENDING)
        ], background=True)
    ]
