from apps.model.base import Base


class TechnicalPath(Base):
    """
        _id = StringField()
        nameId = StringField()
        # 技术路径
        year = IntegerField()
        techPathList = ListField(DictField({  # 技术路径列表
            'name': StringField(),  # 技术路径分类名，subclass.name
            'count': IntegerField(),  # 数量
        }))
    """
    COL_NAME = 'daas_technical_path'

    class Field:
        _id = '_id'
        nameId = 'nameId'  # 企业id
        year = 'year'  # 年份
        techPathList = 'techPathList'  # 技术路径列表
