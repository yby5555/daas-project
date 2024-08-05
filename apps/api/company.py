"""
企业相关接口
"""
from datetime import datetime
from flask import g, request, make_response
from . import api
from ..logic.permission import user_check
from ..logic.company import logic_enter_company
from ..extensions.flask import jsonify
from ..model.company import Company
from ..model.company_user import CompanyUser

@api.route('/company/enter', methods=['POST'])
@user_check
def enter_company():
    """
    ## 进入企业

        POST '/api/company/enter'

    Params:
    * `company_id` (str)

    Returns:

    ---
    """
    company_id = request.form['company_id']

    company_user = CompanyUser.s_col.find_one(
        {
            CompanyUser.INDI_USER_ID: g.indi_user_id,
            CompanyUser.COMPANY_ID: company_id,
            CompanyUser.STATUS: CompanyUser.Status.NORMAL
        }
    )
    if not company_user:
        return jsonify(msg='找不到用户'), 400

    company = Company.s_col.find_one(
        {Company.ID: company_id}
    )
    if not company:
        return jsonify(msg='找不到公司'), 400
    if company[Company.STATUS] != Company.Status.NORMAL:
        return jsonify(msg='公司被禁用'), 400

    rsp = make_response(jsonify(stat=1), 200)
    logic_enter_company(company_id, rsp)
    # 更新记录
    CompanyUser.p_col.update_one(
            {CompanyUser.ID: company_user[CompanyUser.ID]},
            {'$set': {CompanyUser.LAST_ENTER_TIME: datetime.utcnow()}}
            )

    return rsp
