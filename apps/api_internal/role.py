"""
对外角色相关接口
"""

from flask import g

from . import api
from ..extensions.flask import jsonify
from ..logic.permission import internal_api_check
from ..model.company import Company
from ..model.role import Role


@api.route('/role/info', methods=['GET'])
@internal_api_check
def api_get_role_info():
    """
    ## 获取角色信息

        GET `/internal_api/role/info`

    Returns:
    * `stat` (int) 返回结果, 1=成功,0=失败
    * `err_msg` (str) *optional* 业务错误信息
    * `total_count`     (int) 结果总数
    * `role_list`       (list of dict) 角色列表
        * `role_id`     (str) 角色id
        * `name`        (str) 角色名称
        * `status`      (str) 角色状态

    ---
    """
    company = Company.s_col.find_one(g.company_id)
    if not company:
        return jsonify(stat=0, err_msg='企业信息异常'), 400

    role_list = list()
    total_count = 0
    for i in Role.s_col.find(
            {Role.COMPANY_ID: g.company_id, Role.STATUS: Role.Status.ACTIVE}, 
            [Role.ID, Role.NAME, Role.STATUS]):
        role_list.append({'role_id': i[Role.ID], 'name': i[Role.NAME], 'status': i[Role.STATUS]})
        total_count += 1
    return jsonify(stat=1, total_count=total_count, role_list=role_list), 200
