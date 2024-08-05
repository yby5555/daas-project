import string
from random import sample

from pymongo import IndexModel

from .base import Base

class Connector(Base):
    """
    连接器
    """
    COL_NAME = 'connector'
    SECRET_KEY = 'secret_key'
    COMPANY_USER_ID = 'company_user_id'
    COMPANY_ID = 'company_id'
    STATUS = 'status'
    NAME = 'name'
    DESCRIBE = 'describe'
    TYPE = 'type'

    class Type(object):
        API= 'api'

    class Status(object):
        ACTIVE = 'active'
        INACTIVE = 'inactive'

    INDEXES = [
        IndexModel(COMPANY_ID, unique=False, sparse=False, background=True),
        IndexModel(COMPANY_USER_ID, unique=False, sparse=False, background=True),
    ]

    @classmethod
    def create_index(cls):
        cls.p_col.create_indexes(indexes=cls.INDEXES)

    @classmethod
    def gen_key(cls):
        return ''.join(
            sample(string.ascii_uppercase + string.digits, 32)
        )
