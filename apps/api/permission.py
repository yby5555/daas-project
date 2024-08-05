"""
权限相关接口
"""
from flask import g, request 

from . import api
from ..extensions.flask import jsonify
from ..logic.permission import (
        login_check, 
        logic_get_company_permission,
        logic_get_user_permission,
        )


@api.route('/permission/company', methods=['GET'])
@login_check
def get_company_permission():
    """
    ## 获取公司权限

        GET '/api/permission/company'

    Params:
    * `None`

    Returns:
    * `permissions`         (list of str) - 权限模块列表

    ---
    """
    company_id = g.company_id
    return jsonify(permissions=list(logic_get_company_permission(company_id))), 200


@api.route('/permission', methods=['GET'])
@login_check
def get_user_permission():
    """
    ## 获取用户权限

        GET '/api/permission'

    Params:
    * `None`

    Returns:
    * `permissions`         (list of str) - 权限模块列表

    ---
    """
    company_id = g.company_id
    role_id = g.role_id
    return jsonify(permissions=list(logic_get_user_permission(company_id, role_id))), 200
