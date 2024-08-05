"""组织架构逻辑"""
from copy import deepcopy
from datetime import datetime
from queue import Queue

from ..model.organization import Organization

def logic_generate_user_subordinate_dict_by_superior_dict(
        user_superior_dict):
    """

    :param user_superior_dict:
    :return:
    """
    # 计算每个用户的入度(如果是别人的主管，则入度+1)
    in_dict = dict()
    for user_id in user_superior_dict:
        for superior_id in user_superior_dict[user_id]:
            in_dict.setdefault(superior_id, 0)
            in_dict[superior_id] += 1

    # 从底到顶计算每个用户的下属
    queue = Queue()
    for user_id in user_superior_dict:
        if in_dict.get(user_id, 0) == 0:
            queue.put(user_id)

    user_subordinate_ids_dict = dict()
    visited_set = set()
    # topo sort
    while not queue.empty():
        u_id = queue.get()
        if u_id in visited_set:
            return 1, None
        visited_set.add(u_id)
        user_subordinate_ids_dict.setdefault(u_id, set())
        for superior_id in user_superior_dict.get(u_id, list()):
            in_dict[superior_id] -= 1
            user_subordinate_ids_dict.setdefault(superior_id, set())
            user_subordinate_ids_dict[superior_id].add(u_id)
            user_subordinate_ids_dict[superior_id].update(
                user_subordinate_ids_dict.get(u_id, set())
            )
            if not in_dict[superior_id]:
                queue.put(superior_id)

    if len(visited_set) != len(user_superior_dict.keys()):
        return 1, None

    update_superiors_dict = dict()
    for user_id in user_subordinate_ids_dict:
        update_superiors_dict[user_id] = list(
            user_subordinate_ids_dict[user_id]
        )

    return 0, update_superiors_dict

def logic_generate_organization_user_dict_when_create_user(
        origin_user_hash_dict, user_ids):
    """
    往组织架构里面创建用户，返回一个user_hash_dict
    出于数据一致性考虑，这个函数不会帮你更新mongo，只会告诉你应该更新的user_hash_dict
    :param origin_user_hash_dict:
    :param user_ids:
    :return:
    """
    user_hash_dict = deepcopy(origin_user_hash_dict)
    max_index = 0
    for user_id in user_hash_dict:
        max_index = max(max_index, int(user_hash_dict[user_id], 16))

    for user_id in user_ids:
        if user_id in user_hash_dict:
            continue
        user_hash_dict[user_id] = hex(max_index+1)[2:]
        max_index += 1

    return user_hash_dict

def logic_generate_organization_department_dict_when_create_department(
        origin_department_hash_dict, department_ids):
    """
    往组织架构里面创建部门，返回一个department_hash_dict
    出于数据一致性考虑，这个函数不会帮你更新mongo，只会告诉你应该更新的department_hash_dict
    :param origin_department_hash_dict:
    :param department_ids:
    :return:
    """
    department_hash_dict = deepcopy(origin_department_hash_dict)
    max_index = 0
    for department_id in department_hash_dict:
        max_index = max(max_index, int(department_hash_dict[department_id], 16))

    for department_id in department_ids:
        if department_id in department_hash_dict:
            continue
        department_hash_dict[department_id] = hex(max_index+1)[2:]
        max_index += 1

    return department_hash_dict


def logic_add_dept_to_org(company_id, new_dept_id, superior_id):
    """
    添加部门到组织架构中
    :return result:
        err_code:
            1: 组织架构不存在
            2: 部门已存在
            3: 更新锁冲突
        msg:
    """
    result = {
        'err_code': 0,
        'msg': '操作成功'
    }
    if not superior_id:
        superior_id = ''
    organization = Organization.p_col.find_one(
            company_id,
            [
                Organization.DEPARTMENT_VERSION,
                Organization.DEPARTMENT_SUPERIOR,
                Organization.DEPARTMENT_SUBORDINATE,
                Organization.DEPARTMENT_HASH_DICT,
                ]

            )
    if not organization:
        result['err_code'] = 1
        result['msg'] = '组织架构不存在'
        return result

    department_organization_version = organization[Organization.DEPARTMENT_VERSION]
    department_superior_dict = organization[Organization.DEPARTMENT_SUPERIOR]
    department_subordinate_dict = organization[Organization.DEPARTMENT_SUBORDINATE]
    if new_dept_id in organization[Organization.DEPARTMENT_HASH_DICT]:
        result['err_code'] = 2
        result['msg'] = '部门已存在'
        return result

    # 如果有部门没有在组织架构的映射中，先创建他的映射
    department_hash_dict = \
        logic_generate_organization_department_dict_when_create_department(
            organization[Organization.DEPARTMENT_HASH_DICT],
            [superior_id, new_dept_id]
        )

    new_department_id = department_hash_dict[new_dept_id]
    superior_id = department_hash_dict[superior_id]
    department_superior_dict[new_department_id] = superior_id
    department_subordinate_dict[new_department_id] = list()

    # 更改所有上级部门，将他们的子部门加上这个部门
    department_subordinate_dict[new_department_id] = list()
    if not department_subordinate_dict.get(superior_id):
        department_subordinate_dict[superior_id] = list()
    if superior_id != Organization.ROOT_DEPARTMENT:
        department_subordinate_dict[superior_id].append(new_department_id)
    for department_id in department_subordinate_dict:
        if superior_id not in department_subordinate_dict[department_id]:
            continue
        department_subordinate_dict[department_id].append(new_department_id)

    update_result = Organization.p_col.update_one(
            {
                Organization.ID: company_id,
                Organization.DEPARTMENT_VERSION: department_organization_version,
                },
            {
                '$set': {
                    Organization.DEPARTMENT_SUPERIOR: department_superior_dict,
                    Organization.DEPARTMENT_SUBORDINATE: department_subordinate_dict,
                    Organization.DEPARTMENT_HASH_DICT: department_hash_dict,
                    Organization.UPDATE_TIME: datetime.utcnow(),
                    }
                }
            )
    if update_result.modified_count != 1:
        result['err_code'] = 3
        result['msg'] = '更新锁冲突'
        return result

    return result


def logic_update_user_superiors(
        company_id, change_user_id, superior_ids, delete_user=False):
    """
    将用户的主管设置为指定用户
    :param company_id:
    :param change_user_id:
    :param superior_ids: 这个用户的主管id, 如果为删除请传空数组
    :param delete_user: 是否删除user_id
    :return:
    """
    superior_ids = deepcopy(superior_ids)
    err_success = 0
    err_company_not_found = 1
    err_lock_error = 2
    err_has_ring = 3

    now = datetime.utcnow()
    if superior_ids is None:
        superior_ids = list()

    if change_user_id in superior_ids:
        return err_has_ring

    organization = Organization.p_col.find_one(
            {Organization.ID: company_id},
            [
                Organization.USER_VERSION,
                Organization.USER_HASH_DICT,
                Organization.USER_SUBORDINATE,
                Organization.USER_SUPERIOR,
                ],
            )
    if not organization:
        return err_company_not_found

    user_organization_version = organization[Organization.USER_VERSION]
    user_superior_dict = organization[Organization.USER_SUPERIOR]

    # 如果有用户没有在组织架构的映射中，先创建他的映射
    user_hash_dict = logic_generate_organization_user_dict_when_create_user(
        organization[Organization.USER_HASH_DICT],
        superior_ids + [change_user_id],
    )

    # 将用户id变为对应的映射
    change_user_id = user_hash_dict[change_user_id]
    for index in range(len(superior_ids)):
        superior_ids[index] = user_hash_dict[superior_ids[index]]
    user_superior_dict[change_user_id] = superior_ids

    # 如果要删除用户，则把这个用户的组织关系也移除
    if delete_user:
        user_superior_dict.pop(change_user_id)
        for u_id in user_superior_dict:
            if change_user_id in user_superior_dict[u_id]:
                user_superior_dict[u_id].remove(change_user_id)

    err_code, update_superiors_dict = \
        logic_generate_user_subordinate_dict_by_superior_dict(
            user_superior_dict)
    if err_code == 1:
        return err_has_ring

    update_result = Organization.p_col.update_one(
        {
            Organization.ID: company_id,
            Organization.USER_VERSION: user_organization_version,
        },
        {
            '$set': {
                Organization.USER_HASH_DICT: user_hash_dict,
                Organization.USER_SUPERIOR: user_superior_dict,
                Organization.USER_SUBORDINATE: update_superiors_dict,
                Organization.UPDATE_TIME: now,
            },
            '$inc': {
                Organization.USER_VERSION: 1,
            }
        }
    )
    if update_result.modified_count == 0:
        return err_lock_error

    return err_success
