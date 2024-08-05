from pymongo import IndexModel

from .base import Base

class ZhongdianDepartment(Base):
    """
    中电推送部门模型
    """
    COL_NAME = 'zhongdian_department'
    DEPARTMENT_DATA = 'department_data'
    IS_UPDATE = 'is_update'


    INDEXES = [
        IndexModel(Base.UPDATE_TIME, unique=False, sparse=False, background=True),
    ]

    @classmethod
    def create_indexes(cls):
        cls.p_col.create_indexes(indexes=cls.INDEXES)
