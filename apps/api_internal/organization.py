"""
对外组织架构相关接口
"""

import ujson

from flask import request, g

from . import api
from ..extensions.flask import jsonify
from ..logic.department import refresh_department
from ..logic.permission import internal_api_check
from ..model.company import Company


@api.route('organization/update', methods=['POST'])
@internal_api_check
def api_update_organization():
    """
    ## 更新组织架构

        POST `/internal_api/organization/update`

    Params:
    * `data` (json of list)
        `department_id`     (str) 部门ID
        `name`              (str) 部门名称
        `super_id`          (str) 上级部门ID

    Returns:
    * `stat` (int) 返回结果, 1=成功,0=失败
    * `err_msg` (str) *optional* 业务错误信息
    * `total_count`     (int) 结果总数
    * `role_list`       (list of dict) 角色列表
        * `role_id`     (str) 角色id
        * `name`        (str) 角色名称

    ---
    """
    company = Company.s_col.find_one(g.company_id)
    if not company:
        return jsonify(stat=0, err_msg='企业信息异常'), 400

    data = ujson.loads(request.form['data'])
    department_list = list()
    for department in data:
        department_list.append((department['department_id'], department['name'], department['super_id']))

    ok, msg = refresh_department(g.company_id, department_list, dict())
    if not ok:
        return jsonify(stat=0, err_msg=msg), 400

    return jsonify(stat=1), 200
