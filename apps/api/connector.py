"""
连接器相关接口
"""
from datetime import datetime
from bson import ObjectId
from flask import g, request

from . import api
from ..extensions.flask import jsonify

from ..logic.permission import login_check
from ..model.connector import Connector

@api.route('/connector', methods=['POST'])
@login_check
def create_connector():
    """
    ## 创建连接器

        POST '/api/connector'

    Params:
    * `name` (str) - 名称
    * `describe` (str) - 描述
    * `status` (str) - 状态
        * `active` - 启用
        * `inactive` - 非启用

    Returns:
    * `connector_id`
    * `secret_key`

    """
    company_id = g.company_id
    name = request.form['name']
    describe = request.form.get('describe', '')
    status = request.form.get('status', Connector.Status.INACTIVE)
    
    if status not in [Connector.Status.INACTIVE, Connector.Status.ACTIVE]:
        status = Connector.Status.INACTIVE

    name = name.strip()
    describe = describe.strip()

    if len(name) > 50:
        return jsonify(stat=0, msg='name长度过长'), 400
    if len(describe) > 1000:
        return jsonify(stat=0, msg='describe长度过长'), 400

    now = datetime.utcnow()
    connector = {
            Connector.ID: str(ObjectId()),
            Connector.COMPANY_ID: company_id,
            Connector.SECRET_KEY: Connector.gen_key(),
            Connector.COMPANY_USER_ID: g.company_user_id,
            Connector.STATUS: status,
            Connector.NAME: name,
            Connector.DESCRIBE: describe,
            Connector.TYPE: Connector.Type.API,
            Connector.CREATE_TIME: now,
            Connector.UPDATE_TIME: now,
            }
    Connector.p_col.insert_one(connector)


    return jsonify(stat=1), 201


@api.route('/connector_list', methods=['GET'])
@login_check
def get_connector_list():
    """
    ## 获取连接器列表

        GET '/api/connector_list'

    Params:
    * `strart`      (int)
    * `end`      (int)

    Returns:
    * `data` (list of dict)
        * `_id` (str)
        * `name` (str) - 名称
        * `describe` (str) - 描述
        * `secret_key`
        * `status` (str) - 状态
            * `active` - 启用
            * `inactive` - 非启用

    """
    company_id = g.company_id 
    start = int(request.args['start'])
    end = int(request.args['end'])

    if end < start:
        return jsonify(stat=0, msg='下标错误'), 400
    if start < 0:
        return jsonify(stat=0, msg='下标错误'), 400

    data = list(
            Connector.s_col.find(
                {
                    Connector.COMPANY_ID: company_id,
                    Connector.TYPE: Connector.Type.API,
                    }
                )
            )
    total = len(data)
    result = list()
    for connector in data[start: end]:
        result.append(
                {
                    '_id': connector[Connector.ID],
                    'secret_key': connector[Connector.SECRET_KEY],
                    'name': connector[Connector.NAME],
                    'describe': connector[Connector.DESCRIBE],
                    'status': connector[Connector.STATUS]
                    }
                )
    return jsonify(stat=1, data=result, total=total), 200


@api.route('/connector/<connector_id>', methods=['PUT'])
@login_check
def edit_connector(connector_id):
    """
    ## 编辑连接器

        PUT '/api/connector/<connector_id>'

    Params:
    * `name` (str) - 名称
    * `describe` (str) - 描述
    * `status` (str) - 状态
        * `active` - 启用
        * `inactive` - 非启用

    Returns:
    * `None`

    """
    company_id = g.company_id
    name = request.form.get('name')
    describe = request.form.get('describe')
    status = request.form.get('status')

    update = {}
    if name:
        name = name.strip()
        if len(name) > 50:
            return jsonify(stat=0, msg='name长度过长'), 400
        if name:
            update[Connector.NAME] = name

    if describe:
        describe = describe.strip()
        if len(describe) > 1000:
            return jsonify(stat=0, msg='describe长度过长'), 400
        if describe:
            update[Connector.DESCRIBE] = describe

    if status:
        status = status.strip()
        if status not in [Connector.Status.ACTIVE, Connector.Status.INACTIVE]:
            return jsonify(stat=0, msg='status有误'), 400
        update[Connector.STATUS] = status

    if update:
        update[Connector.UPDATE_TIME] = datetime.utcnow()
        Connector.p_col.update_one(
                {
                    Connector.ID: connector_id,
                    Connector.COMPANY_ID: company_id,
                    }, 
                {'$set': update}
                )

    return jsonify(stat=1), 200

@api.route('/connector/<connector_id>', methods=['DELETE'])
@login_check
def delete_connector(connector_id):
    """
    ## 删除连接器

        DELETE '/api/connector/<connector_id>'

    Params:
    * `None`

    Returns:
    * `None`

    """
    company_id = g.company_id

    Connector.p_col.delete_one({Connector.ID: connector_id, Connector.COMPANY_ID: company_id})

    return jsonify(stat=1), 200


@api.route('/connector/enable', methods=['GET'])
@login_check
def get_enabled_connector_list():
    """
    ## 获取可用连接器列表

        GET '/api/connector/enable'

    Params:
    * `None`

    Returns:
    * `data` (list of dict)
        * `_id` (str)
        * `name` (str) - 名称
        * `describe` (str) - 描述
        * `secret_key`
        * `status` (str) - 状态
            * `active` - 启用
            * `inactive` - 非启用

    """
    company_id = g.company_id 

    data = list(
            Connector.s_col.find(
                {
                    Connector.COMPANY_ID: company_id,
                    Connector.TYPE: Connector.Type.API,
                    Connector.STATUS: Connector.Status.ACTIVE,
                    }
                )
            )
    result = list()
    for connector in data:
        result.append(
                {
                    '_id': connector[Connector.ID],
                    'secret_key': connector[Connector.SECRET_KEY],
                    'name': connector[Connector.NAME],
                    'describe': connector[Connector.DESCRIBE],
                    'status': connector[Connector.STATUS]
                    }
                )
    return jsonify(data=result), 200


