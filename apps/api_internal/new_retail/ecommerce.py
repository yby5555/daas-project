"""电商模块"""

from http import HTTPStatus

from flask import Blueprint, request

from apps.extensions.flask import jsonify
from apps.logic.api_limit import limiter
from apps.logic.new_retail.ecommerce import (
    logic_get_ecommerce_store_reviews, logic_get_enterprise_cumulative_sales,
    logic_get_enterprise_monthly_sales, logic_get_enterprise_store_details,
    logic_get_store_basic_info, logic_get_store_cumulative_sales,
    logic_get_store_monthly_sales, logic_get_store_sales_brand,
    logic_get_store_top50_items)
from apps.logic.permission import sign_auth

api = Blueprint('ecommerce', __name__, url_prefix='/ecommerce')


@api.route("/enterprise_store_details")
@limiter.limit("50 per second")
@sign_auth
def get_enterprise_store_details():
    """
    企业店铺明细
    """
    keyword = request.args.get('matchKeyword', default="")
    keyword_type = request.args.get('keywordType', default='name')
    stats_month = request.args.get('statsMonth', default="")
    
    code, error, result, req_info = logic_get_enterprise_store_details(keyword, keyword_type, stats_month)

    if code != 1:
        return jsonify(stat=0, **error), HTTPStatus.BAD_REQUEST
    return jsonify(stat=1, data=result, reqInfo=req_info), HTTPStatus.OK


@api.route("/enterprise_monthly_sales")
@limiter.limit("50 per second")
@sign_auth
def get_enterprise_monthly_sales():
    """
    企业月销售情况
    """
    keyword = request.args.get('matchKeyword', default="")
    keyword_type = request.args.get('keywordType', default='name')
    stats_month = request.args.get('statsMonth', default="")
    
    code, error, result, req_info = logic_get_enterprise_monthly_sales(keyword, keyword_type, stats_month)

    if code != 1:
        return jsonify(stat=0, **error), HTTPStatus.BAD_REQUEST
    return jsonify(stat=1, data=result, reqInfo=req_info), HTTPStatus.OK


@api.route("/enterprise_cumulative_sales")
@limiter.limit("50 per second")
@sign_auth
def get_enterprise_cumulative_sales():
    """
    企业累计销售情况
    """
    keyword = request.args.get('matchKeyword', default="")
    keyword_type = request.args.get('keywordType', default='name')
    stats_month = request.args.get('statsMonth', default="")
    
    code, error, result, req_info = logic_get_enterprise_cumulative_sales(keyword, keyword_type, stats_month)

    if code != 1:
        return jsonify(stat=0, **error), HTTPStatus.BAD_REQUEST
    return jsonify(stat=1, data=result, reqInfo=req_info), HTTPStatus.OK


@api.route("/store_basic_info")
@limiter.limit("50 per second")
@sign_auth
def get_store_basic_info():
    """
    店铺基本信息
    """
    platform = request.args.get('platform', default="")
    shop_id = request.args.get('shopId', default="")
    shop_name = request.args.get('shopName', default="")
    stats_month = request.args.get('statsMonth', default="")

    code, error, result, req_info = logic_get_store_basic_info(platform, shop_id, shop_name, stats_month)

    if code != 1:
        return jsonify(stat=0, **error), HTTPStatus.BAD_REQUEST
    return jsonify(stat=1, data=result, reqInfo=req_info), HTTPStatus.OK


@api.route("/store_monthly_sales")
@limiter.limit("50 per second")
@sign_auth
def get_store_monthly_sales():
    """
    店铺月销售情况
    """
    platform = request.args.get('platform', default="")
    shop_id = request.args.get('shopId', default="")
    stats_month = request.args.get('statsMonth', default="")

    code, error, result, req_info = logic_get_store_monthly_sales(platform, shop_id, stats_month)

    if code != 1:
        return jsonify(stat=0, **error), HTTPStatus.BAD_REQUEST
    return jsonify(stat=1, data=result, reqInfo=req_info), HTTPStatus.OK


@api.route("/store_cumulative_sales")
@limiter.limit("50 per second")
@sign_auth
def get_store_cumulative_sales():
    """
    店铺累计销售情况
    """
    platform = request.args.get('platform', default="")
    shop_id = request.args.get('shopId', default="")
    stats_month = request.args.get('statsMonth', default="")

    code, error, result, req_info = logic_get_store_cumulative_sales(platform, shop_id, stats_month)

    if code != 1:
        return jsonify(stat=0, **error), HTTPStatus.BAD_REQUEST
    return jsonify(stat=1, data=result, reqInfo=req_info), HTTPStatus.OK


@api.route("/ecommerce_store_reviews")
@limiter.limit("50 per second")
@sign_auth
def get_ecommerce_store_reviews():
    """
    店铺评价信息
    """
    platform = request.args.get('platform', default="")
    shop_id = request.args.get('shopId', default="")
    stats_month = request.args.get('statsMonth', default="")

    code, error, result, req_info = logic_get_ecommerce_store_reviews(platform, shop_id, stats_month)

    if code != 1:
        return jsonify(stat=0, **error), HTTPStatus.BAD_REQUEST
    return jsonify(stat=1, data=result, reqInfo=req_info), HTTPStatus.OK


@api.route("/store_top50_items")
@limiter.limit("50 per second")
@sign_auth
def get_store_top50_items():
    """
    店铺评价信息
    """
    platform = request.args.get('platform', default="")
    shop_id = request.args.get('shopId', default="")
    stats_month = request.args.get('statsMonth', default="")

    code, error, result, req_info = logic_get_store_top50_items(platform, shop_id, stats_month)

    if code != 1:
        return jsonify(stat=0, **error), HTTPStatus.BAD_REQUEST
    return jsonify(stat=1, data=result, reqInfo=req_info), HTTPStatus.OK


@api.route("/store_sales_brand")
@limiter.limit("50 per second")
@sign_auth
def get_store_sales_brand():
    """
    店铺品牌信息
    """
    platform = request.args.get('platform', default="")
    shop_id = request.args.get('shopId', default="")
    stats_month = request.args.get('statsMonth', default="")

    code, error, result, req_info = logic_get_store_sales_brand(platform, shop_id, stats_month)

    if code != 1:
        return jsonify(stat=0, **error), HTTPStatus.BAD_REQUEST
    return jsonify(stat=1, data=result, reqInfo=req_info), HTTPStatus.OK
