from apps.model.base import Base


class TechnicalPath(Base):
    """
        _id = StringField()
        nameId = StringField()
        # 技术路径
        year = IntegerField()
        patentTechCategory = ListField(DictField({  # 专利类别统计
            'name': StringField(),  # 专利类别名，subclass.name
            'count': IntegerField(),  # 数量
        }))
    """
    COL_NAME = 'daas_technical_path'

    class Field:
        _id = '_id'
        nameId = 'nameId'  # 企业id
        year = 'year'  # 年份
        patentTechCategory = 'patentTechCategory'  # 技术路径列表
