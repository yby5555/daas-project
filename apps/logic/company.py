"""企业逻辑"""
from datetime import datetime

from bson import ObjectId
from flask import g
from pymongo.collection import ReturnDocument

from ..logic.permission import update_cookie_session
from ..model.company import Company
from ..model.session import Session


def logic_create_company(company_id, name, admin_id, secret_id, secret_key):
    """
    创建企业账号
    """
    if not company_id:
        company_id = str(ObjectId())
    now = datetime.utcnow()
    insert_data = {
        Company.ID: company_id,
        Company.NAME: name,
        Company.STATUS: Company.Status.NORMAL,
        Company.CREATE_TIME: now,
        Company.UPDATE_TIME: now,
        Company.ADMIN_ID: admin_id,
        Company.ACCOUNT_COUNT: 0,
        Company.SECRET_ID: secret_id,
        Company.SECRET_KEY: secret_key
    }
    try:
        company_id = Company.p_col.insert_one(insert_data).inserted_id
    except:
        return None
    return company_id


def logic_enter_company(company_id, rsp):
    """进入企业并更新session"""
    session = Session.p_col.find_one_and_update(
            {Session.ID: g.session_id},
            {
                '$set':{
                    Session.COMPANY_ID: company_id,
                    Session.UPDATE_TIME: datetime.utcnow(),
                    }
                },
            return_document=ReturnDocument.AFTER
            )
    # 更新索引
    update_cookie_session(session, rsp)
