"""
部门相关接口
"""

from flask import g, request
from . import api
from ..extensions.flask import jsonify
from ..logic.company_user import logic_get_under_company_users, logic_fill_tree_with_user
from ..logic.permission import login_check
from ..logic.department import logic_get_department_tree
from ..model.company_user import CompanyUser


@api.route('/department/tree', methods=['GET'])
@login_check
def get_department_tree():
    """
    ## 获取部门

        GET '/api/department/tree'

    Params:
    * `None`

    Returns:
    * `department_tree`             (list of dict)
        * `_id`                     (str)
        * `name`                    (str)
        * `header_ids`              (str) - 部门主管ID列表
        * `level`                   (int) - Start with 0
        * `department_tree`         (list of dict)
            * `_id`                 (str)
            * `name`                (str)
            * `level`               (str)
            * `count`               (int) - 部门人数
            * `department_tree`     (list of dict)
            * `...`
    * `total_count` (int) - 所有部门总人数

    ---
    """
    company_id = g.company_id
    department_tree, total_count = logic_get_department_tree(company_id)
    return jsonify(stat=1, department_tree=department_tree, total_count=total_count), 200


@api.route('/department-user/tree', methods=['GET'])
@login_check
def get_department_and_user_tree():
    """
    ## 获取部门和用户的组织架构树（默认有数据权限）

        GET '/api/department-user/tree'

    Params:
    * `without_permission` (int) *optional* - 权限控制(不需权限时传入 1 ,需要权限时默认不传)
        * `0` - 需要权限
        * `1` - 不需权限

    Returns:
    * `department_tree` (list of dict)
        * `_id` (str)
        * `name` (str) - 部门或用户id
        * `type` (str) - 类型
            * `user` - 用户
            * `department` - 部门
        * `department_tree` (list of dict) - 子树
            * `_id` (str)
            * `name` (str) - 部门或用户id
            * `type` (str) - 类型
                * `user` - 用户
                * `department` - 部门
            * `department_tree` (list of dict)
                * `...`

    ---
    """
    company_id = g.company_id
    without_permission = request.args.get('without_permission', 0, type=int)

    department_tree, _ = logic_get_department_tree(company_id)

    if without_permission == 1:
        users = list(CompanyUser.s_col.find(
            {
                CompanyUser.COMPANY_ID: company_id,
                CompanyUser.STATUS: CompanyUser.Status.NORMAL
            },
            [
                CompanyUser.NAME,
                CompanyUser.DEPARTMENT_IDS,
            ]
        ))
    else:
        projection = [
            CompanyUser.DEPARTMENT_IDS,
            CompanyUser.NAME
        ]
        company_user = CompanyUser.s_col.find_one(
            {CompanyUser.ID: g.company_user_id}
        )
        _, users = logic_get_under_company_users(
            company_user,
            projection=projection,
            role_ids=[company_user[CompanyUser.ROLE_ID]],
            status=CompanyUser.Status.NORMAL
        )
    dept_users_dict = {}
    for user in users:
        user['type'] = 'user'
        u_dept_ids = user.get(CompanyUser.DEPARTMENT_IDS, [])
        if not u_dept_ids:
            u_dept_ids = ['root']
        for dept_id in u_dept_ids:
            dept_users_dict.setdefault(dept_id, [])
            dept_users_dict[dept_id].append(user)

    department_tree = logic_fill_tree_with_user(
        'root', department_tree, dept_users_dict, 'department_tree')

    # 把没部门的归类到“无部门归属”中
    no_department = {
        '_id': company_id,
        'name': '无部门归属',
        'type': 'department',
        'department_tree': []
    }
    new_department_tree = []
    for item in department_tree:
        if item['type'] == 'user':
            no_department['department_tree'].append(item)
        else:
            new_department_tree.append(item)
    new_department_tree.append(no_department)

    return jsonify(department_tree=new_department_tree), 200
