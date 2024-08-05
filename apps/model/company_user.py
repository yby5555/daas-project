from pymongo import IndexModel, ASCENDING

from .base import Base

class CompanyUser(Base):
    """企业员工信息"""
    COL_NAME = 'company_user'

    INDI_USER_ID = 'indi_user_id'
    COMPANY_ID = 'company_id'
    ROLE_ID = 'role_id'
    STATUS = 'status'
    PINYIN = 'pinyin'
    NAME = 'name'
    DEPARTMENT_IDS = 'department_ids'
    SECRET_ID = 'secret_id'
    SECRET_KEY = 'secret_key'
    PHONE = 'phone'
    LAST_ENTER_TIME = 'last_enter_time'

    class Status(object):
        NORMAL = 'normal'
        FORBIDDEN = 'forbidden'

    INDEXES = [
        IndexModel(
            [(COMPANY_ID, ASCENDING), (PHONE, ASCENDING)], 
            unique=True, sparse=False, background=True
            ),
        IndexModel(COMPANY_ID, unique=False, sparse=False, background=True),
        IndexModel(STATUS, unique=False, sparse=False, background=True),
        IndexModel(PHONE, unique=False, sparse=False, background=True),
        IndexModel(PINYIN, unique=False, sparse=False, background=True),
    ]

    @classmethod
    def create_index(cls):
        cls.p_col.create_indexes(indexes=cls.INDEXES)

