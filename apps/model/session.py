from pymongo import IndexModel, ASCENDING

from .base import Base

class Session(Base):
    """
    会话数据
    """
    COL_NAME = 'session'
    INDI_USER_ID = 'indi_user_id'
    COMPANY_ID = 'company_id'
    CHANNEL = 'channel'
    STATUS = 'status'
    CROWDED_TIME = 'crowded_time'
    PROJECT_IDS = 'project_ids'

    class Channel(object):
        IOS = 'ios'
        ANDROID = 'android'
        WEB = 'web' 
        EMBEDDED_WEB = 'embedded_web'
        WECHAT_APP = 'wechat_app' 

    class Status(object):
        EFFECTIVE = 'efficacy'
        INVALID = 'invalid'

    INDEXES = [
            IndexModel(Base.UPDATE_TIME, expireAfterSeconds=60*60*24*7, background=True),
            IndexModel(INDI_USER_ID, sparse=False, background=True),
            IndexModel(
                [(INDI_USER_ID, ASCENDING), (CHANNEL, ASCENDING)],
                unique=False, sparse=False, background=True
                )
            ]

    @classmethod
    def create_indexes(cls):
        cls.p_col.create_indexes(indexes=cls.INDEXES)
