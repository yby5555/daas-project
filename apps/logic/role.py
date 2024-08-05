"""角色逻辑"""
from datetime import datetime

from bson import ObjectId

from ..model.role import Role


def logic_create_default_roles(company_id):
    """
    :param company_id:
    :return super_admin_id:
    :return admin_id:
    :return normal_id:
    """
    now = datetime.utcnow()
    super_admin_id = Role.p_col.insert_one({
        Role.ID: str(ObjectId()),
        Role.COMPANY_ID: company_id,
        Role.NAME: '超级管理员',
        Role.TYPE: Role.Type.SUPER_ADMIN,
        Role.CREATE_TIME: now,
        Role.UPDATE_TIME: now,
        Role.STATUS: Role.Status.ACTIVE,
    }).inserted_id

    normal_id = Role.p_col.insert_one({
        Role.ID: str(ObjectId()),
        Role.COMPANY_ID: company_id,
        Role.NAME: '普通用户',
        Role.TYPE: Role.Type.NORMAL,
        Role.CREATE_TIME: now,
        Role.UPDATE_TIME: now,
        Role.STATUS: Role.Status.ACTIVE,
    }).inserted_id

    return super_admin_id, normal_id


def logic_get_role_by_id(role_id, company_id):
    if not role_id or not company_id:
        return None

    return Role.s_col.find_one(
        {
            Role.ID: role_id,
            Role.COMPANY_ID: company_id,
        }
    )
