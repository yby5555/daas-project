from pymongo.collection import Collection
from pymongo.read_preferences import ReadPreference

from apps.datasource.task_service_mongo import task_service_mongodb


class VeoBase:
    p_col: Collection
    s_col: Collection

    def __init_subclass__(cls):
        assert hasattr(cls, 'COL_NAME'), "必须包含 `COL_NAME` 用于声明表名"

        col_name = getattr(cls, 'COL_NAME')
        cls.p_col = Collection(
            task_service_mongodb, col_name, read_preference=ReadPreference.PRIMARY_PREFERRED
        )
        cls.s_col = Collection(
            task_service_mongodb, col_name, read_preference=ReadPreference.SECONDARY_PREFERRED
        )
