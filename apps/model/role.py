from pymongo import IndexModel, ASCENDING

from .base import Base

class Role(Base):
    """
    角色模型
    """

    COL_NAME = 'role'
    COMPANY_ID = 'company_id'
    NAME = 'name'
    TYPE = 'type'
    DESC = 'desc'
    STATUS = 'status'
    OPERATION_PERMISSIONS = 'operation_permissions'

    class Type(object):
        SUPER_ADMIN = 'super_admin'
        NORMAL = 'normal'
        CUSTOMIZED = 'customized'

    class Status(object):
        ACTIVE = 'active'
        INACTIVE = 'inactive'

    INDEXES = [
        IndexModel(COMPANY_ID, unique=False, sparse=False, background=True),
        IndexModel(
            [(COMPANY_ID, ASCENDING), (NAME, ASCENDING)],
            unique=True, sparse=False, background=True
        )
    ]
    @classmethod
    def create_indexes(cls):
        cls.p_col.create_indexes(indexes=cls.INDEXES)
