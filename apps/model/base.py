from pymongo.collection import Collection
from pymongo.read_preferences import ReadPreference

from ..datasource.mongo import mongodb

from ..datasource.mongo import mongodb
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
