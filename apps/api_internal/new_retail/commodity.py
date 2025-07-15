# -*- coding: utf-8 -*-
"""
    commodity.py
    ~~~~~~~
    
    
    
    :author: YangYongKeng
    :copyright: (c) 2025, Tungee
    :date created: 2025-07-09
    :python version: 3.6
"""
from http import HTTPStatus

from flask import Blueprint, request

from apps.extensions.flask import jsonify
from apps.logic.api_limit import limiter
from apps.logic.new_retail.commodity import logic_commodity_details, logic_commodity_search, logic_manufacturer_commodities
from apps.logic.permission import sign_auth
from apps.model.new_retail.commodity import Commodity

api = Blueprint('commodity', __name__, url_prefix='/commodity')



@api.route("/search", methods=['POST'])
@limiter.limit("50 per second")
@sign_auth
def search():
    """
    商品搜索
    """
    search_keyword = request.form.get('searchKeyword', default="")
    keyword_type = request.form.get('keywordType', default='unified')
    page_index = request.form.get('pageIndex', default=1, type=int)
    page_size = request.form.get('pageSize', default=10, type=int)

    query_field = {
        Commodity.Field.commodityName: request.form.get('commodityName', default=''),
        Commodity.Field.commodityCode: request.form.get('commodityCode', default=''),
        Commodity.Field.commodityGPCPathList: request.form.getlist('commodityGPCPathList'),
        'GPCFirstClassCode': request.form.get('GPCFirstClassCode', default=''),
        'GPCSecondClassCode': request.form.get('GPCSecondClassCode', default=''),
        'GPCThirdClassCode': request.form.get('GPCThirdClassCode', default=''),
        'GPCFourthClassCode': request.form.get('GPCFourthClassCode', default=''),
        Commodity.Field.commodityManufacturer: request.form.get('commodityManufacturer', default=""),
        Commodity.Field.commodityBrand: request.form.get('commodityBrand', default=""),
        Commodity.Field.commodityOriginCountry: request.form.get('commodityOriginCountry', default=""),
        Commodity.Field.commodityCompanyListedDate: (
            request.form.get('commodityCompanyListedDateStart', default=""),
            request.form.get('commodityCompanyListedDateEnd', default=""),
        )
    }
    
    code, error, result = logic_commodity_search(search_keyword, keyword_type, query_field, page_index, page_size)

    if code != 1:
        return jsonify(stat=0, **error), HTTPStatus.BAD_REQUEST
    return jsonify(stat=1, data=result), HTTPStatus.OK


@api.route('/commodity-details/<commodity_id>')
@limiter.limit("50 per second")
@sign_auth
def commodity_details(commodity_id):
    """商品详情页

    Args:
        commodity_id (str): 商品id
    """
    code, error, result, req_info = logic_commodity_details(commodity_id)
    if code != 1:
        return jsonify(stat=0, **error), HTTPStatus.BAD_REQUEST
    return jsonify(stat=1, data=result, reqInfo=req_info), HTTPStatus.OK


@api.route('/manufacturer_commodities')
@limiter.limit("50 per second")
@sign_auth
def manufacturer_commodities():
    """商品详情页

    Args:
        commodity_id (str): 商品id
    """
    name_id = request.args.get('nameId', default="")
    page_index = request.args.get('pageIndex', default=1, type=int)
    page_size = request.args.get('pageSize', default=5, type=int)

    code, error, result, req_info = logic_manufacturer_commodities(name_id, page_index, page_size)
    if code != 1:
        return jsonify(stat=0, **error), HTTPStatus.BAD_REQUEST
    return jsonify(stat=1, data=result, reqInfo=req_info), HTTPStatus.OK

