#!/usr/bin/env python
# -*- coding:utf-8 -*-
"""
    Description: 角色
    :author: LiYouJia
    :copyright: (c) 2023, Tungee
    :date created: 2023-11-15
    :python version: 3.7
"""
from datetime import datetime
import ujson
from bson import ObjectId
from flask import request, g

from . import api, ROLE_ERROR
from ..constants.permission import PERMISSION_SET
from ..extensions import logger
from ..extensions.flask import jsonify
from ..logic.permission import login_check
from ..model.company_user import CompanyUser
from ..model.department import Department
from ..model.role import Role


class Error(object):
    INVALID_NAME = {
        'err': ROLE_ERROR + 1,
        'msg': 'Invalid name'
    }
    PARAM_ERROR = {
        'err': ROLE_ERROR + 2,
        'msg': '参数错误'
    }


@api.route('/role', methods=['POST'])
@login_check
def create_role_info():
    """
    ## create role 

        POST '/api/role'

    Params:
    *   `name`
    *   `desc`
    *   `status`    (1启用, 0 不启用)
    * `operation_permissions` (list of string) - JSON format str
        * `permissions` (str) - 以逗号隔开

    Returns:
    *   `role_id`


    ---
    """
    name = request.form['name']
    desc = request.form.get('desc', '')
    status = request.form.get('status', type=int, default=0)
    if status:
        status = Role.Status.ACTIVE
    else:
        status = Role.Status.INACTIVE
    operation_permissions = set(ujson.loads(request.form['operation_permissions']))
    operation_permissions &= PERMISSION_SET

    role_id = str(ObjectId())
    Role.p_col.insert_one(
            {
                Role.ID: role_id,
                Role.NAME: name,
                Role.COMPANY_ID: g.company_id,
                Role.DESC: desc,
                Role.STATUS: status,
                Role.TYPE: Role.Type.CUSTOMIZED,
                Role.CREATE_TIME: datetime.utcnow(),
                Role.UPDATE_TIME: datetime.utcnow(),
                Role.OPERATION_PERMISSIONS: list(operation_permissions),
            }
            )
    return jsonify(stat=1, role_id=role_id), 201


@api.route('/role/<role_id>/del', methods=['POST'])
@login_check
def del_role_info(role_id):
    """
    ## del role

        POST '/api/role/<role_id>/del'

    ---
    """
    role = Role.s_col.find_one({Role.COMPANY_ID: g.company_id, Role.ID: role_id})
    if not role:
        return jsonify(stat=0, **Error.PARAM_ERROR), 404
    if role[Role.TYPE] != Role.Type.CUSTOMIZED:
        return jsonify(stat=0, **Error.PARAM_ERROR), 400
    if CompanyUser.s_col.count_documents(
            {
                CompanyUser.ROLE_ID: role_id, 
                CompanyUser.STATUS: CompanyUser.Status.NORMAL
                }): 
                return jsonify(stat=0, **Error.PARAM_ERROR), 400

    Role.p_col.delete_one({Role.ID: role_id})

    return jsonify(stat=1), 200

@api.route('/role/<role_id>/users', methods=['GET'])
@login_check
def get_role_user_list(role_id):
    """
    ## 获取角色的用户信息

        GET '/api/role/<role_id>/users'

    Returns:
    * `data`
        * `user_id`
        * `name`
        * `department`
        * `super`

    ___
    """
    
    result = list()
    data = dict()
    department_ids = list()
    for user in CompanyUser.s_col.find(
            {
                CompanyUser.COMPANY_ID: g.company_id, 
                CompanyUser.ROLE_ID: role_id, 
                CompanyUser.STATUS: CompanyUser.Status.NORMAL,
                },
            [CompanyUser.ID, CompanyUser.NAME, CompanyUser.DEPARTMENT_IDS]
            ):
        data[user[CompanyUser.ID]] = {
                'name': user[CompanyUser.NAME],
                'department_ids': user[CompanyUser.DEPARTMENT_IDS]
                }
        department_ids.extend(user[CompanyUser.DEPARTMENT_IDS])

    department_map = dict()

    for i in Department.s_col.find({Department.ID: {'$in': department_ids}}, [Department.NAME]):
        department_map[i[Department.ID]] = i[Department.NAME]
    for user_id in data:
        departments = list()
        for i in data[user_id]['department_ids']:
            departments.append(department_map[i])

        result.append(
                {
                    'user_id': user_id, 
                    'name': data[user_id]['name'],
                    'department': ','.join(departments),
                    'super': '--'
                    })

    return jsonify(stat=1, data=result), 200


@api.route('/role/<role_id>', methods=['GET'])
@login_check
def get_role_detail(role_id):
    """
    ## get role detail

        GET '/api/role/<role_id>'

    Returns:
    * `role`
        *   `_id`
        *   `name`
        *   `type`
        *   `status`
        *   `operation_permissions`


    ---
    """

    role = Role.s_col.find_one({Role.ID: role_id, Role.COMPANY_ID: g.company_id})
    return jsonify(stat=1, role=role), 200


@api.route('/role', methods=['GET'])
@login_check
def get_role_info():
    """
    ## get role info

        GET '/api/role'

    Params:
    * `start` (str)
    * `end` (str)

    Returns:
    * `total`
    * `roles`
        * `role_id`
        * `name`
        * `desc`
        * `count`
        * `type`
        * `status`

    ---
    """
    start = request.args.get('start', type=int, default=0)
    end = request.args.get('end', type=int, default=10)
    roles = list()
    for role in Role.s_col.find({Role.COMPANY_ID: g.company_id}):
        roles.append(
                {
                    'role_id': role[Role.ID],
                    'name': role[Role.NAME],
                    'desc': role.get(Role.DESC),
                    'count': CompanyUser.s_col.count_documents(
                        {
                            CompanyUser.COMPANY_ID: g.company_id, 
                            CompanyUser.STATUS: CompanyUser.Status.NORMAL,
                            CompanyUser.ROLE_ID: role[Role.ID]}
                        ),
                    'type': role[Role.TYPE],
                    'status': role[Role.STATUS]
                    }
            )
    return jsonify(stat=1, roles=roles[start:end]), 200


@api.route('/role/<role_id>', methods=['PUT'])
@login_check
def update_role(role_id):
    """
    ## Update role

        PUT '/api/role/<role_id>'

    Params:
    * `name` (str)
    * `desc`
    * `status`    (1启用, 0 不启用)
    * `operation_permissions` (list of string) - JSON format str
        * `permissions` (str) - 以逗号隔开

    Returns:
    * `None`

    ---
    """
    logger.info('编辑角色,请求参数：params=%s' % request.form.to_dict())
    name = request.form['name'].strip()
    operation_permissions = set(ujson.loads(request.form['operation_permissions']))
    operation_permissions &= PERMISSION_SET

    if not name:
        return jsonify(stat=0, **Error.INVALID_NAME), 400
    set_data = {
            Role.NAME: name,
            Role.OPERATION_PERMISSIONS: list(operation_permissions),
            }
    if 'desc' in request.form:
        set_data[Role.DESC] = request.form['desc']
    if 'status' in request.form:
        status = int(request.form['status'])
        if status:
            status = Role.Status.ACTIVE
        else:
            status = Role.Status.INACTIVE
        set_data[Role.STATUS] = status

    role = Role.p_col.find_one(
        {
            '_id': role_id
        }
    )
    if not role:
        return jsonify(stat=0, **Error.PARAM_ERROR), 404

    Role.p_col.update_one({'_id': role_id}, {'$set': set_data})
    logger.info('编辑角色,返回参数：params=%s' % role_id)
    return jsonify(stat=1), 200
