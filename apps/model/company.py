from pymongo import IndexModel

from .base import Base

class Company(Base):
    """
    企业模型
    """
    COL_NAME = 'company'
    NAME = 'name'
    ADMIN_ID = 'admin_id'
    PRODUCTS = 'products'
    STATUS = 'status'
    ACCOUNT_COUNT = 'account_count'
    LOGO = 'logo'
    SECRET_ID = 'secret_id'
    SECRET_KEY = 'secret_key'
    DEFAULT_ROLE_ID = 'default_role_id'                 #向PAAS注册用
    DEFAULT_DEPARTMENT_ID = 'default_department_id'     #向PAAS注册用
    DEFAULT_PRODUCTS = 'default_products'               #向PAAS注册用

    class Status(object):
        NORMAL = 'normal'
        FORBIDDEN = 'forbidden'


    INDEXES = [
        IndexModel(STATUS, unique=False, sparse=False, background=True),
        IndexModel(NAME, unique=False, sparse=False, background=True)
    ]

    @classmethod
    def create_index(cls):
        cls.p_col.create_indexes(indexes=cls.INDEXES)
