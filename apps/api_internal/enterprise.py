"""
对外企业查询接口
"""

from flask import request, g

from . import api
from ..extensions.flask import jsonify
from ..logic.permission import internal_api_check
from ..logic.tp_api.tungee_paas import PaasApi
from ..model.company import Company


@api.route('/enterprise/search/name', methods=['GET'])
@internal_api_check
def api_enterprise_search_info_by_names():
    """
    ## 企业名称搜索

        GET `/internal_api/enterprise/search/name`

    Params:
    * `enterprise_names` (str) - 企业名称列表
    * `enterprise_code` (str) - 企业证书代码(信用码|注册号)

    Returns:
    * `stat` (int) 返回结果, 1=成功,0=失败
    * `err_msg` (str) *optional* 业务错误信息
    * `total_count` (int) 结果总数
    * `enterprise_list` (list of dict) 企业列表
        * `name` (str) 企业名称
        * `socialCreditCode` (str) - 统一社会信号代码

    ---
    """
    names_str = request.args.get('enterprise_names', '')
    enterprise_code = request.args.get('enterprise_code', '')
    company = Company.s_col.find_one(g.company_id)
    if not company:
        return jsonify(stat=0, err_msg='企业信息异常'), 400

    if not names_str and not enterprise_code:
        return jsonify(stat=0, err_msg='缺少要搜索的企业参数'), 400

    resp = PaasApi.search_enterprise_names(
            company[Company.SECRET_ID], 
            company[Company.SECRET_KEY], 
            names_str, 
            enterprise_code
            )
    if 'enterprise_list' not in resp:
        return jsonify(stat=0, err_msg=resp['err_msg']), 400

    total_count = resp['total']
    enterprise_list = list()
    for i in resp['enterprise_list']:
        enterprise_list.append(
                {
                    'name': i.get('name', ''),
                    'socialCreditCode': i.get('socialCreditCode', '')
                    }
                )
    return jsonify(stat=1, total_count=total_count, enterprise_list=enterprise_list), 200
