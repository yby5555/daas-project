#!/usr/bin/env python
# -*- coding:utf-8 -*-
"""
    website_detail.py
    ~~~~~~~~~~~~~~~~~~~~~~~
    Description of this file
    
    :author: yatming
    :copyright: (c) 2025, Tungee
    :date created: 2025/7/23
    :python version: 3.6

"""
from apps.api_internal import Error
from apps.configs.cloud_service_config import CLOUD_SERVICE_ICON_MAP
from apps.model.website.ip_detail import IpDetail
from apps.model.website.website_detail import WebsiteDetail
from apps.utils.common import format_tungee_image_with_https
from apps.utils.id_helper import la_id_to_name_id, name_id_to_la_id


def process_site_icon(doc):
    if WebsiteDetail.Field.siteIcon in doc:
        icon = doc[WebsiteDetail.Field.siteIcon]
        doc[WebsiteDetail.Field.siteIcon] = format_tungee_image_with_https(
            'https://tungee-static.oss-cn-shenzhen.aliyuncs.com', icon
        )

    if WebsiteDetail.Field.mainDomainIcon in doc:
        main_domain_icon = doc[WebsiteDetail.Field.mainDomainIcon]
        doc[WebsiteDetail.Field.mainDomainIcon] = format_tungee_image_with_https(
            'https://tungee-static.oss-cn-shenzhen.aliyuncs.com', main_domain_icon
        )


def process_cloud_service_list(cloud_services_list):
    rtn_data = list()
    if cloud_services_list:
        for service in cloud_services_list:
            doc = {
                "ipCloudService": service,
                "ipRegionIcon": CLOUD_SERVICE_ICON_MAP.get(service)
            }
            rtn_data.append(doc)

    return rtn_data


def logic_get_website_cname_list(_id, is_sub_domain):
    _id = la_id_to_name_id(_id)
    fields = [WebsiteDetail.Field.sdCnames, WebsiteDetail.Field.domain]
    rtn_data = list()
    # 从es获取subSiteList
    rsp = WebsiteDetail.es_connector.get(_id)
    if rsp:
        source = rsp.get("_source")
        domain = source.get(WebsiteDetail.Field.domain)
        sub_site_list = source.get("subSiteList") or list()
        # 有过滤条件
        if isinstance(is_sub_domain, int):
            # 查询子域名的cname
            if is_sub_domain:
                if not sub_site_list:
                    return 1, None, {'cnameList': [], 'cnameCount': 0}
                query = {WebsiteDetail.Field.domain: {"$in": sub_site_list}}
            # 查询主域名cname
            else:
                query = {WebsiteDetail.Field.domain: domain}
        else:
            # 查询所有
            query = {WebsiteDetail.Field.domain: {"$in": sub_site_list + [domain]}}
        cursor = WebsiteDetail.s_col.find(query, fields)
        for _d in cursor:
            cname_list = _d.get(WebsiteDetail.Field.sdCnames) or list()
            for cname in cname_list:
                doc = {
                    "cname": cname.get("cname"),
                    "ip": cname.get("ip"),
                    "domain": _d.get(WebsiteDetail.Field.domain),
                    "isSubDomain": int(not _d[WebsiteDetail.Field.isMainDomain]),
                    "cdn": cname.get("cdn")
                }
                rtn_data.append(doc)
        return 1, None, {
            'cnameList': rtn_data,
            'cnameCount': len(rtn_data)
        }

    return 0, Error.GET_DATA_FAIL, None


def logic_get_website_detail(_id):
    fields = [
        WebsiteDetail.Field.domain,
        WebsiteDetail.Field.siteName,
        WebsiteDetail.Field.siteIcon,
        WebsiteDetail.Field.siteIconLink,
        WebsiteDetail.Field.subSiteNumber,
        WebsiteDetail.Field.filingEntity,
        WebsiteDetail.Field.nameId,
        WebsiteDetail.Field.lastTraffic,
        WebsiteDetail.Field.siteSeoFlowScale,
        WebsiteDetail.Field.filingAuditTime,
        WebsiteDetail.Field.icpEntityRecord,
        WebsiteDetail.Field.websiteRecord,
    ]
    _id = la_id_to_name_id(_id)
    query = {
        '_id': _id
    }
    doc = WebsiteDetail.s_col.find_one(query, fields)
    if doc:
        process_site_icon(doc)
        return 1, None, doc
    return 0, Error.GET_DATA_FAIL, None


def _process_website_ip_info(website, ip_cursor):
    ip_list = list(ip_cursor)
    domestic_ip_count, overseas_ip_number = 0, 0
    ipDomesticRegionList, ipOverseasRegionList = list(), list()
    ipDomesticCloudServiceList, ipOverseasCloudServiceList = list(), list()
    for doc in ip_list:
        ip_region = doc.get(IpDetail.Field.ipRegion)
        if ip_region:
            if ip_region.get('country') == '中国' and ip_region.get('province') not in ['香港', '澳门', '台湾']:
                ipCloudService = doc.get("ipCloudService")
                ipDomesticCloudServiceList.append(ipCloudService)
                domestic_ip_count += 1
                ipDomesticRegionList.append(ip_region.get('province'))
            elif ip_region.get('country') != '中国' or ip_region.get('province') in ['香港', '澳门', '台湾']:
                ipCloudService = doc.get('ipCloudService')
                ipOverseasCloudServiceList.append(ipCloudService)
                overseas_ip_number += 1
                region = ip_region.get('country') if ip_region.get('country') != '中国' else ip_region.get('province')
                ipOverseasRegionList.append(region)

    # 去重
    ipDomesticRegionList = list(set(ipDomesticRegionList))
    ipOverseasRegionList = list(set(ipOverseasRegionList))
    ipDomesticCloudServiceList = process_cloud_service_list(list(set(ipDomesticCloudServiceList)))
    ipOverseasCloudServiceList = process_cloud_service_list(list(set(ipOverseasCloudServiceList)))
    website['ipDomesticRegionList'] = ipDomesticRegionList
    website['ipOverseasRegionList'] = ipOverseasRegionList
    website['ipDomesticRegionList'] = ipDomesticRegionList
    website['ipOverseasRegionList'] = ipOverseasRegionList
    website['ipDomesticCloudServiceCount'] = len(ipDomesticCloudServiceList)
    website['ipDomesticCloudServiceList'] = ipDomesticCloudServiceList
    website['ipOverseasCloudServiceCount'] = len(ipOverseasCloudServiceList)
    website['ipOverseasCloudServiceList'] = ipOverseasCloudServiceList

    return


def logic_get_website_overview(_id):
    _id = la_id_to_name_id(_id)
    website_fields = [
        WebsiteDetail.Field.subSiteNumber,
        WebsiteDetail.Field.lastTraffic,
        WebsiteDetail.Field.siteSeoFlowScale,
        WebsiteDetail.Field.domain
    ]
    website = WebsiteDetail.s_col.find_one({"_id": _id}, website_fields)
    if not website:
        return 0, Error.GET_DATA_FAIL, None
    if not website.get(WebsiteDetail.Field.domain):
        return 0, Error.GET_DATA_FAIL, None
    process_site_icon(website)
    ip_query = {
        IpDetail.Field.domain: website[WebsiteDetail.Field.domain]
    }
    ip_fields = [
        IpDetail.Field.ipRegion,
        IpDetail.Field.ipCloudService,
        IpDetail.Field.ipCloudServiceLabel,
        IpDetail.Field.ipCloudServiceType,
    ]
    ip_cursor = IpDetail.s_col.find(ip_query, ip_fields)
    ip_count = IpDetail.s_col.count_documents(ip_query)
    website['ipCount'] = ip_count
    _process_website_ip_info(website, ip_cursor)
    return 1, None, website


def _get_sort_cmd(params):
    cmd = [
        {'_score': {'order': 'desc'}}
    ]
    return cmd


def process_website_keyword_params(keyword, keyword_type, must_list):
    # domain_search
    domain_search_list = list()
    domain_search_list.append({
        "term": {
            "domain.full": {
                "value": keyword,
                "boost": 200
            }
        }
    })
    domain_search_list.append({
        "match": {
            "domain.standard": {
                "query": keyword,
                "boost": 10
            }
        }
    })
    domain_search_list.append({
        "match_phrase": {
            "domain.short": {
                "query": keyword,
                "boost": 5
            }
        }
    })
    domain_search_list.append({
        "term": {
            "subSiteList.full": {
                "value": keyword,
                "boost": 200
            }
        }
    })
    domain_search_list.append({
        "match": {
            "subSiteList.standard": {
                "query": keyword,
                "boost": 10
            }
        }
    })
    domain_search_list.append({
        "match_phrase": {
            "subSiteList.short": {
                "query": keyword,
                "boost": 5
            }
        }
    })

    # siteName_search
    site_name_search_list = list()
    site_name_search_list.append({
        "term": {
            "siteName.keyword": {
                "value": keyword,
                "boost": 200
            }
        }
    })
    site_name_search_list.append({
        "match_phrase": {
            "siteName.short": {
                "query": keyword,
                "boost": 5
            }
        }
    })

    cmd_list = list()
    if keyword_type == 'sdTitle':
        cmd_list = site_name_search_list
    elif keyword_type == 'domain':
        cmd_list = domain_search_list
    else:
        cmd_list = domain_search_list + site_name_search_list
    if cmd_list:
        should_query = {'bool': {'should': cmd_list, 'minium_should_match': 1}}
        must_list.append(should_query)
    return


def logic_get_website_query(params):
    page = int(params.get("pageIndex", 1))
    page_size = int(params.get("pageSize", 10))
    _from, size = (page - 1) * page_size, page_size
    must_list = list()
    # 解析params填充must_list
    if "filingAuditTimeStart" in params and params.get("filingAuditTimeStart"):
        must_list.append({"range": {WebsiteDetail.Field.filingAuditTime: {"gte": params['filingAuditTimeStart']}}})
    if "filingAuditTimeEnd" in params and params.get("filingAuditTimeEnd"):
        must_list.append({"range": {WebsiteDetail.Field.filingAuditTime: {"$lte": params['filingAuditTimeEnd']}}})
    if "seoScale" in params and params.get("seoScale"):
        must_list.append({"term": {WebsiteDetail.Field.siteSeoFlowScale: params['seoScale']}})
    if params.get('filingEntity'):
        should_list = list()
        should_list.append({"term": {"filingEntity.keyword": {'value': params['filingEntity'], 'boost': 100}}})
        should_list.append({'match_phrase': {"filingEntity.short": {
            "query": params['filingEntity'],
            "boost": 2
        }}})
        must_list.append({
            'bool': should_list, 'minimum_should_match': 1
        })
    if params.get("websiteRecord"):
        must_list.append({"match_phrase": {WebsiteDetail.Field.websiteRecord: params['websiteRecord']}})
    keyword, keyword_type = params.get("searchKeyword"), params.get("keywordType")
    # 对剑关键词查询的逻辑
    process_website_keyword_params(keyword, keyword_type, must_list)
    query = {
        'query': {'bool': must_list},
        'track_total_hits': True,
        'from': _from,
        'size': size,
        'sort': _get_sort_cmd(params)
    }
    return query


def logic_search_website(params):
    search_query = logic_get_website_query(params)
    fields = [
        WebsiteDetail.Field.domain,
        WebsiteDetail.Field.siteName,
        WebsiteDetail.Field.siteIcon,
        WebsiteDetail.Field.siteIconLink,
        WebsiteDetail.Field.subSiteNumber,
        WebsiteDetail.Field.filingEntity,
        WebsiteDetail.Field.nameId,
        WebsiteDetail.Field.lastTraffic,
        WebsiteDetail.Field.siteSeoFlowScale,
        WebsiteDetail.Field.filingAuditTime,
        WebsiteDetail.Field.icpEntityRecord,
        WebsiteDetail.Field.websiteRecord,
        "subSiteList"
    ]

    rsp = WebsiteDetail.es_connector.search(search_query, _source=fields)
    total = rsp['hits']['total']['value']
    hits = rsp['hits']['hits']
    rtn_data = list()
    for doc in hits:
        source = doc['_source']
        _id = name_id_to_la_id(doc['_id'])
        name_id = name_id_to_la_id(source[WebsiteDetail.Field.nameId])
        _tmp_dict = {
            **source,
        }
        _tmp_dict.update({'_id': _id, 'nameId': name_id})
        process_site_icon(_tmp_dict)
        rtn_data.append(_tmp_dict)
    if rtn_data:
        return 1, None, {
            'dataList': rtn_data,
            'dataCount': len(rtn_data),
            'dataTotal': total
        }
    return 0, Error.GET_DATA_FAIL, None


def logic_get_website_ip_list(_id, ip_region_type, ip_region, ip_cloud_service_label, ip_cloud_service_type):
    _id = la_id_to_name_id(_id)
    rsp = WebsiteDetail.es_connector.get(_id)
    if rsp:
        source = rsp.get("_source")
        domain = source.get(WebsiteDetail.Field.domain)
        sub_domain_list = source.get("subSiteList") or list()
        domain_list = sub_domain_list + [domain]
        ip_query = {IpDetail.Field.domain: {"$in": domain_list}}
        and_list = list()
        if ip_region:
            and_list.append({"ipRegion.country": {"$regex": ".*%s.*" % ip_region}})
            and_list.append({"ipRegion.province": {"$regex": ".*%s.*" % ip_region}})
        if ip_cloud_service_label:
            and_list.append({IpDetail.Field.ipCloudServiceLabel: {"$regex": ".*%s.*" % ip_cloud_service_label}})
        if ip_cloud_service_type:
            and_list.append({IpDetail.Field.ipCloudServiceType: {"$regex": ".*%s.*" % ip_cloud_service_type}})
        if ip_region_type:
            if ip_region_type == '中国大陆':
                # ip_region.get('country') == '中国' and ip_region.get('province') not in ['香港', '澳门', '台湾']
                and_list.append({"ipRegion.country": "中国", "ipRegion.province": {"$nin": ['香港', '澳门', '台湾']}})
            elif ip_region_type == '海外地区':
                # ip_region.get('country') != '中国' or ip_region.get('province') in ['香港', '澳门', '台湾']:
                and_list.append({"$or": [{"ipRegion.country": {"$ne": "中国"}},
                                         {"ipRegion.province": {"$in": ['香港', '澳门', '台湾']}}]})

        if and_list:
            ip_query['$and'] = and_list

        total = IpDetail.s_col.count_documents(ip_query)
        cursor = IpDetail.s_col.find(ip_query)
        rtn_data = list()
        for doc in cursor:
            _ip_could_service = doc.get(IpDetail.Field.ipCloudService)
            _ip_reg_type = '未知'
            _ip_region = doc.get(IpDetail.Field.ipRegion) or dict()
            if _ip_region.get('country') == '中国' and _ip_region.get('province') not in ['香港', '澳门', '台湾']:
                _ip_reg_type = '中国大陆'
            elif _ip_region.get('country') != '中国' or _ip_region.get('province') in ['香港', '澳门', '台湾']:
                _ip_reg_type = '海外地区'
            tmp_doc = {
                "ip": doc['ip'],
                "domain": doc[IpDetail.Field.domain],
                "ipRegion": _ip_region,
                "ipRegionType": _ip_reg_type,
                "ipCloudService": _ip_could_service,
                "ipCloudServiceLabel": doc.get(IpDetail.Field.ipCloudServiceLabel),
                "ipCloudServiceIcon": CLOUD_SERVICE_ICON_MAP.get(_ip_could_service),
                "ipCloudServiceType": doc.get(IpDetail.Field.ipCloudServiceType),
                "ipLngAndLat": doc.get(IpDetail.Field.ipLngAndLat),
                "ipCityCode": doc.get(IpDetail.Field.ipCityCode),
                "ipIspCode": doc.get(IpDetail.Field.ipIspCode)
            }
            rtn_data.append(tmp_doc)

        return 1, None, {
            'ipList': rtn_data,
            'ipCount': total
        }

    return 0, Error.GET_DATA_FAIL, None


def _get_ip_region_stat(domain_list, overseas=0):
    if overseas == 1:
        region_query = {
            '$or': [
                {
                    '$and': [
                        {'ipRegion.country': {'$exists': True}},
                        {'ipRegion.country': {'$ne': '中国'}}
                    ]
                },
                {'ipRegion.province': {'$in': ['香港', '澳门', '台湾']}}
            ]
        }

    else:
        region_query = {
            'ipRegion.country': '中国',
            'ipRegion.province': {'$nin': ['香港', '澳门', '台湾']}
        }

    pipeline = [
        {
            '$match': {
                'domain': {"$in": domain_list},
                **region_query
            }
        },
        {
            '$facet': {
                'grouped_data': [
                    {
                        '$group': {
                            '_id': {
                                '$ifNull': [
                                    '$ipRegion.province',
                                    {'$ifNull': ['$ipRegion.value', '未知']}  # 如果 province 不存在，检查 value
                                ]
                            },
                            'ipNumber': {'$sum': 1}
                        }
                    },
                    {
                        '$sort': {
                            'ipNumber': -1
                        }
                    }
                ],
                'total': [
                    {
                        '$group': {
                            '_id': None,
                            'total': {'$sum': 1}
                        }
                    }
                ]
            }
        }
    ]
    result = list(IpDetail.s_col.aggregate(pipeline))[0]
    ip_total = result['total'][0]['total'] if result['total'] else 0
    for _ in result['grouped_data']:
        _['ipRatio'] = _.get('ipNumber') / ip_total
    return result['grouped_data']


def _get_ip_service_stats(domain_list, overseas=0):
    # 判断是否境外规则
    if overseas == 1:
        region_query = {
            '$or': [
                {
                    '$and': [
                        {'ipRegion.country': {'$exists': True}},
                        {'ipRegion.country': {'$ne': '中国'}}
                    ]
                },
                {'ipRegion.province': {'$in': ['香港', '澳门', '台湾']}}
            ]
        }

    else:
        region_query = {
            'ipRegion.country': '中国',
            'ipRegion.province': {'$nin': ['香港', '澳门', '台湾']}
        }
    pipeline = [
        {
            '$match': {
                'domain': {"$in": domain_list},
                'ipCloudService': {'$exists': True},
                **region_query
            }
        },
        {
            '$facet': {
                'grouped_data': [
                    {
                        '$group': {
                            '_id': {
                                '$ifNull': ['$ipCloudServiceLabel', '未知']  # 如果 $ipCloudServiceLabel不存在，则使用 '未知'
                            },
                            'ipNumber': {'$sum': 1}
                        }
                    },
                    {
                        '$sort': {
                            'ipNumber': -1
                        }
                    }
                ],
                'total': [
                    {
                        '$group': {
                            '_id': None,
                            'total': {'$sum': 1}
                        }
                    }
                ]
            }
        }
    ]
    result = list(IpDetail.s_col.aggregate(pipeline))[0]
    ip_total = result['total'][0]['total'] if result['total'] else 0
    for _ in result['grouped_data']:
        _['ipRatio'] = _.get('ipNumber') / ip_total
    return result['grouped_data']


def logic_get_ip_stat_result(_id):
    _id = la_id_to_name_id(_id)
    rsp = WebsiteDetail.es_connector.get(_id)
    if rsp:
        source = rsp.get("_source")
        domain = source.get(WebsiteDetail.Field.domain)
        sub_site_list = source.get("subSiteList") or list()
        domain_list = sub_site_list + [domain]
        ipDomesticRegionStats = _get_ip_region_stat(domain_list)
        ipOverseasRegionStats = _get_ip_region_stat(domain_list, 1)
        ipDomesticCloudServiceStats = _get_ip_region_stat(domain_list)
        ipOverseasCloudServiceStats = _get_ip_region_stat(domain_list, 1)
        return 1, None, {
            'ipDomesticRegionStats': ipDomesticRegionStats,
            'ipOverseasRegionStats': ipOverseasRegionStats,
            'ipDomesticCloudServiceStats': ipDomesticCloudServiceStats,
            'ipOverseasCloudServiceStats': ipOverseasCloudServiceStats,
        }

    return 0, Error.GET_DATA_FAIL, None
