from pymongo.collection import Collection
from pymongo.read_preferences import ReadPreference

from apps.datasource.mongo import mongodb, static_mongodb, kh_spider_mongodb


class _Metaclass(type):
    def __init__(cls, name, bases, attrs):
        col_name = attrs.get('COL_NAME')
        if col_name:
            cls.p_col = Collection(
                    mongodb, col_name, read_preference=ReadPreference.PRIMARY_PREFERRED
                    )
            cls.s_col = Collection(
                    mongodb, col_name, read_preference=ReadPreference.SECONDARY_PREFERRED
                    )

        super(_Metaclass, cls).__init__(name,bases,attrs)


class Base(object, metaclass=_Metaclass):
    """基础模型"""
    COL_NAME = None
    ID = '_id'
    CREATE_TIME = 'create_time'
    UPDATE_TIME = 'update_time'


class StaticBase:
    """静态文件mongo模型类"""
    p_col: Collection  # 主库集合
    s_col: Collection  # 从库集合

    def __init_subclass__(cls):
        # 必须要有Field
        assert hasattr(cls, 'COL_NAME'), "必须包含`COL_NAME`用以声明表名"

        col_name = getattr(cls, 'COL_NAME')

        # 创建主从集合
        cls.p_col = Collection(
            static_mongodb, col_name, read_preference=ReadPreference.PRIMARY_PREFERRED
        )
        cls.s_col = Collection(
            static_mongodb, col_name, read_preference=ReadPreference.SECONDARY_PREFERRED
        )


class KuanghuInnerBase:
    """旷湖爬虫mongo模型类"""
    p_col: Collection  # 主库集合
    s_col: Collection  # 从库集合

    def __init_subclass__(cls):
        # 必须要有Field
        assert hasattr(cls, 'COL_NAME'), "必须包含`COL_NAME`用以声明表名"

        col_name = getattr(cls, 'COL_NAME')

        # 创建主从集合
        cls.p_col = Collection(
            kh_spider_mongodb, col_name, read_preference=ReadPreference.PRIMARY_PREFERRED
        )
        cls.s_col = Collection(
            kh_spider_mongodb, col_name, read_preference=ReadPreference.SECONDARY_PREFERRED
        )
