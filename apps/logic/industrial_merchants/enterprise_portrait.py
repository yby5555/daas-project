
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
        return 1, {}, result, req_info
    else:
        return 0, Error.GET_DATA_FAIL, None, None


@validate_params_search_by_enterprise
def logic_enterprise_strength(keyword, keyword_type):
    """企业实力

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
    ]

    result = DaasEnterprise.s_col.find_one({keyword_type: keyword}, fields)

    if result:
        # 企业实力分数改成等级
        for key, value in result.pop(DaasEnterprise.Field.enterpriseStrength, {}).items():
            new_key = key.replace('Score', 'Grade')
            if 85 < value <= 100:
                grade = 'S'
            elif 75 < value <= 85:
                grade = 'A'
            elif 60 < value <= 75:
                grade = 'B'
            else:
                grade = 'C'
            result[new_key] = grade

        result['nameId'] = name_id_to_la_id(result.pop(DaasEnterprise.Field._id))
        req_info = {'nameId': result['nameId']}
        return 1, {}, result, req_info
    else:
        return 0, Error.GET_DATA_FAIL, None, None


@validate_params_search_by_enterprise
def logic_relocation_motivation(keyword, keyword_type):
    """迁址动力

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
        DaasEnterprise.Field.relocationMotivationGrade,
        DaasEnterprise.Field.relocationMotivation,
    ]

    result = DaasEnterprise.s_col.find_one({keyword_type: keyword}, fields)

    if result:
        result.update({
            **result.pop(DaasEnterprise.Field.relocationMotivation, {})
        })
        result['nameId'] = name_id_to_la_id(result.pop(DaasEnterprise.Field._id))
        req_info = {'nameId': result['nameId']}
        return 1, {}, result, req_info
    else:
        return 0, Error.GET_DATA_FAIL, None, None


@validate_params_search_by_enterprise
def logic_innovation_ability(keyword, keyword_type):
    """创新能力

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
        DaasEnterprise.Field.innovationAbilityGrade,
        DaasEnterprise.Field.innovationAbility,
    ]

    result = DaasEnterprise.s_col.find_one({keyword_type: keyword}, fields)

    if result:
        result.update({
            **result.pop(DaasEnterprise.Field.innovationAbility, {})
        })
        result['nameId'] = name_id_to_la_id(result.pop(DaasEnterprise.Field._id))
        req_info = {'nameId': result['nameId']}
        return 1, {}, result, req_info
    else:
        return 0, Error.GET_DATA_FAIL, None, None
