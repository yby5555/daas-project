"""
个人账号相关接口
"""
from flask import g
from ..logic.permission import user_check
from ..extensions.flask import jsonify
from . import api
from ..model.company import Company
from ..model.company_user import CompanyUser
from ..model.individual_user import IndividualUser
from ..model.role import Role

@api.route('/individual-user/info', methods=['GET'])
@user_check
def get_individual_user_info():
    """
    ## 获取个人账号信息

        GET '/api/individual-user/info'

    Params:
    * `None`

    Returns:
    * `_id`
    * `avatar_url` (str) *optional* - 头像的路径
    * `name` (str)
    * `gender` (str) - 性别
    * `phone` (str)
    * `create_time` (timestamp)
    * `companies` (list of dict) - 公司列表
        * `_id` (str)
        * `is_main_account` (bool) - 是否主帐号
        * `logo_url` (str) - 公司logo
        * `company_name` (str) - 公司名称
        * `company_user_name` (str) - 在公司中的名称
        * `role_name` (str) - 在该公司的角色名称
        * `status` (str) - 企业状态
            * `normal` - 正常
            * `forbidden` - 被禁用
    ---
    """
    indi_user = IndividualUser.s_col.find_one(g.indi_user_id)
    if not indi_user:
        return jsonify(stat=1, msg='账号id异常'), 200
    phone = indi_user[IndividualUser.PHONE]
    result = {
        '_id': indi_user[IndividualUser.ID],
        'name': indi_user[IndividualUser.NAME],
        'gender': indi_user[IndividualUser.GENDER],
        'phone': phone[:3] + '****' + phone[-4:],
        'create_time': indi_user[IndividualUser.CREATE_TIME],
        }
    avatar_url = indi_user.get(IndividualUser.AVATAR_URL)
    if avatar_url:
        result['avatar_url'] = avatar_url

    company_users = list(CompanyUser.s_col.find({
        CompanyUser.INDI_USER_ID: indi_user[IndividualUser.ID],
        CompanyUser.STATUS: {'$ne': CompanyUser.Status.FORBIDDEN}}))

    # 填充角色信息
    role_ids = []
    for _ in company_users:
        if CompanyUser.ROLE_ID in _:
            role_ids.append(_[CompanyUser.ROLE_ID])
    role_name_dict = dict()
    for role in Role.s_col.find({Role.ID: {'$in': role_ids}}):
        role_name_dict[role[Role.ID]] = role[Role.NAME]

    # 填充公司信息
    company_dict = dict()
    company_ids = [_[CompanyUser.COMPANY_ID] for _ in company_users]
    company_list = list(
            Company.s_col.find({Company.ID: {'$in': company_ids}})
    )
    for company in company_list:
        company_dict[company[Company.ID]] = company

    companies = list()

    for company_user in company_users:
        if company_user[CompanyUser.COMPANY_ID] not in company_dict:
            continue
        company = company_dict[company_user[CompanyUser.COMPANY_ID]]
        company_obj = {
            '_id': company[Company.ID],
            'company_name': company[Company.NAME],
            'logo_url': company.get(Company.LOGO),
            'role_name': role_name_dict.get(company_user.get(CompanyUser.ROLE_ID), u'未知'),
            'company_user_name': company_user[CompanyUser.NAME],
            'status': company[Company.STATUS],
            'is_main_account':
                company[Company.ADMIN_ID] == company_user[CompanyUser.ID],
        }
        companies.append(company_obj)
    result['companies'] = companies

    return jsonify(stat=1, **result), 200
