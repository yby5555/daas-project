"""
员工相关接口
"""
from flask import g, request

from . import api
from ..extensions.flask import jsonify
from ..logic.permission import login_check, permission_auth
from ..logic.company_user import logic_get_under_company_users
from ..model.company import Company
from ..model.company_user import CompanyUser
from ..model.department import Department
from ..model.organization import Organization
from ..model.role import Role
from ..utils.time_helper import datetime2timestamp

@api.route('/company-user/base-info', methods=['GET'])
@login_check
def get_company_user_base_info():

    """
    ## 获取用户基本信息

        GET '/api/company-user/base-info'

    Params:

    Returns:
    * `name`            (str)
    * `company_user_id` (str)
    * `company_id`      (str)

    ---
    """
    company_user = CompanyUser.s_col.find_one(
        {CompanyUser.ID: g.company_user_id}
    )
    if not company_user:
        return jsonify(stat=0, msg='员工有误'), 400
    return jsonify(
            name=company_user[CompanyUser.NAME], 
            company_user_id=company_user[CompanyUser.ID],
            company_id=company_user[CompanyUser.COMPANY_ID]
            ), 200


@api.route('/company-users', methods=['GET'])
@login_check
def get_company_users():
    """
    ## 获取企业用户

        GET '/api/company-users'

    Params:
    * `start` (int)
    * `end` (int)
    * `keyword` (str) *optional*
    * `status`  (str) *optional*
    * `department_id` (str) *optional*

    Returns:
    * `total` (int)
    * `company_users` (list of dict)
        * `_id` (str)
        * `phone` (str)
        * `name` (str)
        * `email` (str)
        * `last_login_time` *optional* (timestamp) - 最后登录时间
        * `role` (dict)
            * `_id` (str)
            * `name` (str)
        * `department` (list of dict)
            * `_id` (str)
            * `name` (str)
        * `superiors` (list of dict) *optional*
            * `_id` (str)
            * `name` (str)
        * `status` (int)
            * `0` - normal
            * `1` - forbidden
        * `is_admin` (int) - 是否是主帐号
            * `1` - 是
            * `0` - 不是

    ---
    """
    start = request.args.get('start', 0, type=int)
    end = request.args.get('end', 20, type=int)
    keyword = request.args.get('keyword', '').strip()
    status = request.args.get('status', '').strip()
    department_id = request.args.get('department_id')
    role_ids = request.args.get('role_ids', '')
    role_ids = [_.strip() for _ in role_ids.split(',') if _.strip()]

    if not (0 <= start < end):
        return jsonify(stat=0, msg='页码错误'), 400
    if status:
        if status not in [CompanyUser.Status.NORMAL, CompanyUser.Status.FORBIDDEN]:
            return jsonify(stat=0, msg='状态错误'), 400


    projection = [
        CompanyUser.NAME,
        CompanyUser.ROLE_ID,
        CompanyUser.DEPARTMENT_IDS,
        CompanyUser.STATUS,
        CompanyUser.INDI_USER_ID,
        CompanyUser.PHONE,
        CompanyUser.LAST_ENTER_TIME,
    ]
    company_user = CompanyUser.s_col.find_one(
        {CompanyUser.ID: g.company_user_id}
    )
    total, company_users = logic_get_under_company_users(
        company_user, start=start, end=end, projection=projection, keyword=keyword, department_id=department_id,
        role_ids=role_ids,status=status)

    superior_id_dict = Organization.get_company_superior_user_id_dict(g.company_id)

    role_ids = []
    department_ids = set()
    superior_ids = set()
    company_user_ids = list()
    for company_user in company_users:
        role_ids.append(company_user[CompanyUser.ROLE_ID])
        if CompanyUser.DEPARTMENT_IDS in company_user:
            if company_user.get(CompanyUser.DEPARTMENT_IDS):
                department_ids.update(company_user[CompanyUser.DEPARTMENT_IDS])
        superior_ids.update(
            superior_id_dict.get(company_user[CompanyUser.ID], list())
        )
        company_user_ids.append(company_user[CompanyUser.ID])

    department_ids = list(department_ids)
    superior_ids = list(superior_ids)

    # Get roles
    roles = list(Role.s_col.find({Role.ID: {'$in': role_ids}}, [Role.NAME]))
    roles_dict = {_[Role.ID]: _ for _ in roles}

    # Get departments
    departments = list(Department.s_col.find({Department.ID: {'$in': department_ids}}, [Department.NAME]))
    departments_dict = {_[Department.ID]: _ for _ in departments}

    # Get superiors
    superiors = list(CompanyUser.s_col.find({CompanyUser.ID: {'$in': superior_ids}}, [CompanyUser.NAME]))
    superiors_dict = {_[CompanyUser.ID]: _ for _ in superiors}

    company = Company.s_col.find_one({Company.ID: g.company_id}, [Company.ADMIN_ID])

    if company is None:
        return jsonify(stat=0, msg='找不到公司'), 400

    admin_id = company[Company.ADMIN_ID]
    for company_user in company_users:
        is_admin = 0
        if admin_id == company_user[CompanyUser.ID]:
            is_admin = 1
        company_user['is_admin'] = is_admin
        if CompanyUser.LAST_ENTER_TIME in company_user:
            company_user['last_login_time'] = datetime2timestamp(
                    company_user[CompanyUser.LAST_ENTER_TIME]
                    )
        r_id = company_user.pop(CompanyUser.ROLE_ID)
        if r_id in roles_dict:
            company_user['role'] = roles_dict[r_id]
        d_ids = company_user.pop(CompanyUser.DEPARTMENT_IDS, [])
        if d_ids:
            for d_id in d_ids:
                if d_id in departments_dict:
                    company_user.setdefault('department', []) \
                        .append(departments_dict[d_id])

        for superior_id in superior_ids:
            if superior_id in superiors_dict:
                if 'superiors' not in company_user:
                    company_user['superiors'] = list()
                company_user['superiors'].append(superiors_dict[superior_id])

    return jsonify(
        stat=1,
        total=total,
        company_users=company_users,
    ), 200
