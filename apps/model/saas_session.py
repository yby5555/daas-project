from pymongo import IndexModel

from .base import Base

class SaasSession(Base):
    """
    Saas会话数据
    """
    COL_NAME = 'saas_session'
    COMPANY_USER_ID = 'company_user_id'
    SAAS_SESSION = 'saas_session'

    INDEXES = [
            IndexModel(Base.UPDATE_TIME, expireAfterSeconds=60*60*24, background=True),
            ]

    @classmethod
    def create_indexes(cls):
        cls.p_col.create_indexes(indexes=cls.INDEXES)
