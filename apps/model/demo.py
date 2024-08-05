from pymongo import IndexModel, ASCENDING

from .base import Base

class Demo(Base):
    """
    demo模型
    """

    COL_NAME = 'demo'
    DESC = 'desc'
    KEY = 'key'
    STATUS = 'status'

    class Status(object):
        ACTIVE = 'active'
        INACTIVE = 'inactive'

    INDEXES = [
        IndexModel(KEY, unique=True, sparse=False, background=True),
        IndexModel(
            [(KEY, ASCENDING), (DESC, ASCENDING)],
            unique=True, sparse=False, background=True
        )
    ]
    @classmethod
    def create_indexes(cls):
        cls.p_col.create_indexes(indexes=cls.INDEXES)
