"""
对外员工相关接口
"""
from random import sample
import string

from flask import request, g
import ujson

from . import api
from ..extensions.flask import jsonify
from ..logic.department import update_or_create_user
from ..logic.permission import internal_api_check
from ..model.company import Company
@api.route('/company-user/update', methods=['POST'])
@internal_api_check
def api_company_user_update():
    """
    ## 员工信息更新

        POST `/internal_api/company-user/update`

    Params:
    * `data` (json of list)
        * `phone`
        * `name`
        * `status`
        * `department_ids`
        * `role_id`

    Returns:
    * `stat` (int) 返回结果, 1=成功,0=失败
    * `total_count` (int) 结果总数
    * `user_list` (list of dict) 企业列表
        * `phone`       (str) 手机
        * `new_phone`   (str) 新手机
        * `name`        (str) 用户名称
        * `status`      (str) 用户状态
        * `user_id`     (str) 用户id    更新或者创建成功会返回
        * `user_key`    (str) 用户key   创建会返回
        * `err_msg`     (str) 业务错误信息 错误会返回

    ---
    """
    data = ujson.loads(request.form['data'])
    company = Company.s_col.find_one(g.company_id)
    if not company:
        return jsonify(stat=0, err_msg='企业信息异常'), 400
    result = list()
    for user_data in data:
        password = ''.join( sample(string.ascii_uppercase + string.digits, 32))
        ok, msg = update_or_create_user(
                g.company_id, user_data['phone'], 
                user_data.get('name', None), password, 
                user_data.get('department_ids', None), user_data.get('role_id', None),
                user_data.get('status', None), user_data.get('new_phone', None)
                )
        tmp = {'phone': user_data['phone']}
        if not ok:
            tmp['err_msg'] = msg
        else:
            if type(msg) is dict:
                tmp.update(msg)

        result.append(tmp)

    return jsonify(stat=1, total_count=len(result), user_list=result), 200
