
from apps.api_internal import Error
from apps.logic.industrial_merchants import validate_params_search_by_enterprise
from apps.model.industrial_merchants.daas_enterprise import DaasEnterprise
from apps.utils.id_helper import name_id_to_la_id


@validate_params_search_by_enterprise
def logic_enterprise_ratings(keyword, keyword_type):
    """企业评级

    Args:
        keyword (str): 
        keyword_type (str): 
    """
    if keyword_type == 'nameId':
        keyword_type = DaasEnterprise.Field._id

    fields = [
        DaasEnterprise.Field._id,
        DaasEnterprise.Field.name,
        DaasEnterprise.Field.socialCreditCode,
        DaasEnterprise.Field.regNumber,
        DaasEnterprise.Field.enterpriseStrengthGrade,
        DaasEnterprise.Field.enterpriseStrength,
        DaasEnterprise.Field.innovationAbilityGrade,
        DaasEnterprise.Field.innovationAbility,
        DaasEnterprise.Field.relocationMotivationGrade,
        DaasEnterprise.Field.relocationMotivation,
    ]

    result = DaasEnterprise.s_col.find_one({keyword_type: keyword}, fields)

    if result:
        result['nameId'] = name_id_to_la_id(result.pop(DaasEnterprise.Field._id))
        req_info = {'nameId': result['nameId']}
        return 1, None, result, req_info
    else:
        return 0, Error.GET_DATA_FAIL, None, None
