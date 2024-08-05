"""
登录相关逻辑
"""
from datetime import datetime
from hashlib import md5

from bson import ObjectId
from flask import  request, make_response, g
import requests

from . import api
from ..configs import cluster_configs
from ..extensions.flask import jsonify
from ..logic.permission import (
        update_cookie_session, 
        login_check,
        sign_saas_ticket,
        )
from ..logic.tp_api.tungee_paas import PaasApi
from ..model.company_user import CompanyUser
from ..model.individual_user import IndividualUser
from ..model.saas_session import SaasSession
from ..model.session import Session


@api.route('/login_auth', methods=["POST"])
def login_auth():
    """
    ## 登录校验

        POST '/api/login_auth'

    Params: 
        * `user_id`             (str)
        * `channel`             (str)   (web, embedded_web)
        * `sign`                (str)
        * `nonce`               (str)
        * `project_ids`         (str)

    Returns:

    ---
    """
    #session = load_cookies_session(Session.Channel.WEB)
    ## 已经登录过
    #if session:
    #    return jsonify(stat=1), 200

    user_id = request.form['user_id'].strip()
    sign = request.form['sign'].strip()
    indi_user = IndividualUser.s_col.find_one(user_id)
    nonce = request.form['nonce'].strip()
    channel = request.form.get('channel', Session.Channel.WEB)
    project_ids = request.form.get('project_ids', '')
    project_ids = project_ids.split(',')
    if channel not in [Session.Channel.WEB, Session.Channel.EMBEDDED_WEB]:
        channel = Session.Channel.WEB
    if not indi_user:
        return jsonify(stat=0, msg='账号信息错误'), 400

    nonce += indi_user[IndividualUser.SECRET_KEY]
    if md5(nonce.encode('utf-8')).hexdigest() != sign:
        return jsonify(stat=0, msg='验证错误'), 400

    # 插入session
    # 设置其他session过期
    indi_user_id = indi_user[IndividualUser.ID]
    Session.p_col.update_many(
            {
                Session.INDI_USER_ID: indi_user_id, 
                Session.STATUS: Session.Status.EFFECTIVE,
                Session.CHANNEL: channel,
                },
            {
                '$set': {
                    Session.STATUS: Session.Status.INVALID,
                    Session.CROWDED_TIME: datetime.utcnow(),
                    }
                }
            )

    session_data = {
            Session.ID: str(ObjectId()),
            Session.INDI_USER_ID: indi_user_id,
            Session.CHANNEL: channel,
            Session.STATUS: Session.Status.EFFECTIVE,
            Session.UPDATE_TIME: datetime.utcnow(),
            Session.CROWDED_TIME: datetime.utcnow(),
            Session.PROJECT_IDS: project_ids,
            }
    Session.p_col.insert_one(session_data)
    rsp = make_response(jsonify(stat=1), 200)
    # 更新cookies
    update_cookie_session(session_data, rsp)
    return rsp


@api.route('/saas-login', methods=['GET'])
@login_check
def get_saas_login_url():
    """

    ## 平台免登

        GET '/api/login_auth/saas-login'

    Params: 
        * `is_refresh`      (str) True

    Returns:
        

    ---
    """
    company_user_id = g.company_user_id 
    company_user = CompanyUser.s_col.find_one(company_user_id)
    if not company_user:
        return jsonify(stat=0, msg='账号信息错误'), 400
    
    saas_session = SaasSession.p_col.find_one(company_user_id)
    if request.args.get('is_refresh'):
        saas_session = None
    if saas_session:
        session_data = saas_session[SaasSession.SAAS_SESSION]
        rsp = make_response(jsonify(stat=1), 200)
        rsp.set_cookie(
                cluster_configs['saas.session_name'], 
                session_data, 
                httponly=True, 
                domain=cluster_configs['app.domain'], 
                max_age=86400 * 1
                )
        return rsp

    client_id = company_user[CompanyUser.SECRET_ID]
    # 获取平台公钥
    url = cluster_configs['saas_login_url']
    resp = requests.get(url, params={'clientId': client_id}).json()

    pubkey = resp['pubKey']
    ticket = sign_saas_ticket(pubkey, company_user[CompanyUser.SECRET_KEY])
    # 登录并获取session
    resp = PaasApi.login_without_password(client_id, ticket)
    session_data = resp['session_data']
    rsp = make_response(jsonify(stat=1), 200)
    rsp.set_cookie(
            cluster_configs['saas.session_name'], 
            str(session_data), 
            httponly=True, 
            domain=cluster_configs['app.domain'], 
            max_age=86400 * 1
            )
    # 保存key到session
    SaasSession.p_col.update_one(
            {SaasSession.ID: company_user_id}, 
            {
                '$set': {
                    SaasSession.UPDATE_TIME: datetime.utcnow(),
                    SaasSession.SAAS_SESSION:  str(session_data),
                    },
                '$setOnInsert': {
                    SaasSession.ID: company_user_id,
                    SaasSession.CREATE_TIME: datetime.utcnow(),
                    }
                },
            upsert=True
            )
    return rsp
