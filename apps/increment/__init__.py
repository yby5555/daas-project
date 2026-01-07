#!/usr/bin/env python
# -*- coding:utf-8 -*-
"""
    __init__.py.py
    ~~~~~~~~~~~~~~~~~~~~~~~
    增量模块
    
    :author: yatming
    :copyright: (c) 2025, Tungee
    :date created: 2025/8/7
    :python version: 3.6

"""
from apps.increment.recruiting.processor import RecruitingProcessor
from apps.increment.research_report.processor import ResearchReportProcessor


class IncrementTypes(object):
    recruiting = 'recruiting'
    research_report = 'research_report'


ENABLED_INCREMENT_TYPES = {
    IncrementTypes.recruiting,
    IncrementTypes.research_report,
}

PROCESS_MAP = {
    IncrementTypes.recruiting: RecruitingProcessor,
    IncrementTypes.research_report: ResearchReportProcessor,
}
