"""注册逻辑"""
from datetime import datetime
import string
from random import sample

from .company import logic_create_company

from .role import logic_create_default_roles
from .individual_user import logic_create_indi_user
from .company_user import logic_create_company_user
from ..model.company import Company
from ..model.company_user import CompanyUser
from ..model.individual_user import IndividualUser
from ..model.organization import Organization
from ..model.role import Role

def logic_register_company(
        name, phone, password, company_id, secret_id, secret_key, 
        admin_id, admin_secret_id, admin_secret_key, admin_name):
    """注册企业"""

    # 判断存不存在
    if Company.p_col.find_one({Company.NAME: name}):
        return False, None, None
    if Company.p_col.find_one({Company.ID: company_id}):
        return False, None, None

    # 创建公司
    company_id = logic_create_company(company_id, name, admin_id, secret_id, secret_key)
    if not company_id:
        return False, None, None

    # 初始化组织架构
    org_data = Organization.gen_default_organization(company_id)
    Organization.p_col.insert_one(org_data)
    # 创建默认角色

    super_role_id, _ = logic_create_default_roles(company_id)

    # 创建用户账号
    indi_user = IndividualUser.p_col.find_one({IndividualUser.PHONE: phone})
    if not indi_user:
        ok, indi_user_id = logic_create_indi_user(phone, admin_name, password)
        if not ok:
            return False, indi_user_id, None
    else:
        indi_user_id = indi_user[IndividualUser.ID]

    # 创建员工账号
    ok, user_id = logic_create_company_user(
            company_id, indi_user_id, super_role_id, admin_name, phone,
            admin_id, None, admin_secret_id, admin_secret_key, list())
    if not ok:
        return False, None, None

    # 设置企业主账号
    Company.p_col.update_one(
            {Company.ID: company_id},
            {
                '$set': {
                    Company.ADMIN_ID: user_id,
                    Company.UPDATE_TIME: datetime.utcnow(),
                    }
                }
            )

    return True, company_id, user_id

def refresh_company_user(data, company_id):
    """更新云平台已有用户数据"""

    # 获取普通角色
    normal_role = Role.s_col.find_one(
            {Role.COMPANY_ID: company_id, Role.TYPE: Role.Type.NORMAL}
            )
    if not normal_role:
        print('error role')
        return

    for i in data:
        company_user_id = i['company_user_id']
        if CompanyUser.p_col.find_one(company_user_id, [CompanyUser.ID]):
            continue

        # 判断有没有indi user
        phone = i['phone']
        name = i['name']
        indi_user = IndividualUser.p_col.find_one({IndividualUser.PHONE: phone})
        if not indi_user:
            password = ''.join(
                    sample(string.ascii_uppercase + string.digits, 32))
            ok, indi_user_id = logic_create_indi_user(phone, name, password)
            if not ok:
                print('error indi', company_user_id)
                continue
            
        else:
            indi_user_id = indi_user[IndividualUser.ID]

        # 创建员工账号
        ok, _ = logic_create_company_user(
                company_id, indi_user_id, normal_role[Role.ID], name, phone,
                company_user_id, None, i['_id'], i['sign_key'], list())
        if not ok:
                print('error com_user', company_user_id)
                continue
