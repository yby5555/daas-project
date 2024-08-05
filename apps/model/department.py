from pymongo import ASCENDING, IndexModel

from .base import Base

class Department(Base):
    """
    部门模型
    """
    COL_NAME = 'department'
    COMPANY_ID = 'company_id'
    NAME = 'name'
    HEADER_IDS = 'header_ids'
    SUPERIOR_ID = 'superior_id'
    LEVEL = 'level'

    INDEXES = [
        IndexModel(COMPANY_ID, unique=False, sparse=False, background=True),
        IndexModel(
            [(COMPANY_ID, ASCENDING), (NAME, ASCENDING)], 
            unique=False, sparse=False, background=True
        )
    ]

    @classmethod
    def create_indexes(cls):
        cls.p_col.create_indexes(indexes=cls.INDEXES)
