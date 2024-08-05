"""企业员工逻辑"""
import string
import re

from datetime import datetime

from ..logic.organization import logic_update_user_superiors
from ..model.company import Company
from ..model.company_user import CompanyUser
from ..model.organization import Organization
from ..utils.common import get_chinese_name_pinyin, sort_by_pinyin


def logic_get_under_company_users(
        company_user, start=None, end=None, projection=None, keyword=None,
        department_id=None, role_ids=None, status=None
):
    """
    获取用户可见的员工数据
    """
    company_id = company_user[CompanyUser.COMPANY_ID]

    query = {CompanyUser.COMPANY_ID: company_id}
    if status:
        query[CompanyUser.STATUS] = status
    if role_ids:
        query[CompanyUser.ROLE_ID] = {'$in': role_ids}
    if department_id:
        sub_department_ids = Organization.get_department_subordinate_ids(company_id, [department_id])
        sub_department_ids.append(department_id)
        query[CompanyUser.DEPARTMENT_IDS] = {'$in': sub_department_ids}

    if keyword:
        pattern = '.*%s.*' % re.escape(keyword)
        query['$and'] = [{'$or': [
            #{CompanyUser.PHONE: {'$regex': pattern, '$options': 'si'}},
            {CompanyUser.NAME: {'$regex': pattern, '$options': 'si'}},
            {CompanyUser.PINYIN: {'$elemMatch': {'$regex': '^%s.*' % keyword, '$options': 'si'}}}
        ]}]

    company_users = list(CompanyUser.s_col.find(
        query,
        projection
    ))
    total = len(company_users)
    company_users = sort_by_pinyin(company_users, lambda x: x['name'])

    return_company_users = []
    if end is None or end > total:
        end = total
    if start is None:
        start = 0
    for i in range(start, end):
        return_company_users.append(company_users[i])

    return total, return_company_users


def logic_create_company_user(company_id, indi_user_id, role_id, name, phone,
                              company_user_id, superior_ids, 
                              secret_id, secret_key, department_ids):
    """
    创建企业员工
    :param company_id:
    :param phone:
    :param name:
    :param role_id:
    :return ok:
        True: 成功
        False: 失败
    :return company_id/err_msg:
    """

    company_user = CompanyUser.p_col.find_one(
        {CompanyUser.INDI_USER_ID: indi_user_id, CompanyUser.COMPANY_ID: company_id},
        []
    )

    if company_user:
        return False, '企业员工已存在'

    # 防止生成的拼音数据过多
    gen_pinyin_name = str(name)
    if len(gen_pinyin_name) > 10:
        filter_digist = str.maketrans('', '', string.digits)
        if len(str(name).translate(filter_digist)) > 0:
            gen_pinyin_name = str(name).translate(filter_digist)
            gen_pinyin_name = gen_pinyin_name[:10]

    # 更新员工数据
    set_data = {
        CompanyUser.STATUS: CompanyUser.Status.NORMAL,
        CompanyUser.INDI_USER_ID: indi_user_id,
        CompanyUser.UPDATE_TIME: datetime.utcnow(),
        CompanyUser.CREATE_TIME: datetime.utcnow(),
        CompanyUser.ROLE_ID: role_id,
        CompanyUser.PINYIN: get_chinese_name_pinyin(gen_pinyin_name),
        CompanyUser.NAME: name,
        CompanyUser.ID: company_user_id,
        CompanyUser.COMPANY_ID: company_id,
        CompanyUser.SECRET_ID: secret_id,
        CompanyUser.SECRET_KEY: secret_key,
        CompanyUser.PHONE: phone,
        CompanyUser.DEPARTMENT_IDS: department_ids,
        }

    try:
        CompanyUser.p_col.insert_one(set_data)
        # 更新员工数量
        Company.p_col.update_one(
            {Company.ID: company_id},
            {
                '$inc': {
                    Company.ACCOUNT_COUNT: 1
                }
            }
        )
    except Exception as e:
        return False, str(e)

    try:
        err_code = logic_update_user_superiors(
                company_id, company_user_id, superior_ids, delete_user=False
        )
        if err_code != 0:
            return False, '更新user_tree失败'
    except:
        return False, '更新user_tree异常'

    return True, company_user_id


def logic_get_all_company_user(company_id, department_ids: list = None, fields: list = None):
    """
    获取企业员工或部门用户
    """
    query = {
        CompanyUser.COMPANY_ID: company_id,
        CompanyUser.STATUS: CompanyUser.Status.NORMAL
    }

    if isinstance(department_ids, list):
        if len(department_ids) > 0:
            query.update({CompanyUser.DEPARTMENT_IDS: {'$in': department_ids}})
        else:
            query.update({CompanyUser.DEPARTMENT_IDS: department_ids})

    company_users = list(CompanyUser.s_col.find(
        query,
        fields
    ))

    return company_users


def logic_fill_tree_with_user(parent_tree_id, tree, dept_users_dict, tree_name):
    """
    把用户填充到树里面
    :param parent_tree_id: 父节点id
    :param tree:
    :param dept_users_dict:
    :param tree_name:
    :return tree:
    """
    for item in tree:
        _id = item['_id']
        sub_tree = item[tree_name]
        # 优先填充子树
        sub_tree = logic_fill_tree_with_user(_id, sub_tree, dept_users_dict, tree_name)
        item[tree_name] = sub_tree

    # 填充本级的用户
    for user in dept_users_dict.get(parent_tree_id, []):
        tree.insert(0, {
            '_id': user['_id'],
            'name': user[CompanyUser.NAME],
            'type': 'user'
        })

    return tree


def logic_get_company_user_by_id(company_user_id, company_id):
    if not company_user_id:
        return None

    return CompanyUser.s_col.find_one(
        {
            CompanyUser.ID: company_user_id,
            CompanyUser.COMPANY_ID: company_id,
        }
    )
