#!/usr/bin/env python
# -*- coding:utf-8 -*-
"""
    Description: 下载中心
    :author: LiYouJia
    :copyright: (c) 2023, Tungee
    :date created: 2023-11-24
    :python version: 3.7
"""
from apps.api import api
from apps.logic.permission import login_check
from apps.utils.common import ujsonify


@api.route('/download/task-list', methods=['POST'])
@login_check
def get_download_file_list():
    """
    ## 下载文件列表
        POST `/api/download/task-list`

    Params:
    * `taskFrom` (int) - 发起任务的来源模块\
        * `0` - 企业查询
        * `1` - 产业查询
        * `2` - 智能招商
        * `3` - 入园企业
    * `taskCreateTimeRange` (json) - 结束时间戳，毫秒 {"min":"", max:""}
    * `taskStatus` (int) - 任务状态
        * `0` - 生产中
        * `1` - 已生成
    * `taskCreators` (string) - 导出人范围。多个导出人id，逗号分隔

    Returns：
    * `stat` (int) - 状态 1为成功
    * `total` (int) - 列表总数
    * `data` (list of dict) - 导出任务列表
        * `taskId` (string) - 任务id
        * `taskFrom` (string) - 导出模块
        * `taskName` (string) - 导出任务名称
        * `taskStatus` (string) - 导出状态
        * `taskCreator` (string) - 导出人
        * `taskCreateTime` (string) - 导出时间
        * `url` (string) - 导出链接
    """

    return ujsonify(stat=1, total=0, data=list()), 200

