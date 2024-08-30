from flask import Blueprint

api = Blueprint('tag_info', __name__, url_prefix='/tag_info')


@api.route('/ranking_list')
def ranking_list():
    """企业榜单"""
    ...


@api.route('/qualification')
def qualification():
    """企业资质"""
    ...


@api.route('/enterprise_size')
def enterprise_size():
    """企业规模"""
    ...


@api.route('/merchants_tags')
def merchants_tags():
    """商机指标"""
    ...
