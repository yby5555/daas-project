from apps.model.base import Base


class RankList(Base):
    """
    _id = StringField()
    rankingListName = StringField()  # 榜单名称
    rankingListType = StringField()  # 榜单类型
    rankingListYear = StringField()  # 榜单年份
    rankingListLevel = StringField()  # 榜单级别
    rankingListInstitution = StringField()  # 发布单位
    rankingListCompanyName = StringField()  # 上榜公司名
    rank = IntegerField()  # 榜单排名
    name = StringField()  # 企业名称
    nameId = StringField()  # 企业id
    socialCreditCode = StringField()  # 统一社会信用代码
    regNumber = StringField()  # 注册号
    """
    COL_NAME = 'rank_list'

    class Field:
        _id = '_id'
        rankingListName = 'rankingListName'  # 榜单名称
        rankingListType = 'rankingListType'  # 榜单类型
        rankingListYear = 'rankingListYear'  # 榜单年份
        rankingListLevel = 'rankingListLevel'  # 榜单级别
        rankingListInstitution = 'rankingListInstitution'  # 发布单位
        rankingListCompanyName = 'rankingListCompanyName'  # 上榜公司名
        rank = 'rank'  # 榜单排名
        name = 'name'  # 企业名称
        nameId = 'nameId'  # 企业id
        socialCreditCode = 'socialCreditCode'  # 统一社会信用代码
        regNumber = 'regNumber'  # 注册号
