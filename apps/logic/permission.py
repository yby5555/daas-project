"""
权限鉴定相关逻辑
"""
from base64 import b64encode
from functools import wraps
from hashlib import md5
import rsa

from flask import g, request
from werkzeug.exceptions import abort
from itsdangerous import URLSafeTimedSerializer

from ..model.company import Company
from ..model.company_user import CompanyUser
from ..model.connector import Connector
from ..model.individual_user import IndividualUser
from ..model.role import Role
from ..model.session import Session
from ..configs import cluster_configs
from ..constants.permission import PERMISSION_SET

serializer = URLSafeTimedSerializer(cluster_configs['app.secret_key'], 'session')

def logic_get_company_permission(company_id):
    """获取公司权限"""
    return PERMISSION_SET

def logic_get_user_permission(company_id, role_id):
    """
    获取用户权限
    :return actions:
    """
    role = Role.s_col.find_one({Role.ID: role_id})
    # 判断是否超管
    if not role:
        return list()
    if role[Role.TYPE] == Role.Type.SUPER_ADMIN: 
        actions = logic_get_company_permission(company_id)
    else:
        actions = set(role.get(Role.OPERATION_PERMISSIONS, list()))

    return actions

def check_session(session_id, channel):
    """判断session是否ok"""
    session = Session.p_col.find_one(
            {
                Session.ID: session_id,
                Session.CHANNEL: channel,
                }
            )
    if not session:
        return False

    # 如果在其他地方登录
    if session[Session.STATUS] != Session.Status.EFFECTIVE:
        return False

    return True

def load_cookies_session():
    """解析cookie中加密信息"""
    val = request.cookies.get(cluster_configs['app.session_name'], '')
    if not val:
        return None
    session = serializer.loads(val)
    ok = check_session(session[Session.ID], session[Session.CHANNEL])
    if not ok:
        return None
    return session

def update_cookie_session(session_data, rsp):
    """更新session cookie"""
    for key, value in session_data.items():
        if not isinstance(value, (int, str, bytes, float)):
            session_data[key] = str(value)
    val = serializer.dumps(session_data)

    rsp.set_cookie(
            cluster_configs['app.session_name'], 
            str(val), 
            httponly=True, 
            domain=cluster_configs['app.domain'], 
            max_age=86400 * 7
            )

def permission_auth(action):
    """权限判断修饰器"""
    def wrapper(func):
        @wraps(func)
        def func_wrapper(*args, **kwargs):
            # 获取用户所有权限
            actions = logic_get_user_permission(g.company_id, g.role_id)
            if action not in actions:
                abort(403)

            return func(*args, **kwargs)

        return func_wrapper

    return wrapper

def internal_api_check(func):
    """内部接口校验修饰器"""
    @wraps(func)
    def inner(*args, **kwargs):

        connector_id = request.form.get('connector_id', '').strip()
        if not connector_id:
            connector_id = request.args.get('connector_id', '').strip()
        sign = request.form.get('sign', '').strip()
        if not sign:
            sign = request.args.get('sign', '').strip()
        nonce = request.form.get('nonce', '').strip()
        if not nonce:
            nonce = request.args.get('nonce', '').strip()
        connector = Connector.s_col.find_one(connector_id)
        if not connector:
                abort(403)

        nonce += connector[Connector.SECRET_KEY]
        if md5(nonce.encode('utf-8')).hexdigest() != sign:
                abort(403)
        g.company_id = connector[Connector.COMPANY_ID]

        return func(*args, **kwargs)
    return inner

def login_check(func):
    """登录检查修饰器"""
    @wraps(func)
    def inner(*args, **kwargs):
        session = load_cookies_session()
        if not session:
            abort(401)

        indi_user = IndividualUser.s_col.find_one(
                {IndividualUser.ID: session[Session.INDI_USER_ID]}
                )
        if not indi_user:
            abort(401)

        if not session.get(Session.COMPANY_ID, None):
            abort(403, 409)
        company_user = CompanyUser.s_col.find_one(
                {
                    CompanyUser.INDI_USER_ID: session[Session.INDI_USER_ID],
                    CompanyUser.COMPANY_ID: session[Session.COMPANY_ID],
                    CompanyUser.STATUS: {'$ne': CompanyUser.Status.FORBIDDEN}
                    },
                [CompanyUser.ID, CompanyUser.ROLE_ID]
                )
        if not company_user:
            abort(403, 411)
        company = Company.s_col.find_one({Company.ID: session[Session.COMPANY_ID]}, [])
        if not company:
            abort(403, 411)

        if company[Company.STATUS] != Company.Status.NORMAL:
            abort(403, 410)
        g.indi_user_id = indi_user[IndividualUser.ID]
        g.company_id = company[Company.ID]
        g.role_id = company_user[CompanyUser.ROLE_ID]
        g.company_user_id = company_user[CompanyUser.ID]
        g.project_ids = session.get(Session.PROJECT_IDS, list())


        return func(*args, **kwargs)
    return inner

def user_check(func):
    """用户检查修饰器"""
    @wraps(func)
    def inner(*args, **kwargs):
        session = load_cookies_session()
        if not session:
            abort(401)

        indi_user = IndividualUser.s_col.find_one(
                {IndividualUser.ID: session[Session.INDI_USER_ID]}
                )
        if not indi_user:
            abort(401)

        g.indi_user_id = indi_user[IndividualUser.ID]
        g.session_id = session[Session.ID]

        return func(*args, **kwargs)
    return inner

def sign_saas_ticket(pub_key, msg):
    """平台免登参数加密"""
    enc_key = rsa.PublicKey.load_pkcs1(pub_key)
    return b64encode(rsa.encrypt(msg.encode(), enc_key)).decode('UTF-8')


app_groups = list()
app_check_relations = dict()
app_uncheck_relations = dict()


def register_actions(group, group_name, actions):
    """注册actions"""
    app_groups.append({
        '_id': group,
        'name': group_name,
        'actions': [{
            '_id': _[0],
            'name': _[1]
        } for _ in actions]
    })


def register_check_relation(action_id, relation_id):
    """ 注册点击关联"""
    if action_id not in app_check_relations:
        app_check_relations[action_id] = list()
    app_check_relations[action_id].append(relation_id)


def register_uncheck_relation(action_id, relation_id):
    """ 注册取消点击关联"""
    if action_id not in app_uncheck_relations:
        app_uncheck_relations[action_id] = list()
    app_uncheck_relations[action_id].append(relation_id)


def get_all_permissions(company_user=None):
    """ 获取所有权限"""
    permissions = list()
    for group in app_groups:
        for action in group['actions']:
            permissions.append(action['_id'])

    return permissions


# def logic_fill_new_permission_actions_of_role(role):
#     """
#     填充新的权限
#     :param role:
#     :return:
#     """
#     operation_permissions = role.get(Role.Field.operation_permissions, {})
#     updated_operation_permissions = role.get(Role.Field.updated_operation_permissions, {})
#     for product_type_str, actions in NEW_PERMISSION_ACTIONS_DICT.items():
#         new_actions = set(actions) - set(updated_operation_permissions.get(product_type_str, []))
#         new_actions = list(new_actions)
#         if product_type_str in operation_permissions:
#             relations_dict = NEW_PERMISSION_ACTIONS_RELATIONS_DICT.get(product_type_str, {})
#             for new_action in new_actions:
#                 if new_action in relations_dict:
#                     relation_action = relations_dict[new_action]
#                     if relation_action in operation_permissions[product_type_str]:
#                         operation_permissions[product_type_str].append(new_action)
#                 else:
#                     operation_permissions[product_type_str].append(new_action)
#
#     return

# def get_all_actions(company_id,  company_user_id):
#     """ 获取所有权限"""
#     from logic.permission import logic_auth_product_status
#     actions = list()
#     product_permission_group = {
#         G_APP_DONCUS_SETTINGS: ProductType.doncus,
#         G_APP_SMART_SERVICE_SETTINGS: ProductType.smart_service,
#         G_APP_SMART_VOICE_SETTINGS: ProductType.smart_voice,
#         G_APP_ENGAGE_SETTINGS: ProductType.engage,
#         G_APP_CRM_SETTINGS: ProductType.crm,
#     }
#     company = Company.s_col.find_one(
#         {'_id': company_id},
#         {
#             Company.Field.user_tree: 0,
#             Company.Field.department_tree: 0
#         }
#     )
#     for group in app_groups:
#         if group.get("_id") in product_permission_group:
#             product = product_permission_group.get(group.get("_id"))
#             try:
#                 logic_auth_product_status(
#                     user={
#                         "company": company,
#                         "company_id": company_id,
#                         "_id": company_user_id
#                     },
#                     product=product
#                 )
#             except:
#                 continue
#
#         for action in group['actions']:
#             actions.append(action['_id'])
#
#     return actions


# 权限对应关系
G_SETTLE_ENTERPRISE = 'zhongdian-group-settle'
A_UPDATE_SETTLE_ENTERPRISE = 'zhongdian-action-update-settle'
A_GET_SETTLE_NEW = 'zhongdian-action-get-new'
register_actions(G_SETTLE_ENTERPRISE, '入园企业', [
    (A_UPDATE_SETTLE_ENTERPRISE, '更新入园企业'),
    (A_GET_SETTLE_NEW, '查看新入园企业'),
])
