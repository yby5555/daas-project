from http import HTTPStatus

from flask import Blueprint, request

from apps.extensions.flask import jsonify
from apps.logic.api_limit import limiter
from apps.logic.industrial_merchants.enterprise_portrait import logic_enterprise_ratings, logic_enterprise_strength, logic_innovation_ability, logic_relocation_motivation
from apps.logic.permission import sign_auth

api = Blueprint('enterprise_portrait', __name__, url_prefix='/enterprise_portrait')


@api.route('/enterprise_ratings')
@limiter.limit("50 per second")
@sign_auth
def enterprise_ratings():
    """企业评级"""
    keyword = request.args.get('matchKeyword')
    keyword_type = request.args.get('keywordType', default='name')

    code, error, result, req_info = logic_enterprise_ratings(keyword, keyword_type)
    if code != 1:
        return jsonify(stat=0, **error), HTTPStatus.BAD_REQUEST
    return jsonify(stat=1, data=result, reqInfo=req_info), HTTPStatus.OK


@api.route('/enterprise_strength')
@limiter.limit("50 per second")
@sign_auth
def enterprise_strength():
    """企业实力"""
    keyword = request.args.get('matchKeyword')
    keyword_type = request.args.get('keywordType', default='name')

    code, error, result, req_info = logic_enterprise_strength(keyword, keyword_type)
    if code != 1:
        return jsonify(stat=0, **error), HTTPStatus.BAD_REQUEST
    return jsonify(stat=1, data=result, reqInfo=req_info), HTTPStatus.OK


@api.route('/relocation_motivation')
@limiter.limit("50 per second")
@sign_auth
def relocation_motivation():
    """迁址动力"""
    keyword = request.args.get('matchKeyword')
    keyword_type = request.args.get('keywordType', default='name')

    code, error, result, req_info = logic_relocation_motivation(keyword, keyword_type)
    if code != 1:
        return jsonify(stat=0, **error), HTTPStatus.BAD_REQUEST
    return jsonify(stat=1, data=result, reqInfo=req_info), HTTPStatus.OK


@api.route('/innovation_ability')
@limiter.limit("50 per second")
@sign_auth
def innovation_ability():
    """创新能力"""
    keyword = request.args.get('matchKeyword')
    keyword_type = request.args.get('keywordType', default='name')

    code, error, result, req_info = logic_innovation_ability(keyword, keyword_type)
    if code != 1:
        return jsonify(stat=0, **error), HTTPStatus.BAD_REQUEST
    return jsonify(stat=1, data=result, reqInfo=req_info), HTTPStatus.OK
