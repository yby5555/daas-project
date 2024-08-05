from pymongo import IndexModel

from .base import Base

class Backup(Base):
    """
    临时备份数据
    """
    COL_NAME = 'backup'
    KEY = 'key'
    VALUE = 'value'

    INDEXES = [
            IndexModel(Base.CREATE_TIME, expireAfterSeconds=60*60*24*7, background=True),
            IndexModel(KEY, unique=False, sparse=False, background=True),
            ]

    @classmethod
    def create_indexes(cls):
        cls.p_col.create_indexes(indexes=cls.INDEXES)
