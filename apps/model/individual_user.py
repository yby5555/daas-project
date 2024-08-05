from pymongo import IndexModel

from .base import Base

class IndividualUser(Base):
    """
    客户模型
    """

    COL_NAME = 'individual_user'
    NAME = 'name'
    PHONE = 'phone'
    GENDER = 'gender'
    SECRET_KEY = 'secret_key'
    AVATAR_URL = 'avatar_url'
    CREATE_TIME = 'create_time'
    UPDATE_TIME = 'update_time'

    class GenderType(object):
        UNKNOWN = 'unknown'
        MALE = 'male'
        FEMALE = 'female'

    INDEXES = [
            IndexModel(NAME, unique=False, sparse=False, background=True),
            IndexModel(PHONE, unique=True, sparse=False, background=True),
            ]

    @classmethod
    def create_index(cls):
        cls.p_col.create_indexes(indexes=cls.INDEXES)
