#!/usr/bin/env python
# -*- coding:utf-8 -*-
"""
    application.py
    ~~~~~~~~~~~~~~~~~~~~~~~
    Description of this file
    
    :author: yatming
    :copyright: (c) 2025, Tungee
    :date created: 2025/7/9
    :python version: 3.6

"""
from apps.api_internal import Error
from apps.model.enterprise.application import Application
from apps.utils.common import format_tungee_image_with_https
from apps.utils.id_helper import la_id_to_name_id, name_id_to_la_id


def logic_get_application_by_name_id(name_id):
    fields = [
        Application.Field.nameId,
        Application.Field._id,
        Application.Field.appOS,
        Application.Field.appDesc,
        Application.Field.appSize,
        Application.Field.appName,
        Application.Field.name,
        Application.Field.address,
        Application.Field.homepage,
        Application.Field.appCopyright,
        Application.Field.appClass,
        Application.Field.appBrief,
        Application.Field.appDownload,
        Application.Field.appPublishRegion,
        Application.Field.appUpgradeTime,
        Application.Field.appSoftImageLinks,
        Application.Field.appRate,
        Application.Field.appRateCount,
        Application.Field.foundTime,
        Application.Field.legalRepresentative,
        Application.Field.socialCreditCode,
        Application.Field.appIcon,
    ]
    name_id = la_id_to_name_id(name_id)
    query = {Application.Field.nameId: name_id}
    cursor = Application.s_col.find(query, fields).sort(
        [(Application.Field.appUpgradeTime, -1), (Application.Field.appRate, -1), ('_id', 1)]
    )
    total = Application.s_col.count_documents(query)
    rtn_data_dict = dict()
    for doc in cursor:
        if rtn_data_dict.get(doc[Application.Field.appName]):
            continue
        doc['nameId'] = name_id_to_la_id(doc['nameId'])
        doc['_id'] = name_id_to_la_id(doc['_id'])
        process_app_soft_img_links(doc)
        process_app_icon(doc)
        process_app_rate(doc)
        rtn_data_dict[doc[Application.Field.appName]] = doc
    rtn_data = list(rtn_data_dict.values())
    if len(rtn_data) <= 100:
        total = len(rtn_data)
    data = {
        'dataList': rtn_data[:100],
        'dataCount': len(rtn_data),
        'dataTotal': total
    }
    if rtn_data:
        return 1, None, data

    return 0, Error.GET_DATA_FAIL, None


def get_application_data_by_id(app_id, fields):
    app_id = la_id_to_name_id(app_id)
    query = {'_id': app_id}
    doc = Application.s_col.find_one(query, fields)
    if doc:
        doc['_id'] = name_id_to_la_id(doc['_id'])
        doc[Application.Field.nameId] = name_id_to_la_id(doc[Application.Field.nameId])
        process_app_icon(doc)
        process_app_soft_img_links(doc)
        process_app_rate(doc)
        return 1, None, doc
    return 0, Error.GET_DATA_FAIL, None


def logic_get_application_overview(app_id):
    fields = [
        Application.Field.appName,
        Application.Field.appStatus,
        Application.Field.appIcon,
        Application.Field.appBrief,
        Application.Field.appRate,
        Application.Field.appRateCount,
        Application.Field.appClass,
        Application.Field.appSize,
        Application.Field.appUpgradeTime,
        Application.Field.appRankings,
        Application.Field.appOS,
        Application.Field.appPublishRegion,
        Application.Field.appUrl,
        Application.Field.nameId,
    ]
    return get_application_data_by_id(app_id, fields)


def logic_get_application_detail(app_id):
    fields = [
        Application.Field.nameId,
        Application.Field._id,
        Application.Field.appOS,
        Application.Field.appDesc,
        Application.Field.appSize,
        Application.Field.appName,
        Application.Field.name,
        Application.Field.address,
        Application.Field.homepage,
        Application.Field.appCopyright,
        Application.Field.appClass,
        Application.Field.appBrief,
        Application.Field.appDownload,
        Application.Field.appPublishRegion,
        Application.Field.appUpgradeTime,
        Application.Field.appSoftImageLinks,
        Application.Field.appRate,
        Application.Field.appRateCount,
        Application.Field.foundTime,
        Application.Field.legalRepresentative,
        Application.Field.socialCreditCode,
        Application.Field.nameId,
        Application.Field.appDownloadCount,
        Application.Field.appPublishTime,
    ]
    return get_application_data_by_id(app_id, fields)


def process_keyword_query_cmd(cmds: list, keyword: str, keyword_type: str):
    if keyword_type == 'unified':
        kw_cmd = list()
        kw_cmd.append({"match_phrase": {Application.Field.appDesc: {"query": keyword}}})
        kw_cmd.append({
            'term': {
                'appName.keyword': {
                    'value': keyword,
                    'boost': 1000
                }
            }
        })
        kw_cmd.append({
            'match_phrase': {
                'appName.short': {
                    'query': keyword,
                    'boost': 100
                }
            }
        })
        kw_cmd.append({
            'match': {
                'appName.short': {
                    'query': keyword,
                    'boost': 1
                }
            }
        })
        keyword_query = {
            'bool': {'should': kw_cmd, 'minimum_should_match': 1}
        }
        cmds.append(keyword_query)
        return
    else:
        cmds.append({"match_phrase": {keyword_type: {"query": keyword}}})
        return


def logic_get_search_sort_command(params: dict):
    """
    没有关键字 有图片优先, 再按appSourceScore进行排序
    """
    _sort = [
        {Application.Field.appUpgradeTime: {'order': 'desc', 'missing': '_last'}},
        {'hasAppSoftImageLinks': {'order': 'desc'}},
        {'appSourceScore': {'order': 'asc'}},
        {Application.Field.appRate: {'order': 'desc', 'missing': '_last'}},
    ]
    if params.get("searchKeyword"):
        _sort.insert(0, {"_score": {"order": "desc"}})

    return _sort


def logic_get_application_search_command(params: dict):
    page = int(params.get("pageIndex", 1))
    page_size = int(params.get("pageSize", 10))
    _from, size = (page - 1) * page_size, page_size
    cmds = list()
    # keyword query
    keyword = params.get('searchKeyword')
    keyword_type = params.get("keywordType", "unified")
    if keyword and keyword_type:
        process_keyword_query_cmd(cmds, keyword, keyword_type)

    # appStatus query
    if Application.Field.appStatus in params:
        appStatus = params.get(Application.Field.appStatus, 0) or 0
        appStatus = int(appStatus)
        if appStatus == 1:
            cmds.append({"term": {Application.Field.appStatus: appStatus}})
        else:
            cmds.append({'bool': {'must_not': {'term': {Application.Field.appStatus: 1}}}})

    # appOS query
    if Application.Field.appOS in params:
        appOS = params.get(Application.Field.appOS)
        cmds.append({"term": {Application.Field.appOS: appOS}})

    # appUpgradeTime query
    if any(["appUpgradeTimeStart" in params, "appUpgradeTimeEnd" in params]):
        appUpgradeTimeStart, appUpgradeTimeEnd = params.get('appUpgradeTimeStart'), params.get('appUpgradeTimeEnd')
        upgrade_time_range_query = {"range": {Application.Field.appUpgradeTime: dict()}}
        if appUpgradeTimeStart:
            upgrade_time_range_query["range"][Application.Field.appUpgradeTime]["gte"] = appUpgradeTimeStart
        if appUpgradeTimeEnd:
            upgrade_time_range_query["range"][Application.Field.appUpgradeTime]["lte"] = appUpgradeTimeEnd
        cmds.append(upgrade_time_range_query)
    # appPublishTime query
    if any(["appPublishTimeStart" in params, "appPublishTimeEnd" in params]):
        appPublishTimeStart, appPublishTimeEnd = params.get('appPublishTimeStart'), params.get('appPublishTimeEnd')
        publish_time_query = {"range": {Application.Field.appPublishTime: dict()}}
        if appPublishTimeStart:
            publish_time_query["range"][Application.Field.appPublishTime]["gte"] = appPublishTimeStart
        if appPublishTimeEnd:
            publish_time_query["range"][Application.Field.appPublishTime]["lte"] = appPublishTimeEnd
        cmds.append(publish_time_query)

    # appDownloadCount query
    if "appDownloadCountMin" in params:
        appDownloadCountMin = int(params.get("appDownloadCountMin"))
        cmds.append({'range': {'%s.min' % Application.Field.appDownloadCount: {'gte': appDownloadCountMin}}})
    if "appDownloadCountMax" in params:
        appDownloadCountMax = int(params.get("appDownloadCountMax"))
        cmds.append({'range': {'%s.max' % Application.Field.appDownloadCount: {'lte': appDownloadCountMax}}})

    # appClass query
    if 'appClass' in params:
        appClass = params.get('appClass')
        should_list = [{'match_phrase': {"%s.%s" % (Application.Field.appClass, _): appClass}}
                       for _ in ['firstClass', 'secondClass']]
        should_query = {'bool': {'should': should_list, 'minimum_should_match': 1}}
        cmds.append(should_query)

    query = {
        'track_total_hits': True,
        'query': {'bool': {'must': cmds}},
        'from': _from,
        'size': size,
        'sort': logic_get_search_sort_command(params)
    }
    return query


def process_app_icon(doc):
    if Application.Field.appIcon in doc:
        icon = doc.pop(Application.Field.appIcon)
        icon = format_tungee_image_with_https('https://tungee-static.oss-cn-shenzhen.aliyuncs.com', icon)
        doc[Application.Field.appIcon] = icon


def process_app_soft_img_links(doc):
    if Application.Field.appSoftImageLinks in doc:
        appSoftImageLinks = doc.get('appSoftImageLinks', [])
        doc['appSoftImageLinks'] = [
            format_tungee_image_with_https('https://tungee-static.oss-cn-shenzhen.aliyuncs.com', _.get('appSoftImage'))
            for _ in appSoftImageLinks if _.get('appSoftImage')
        ]


def process_app_rate(doc):
    """
    对app评分进行处理 对评分进行 *5 超过5分则显示5分
    """
    app_rate = doc.get(Application.Field.appRate)
    if app_rate and isinstance(app_rate, (int, float)):
        app_rate *= 5
        app_rate = app_rate if app_rate <= 5 else 5
        doc[Application.Field.appRate] = round(app_rate, 1)


def tmp_process_rtn_data(total, docs):
    """
    根据appName去重并返回前100条，对total值进行特殊处理
    """
    rtn_data_dict = {}
    for doc in docs:
        if doc[Application.Field.appName] in rtn_data_dict:
            continue
        rtn_data_dict[doc[Application.Field.appName]] = doc
    rtn_data = list(rtn_data_dict.values())
    if len(rtn_data) < 100:
        total = len(rtn_data)
    return total, rtn_data[:100]


def logic_search_application(params):
    query = logic_get_application_search_command(params)

    # todo 临时策略 - 数据还没有对多个app进行融合，需要先获取前500条数据对appName进行去重后返回
    query['from'] = 0
    query['size'] = 500

    fields = [
        Application.Field.appName,
        Application.Field.appIcon,
        Application.Field.name,
        Application.Field.nameId,
        Application.Field.appStatus,
        Application.Field.appOS,
        Application.Field.appUpgradeTime,
        Application.Field.appPublishTime,
        Application.Field.appDownloadCount,
        Application.Field.appClass,
        Application.Field.appSize,
        Application.Field.appDesc,
        Application.Field.appRate,
        Application.Field.appRateCount,
        Application.Field.appRecommendCount,
    ]
    rsp = Application.es_connector.search(query, _source=fields)
    total = rsp['hits']['total']
    hits = rsp['hits']['hits']
    rtn_data = list()
    for doc in hits:
        source = doc['_source']
        _id = name_id_to_la_id(doc['_id'])
        name_id = name_id_to_la_id(source[Application.Field.nameId])
        _tmp_dict = {
            **source,
        }
        _tmp_dict.update({'_id': _id, 'nameId': name_id})
        process_app_icon(_tmp_dict)
        process_app_rate(_tmp_dict)
        rtn_data.append(_tmp_dict)

    # todo 处理临时策略
    total, rtn_data = tmp_process_rtn_data(total, rtn_data)

    if rtn_data:
        return 1, None, {
            'dataList': rtn_data,
            'dataCount': len(rtn_data),
            'dataTotal': total
        }
    return 0, Error.GET_DATA_FAIL, None
