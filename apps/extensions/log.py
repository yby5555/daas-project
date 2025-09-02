# -*- coding: utf-8 -*-
# @Time    : 2022/1/13 15:25
# @Author  : ziggy
# @File    : log.py
import logging.config

from ..configs import node_configs
from ..utils.logger import Logger

__all__ = ['logger']

LOG_DIR = node_configs['log.log_path']
# handler 类
LOG_HANDLER = 'apps.utils.logger.ConcurrentTimedRotatingFileHandler'
# formatter 类
VERBOSE_FILE_FORMATTER = 'apps.utils.logger.FileFormatter'

LOGGING_CONF = {
    'version': 1,
    'disable_existing_loggers': False,
    'formatters': {
        'verbose': {
            'class': VERBOSE_FILE_FORMATTER,
        },
        # 'simple': {
        #     'format': '%(levelname)s %(message)s'
        # },
        # 'csv': {
        #     'format': '%(levelname)s,%(asctime)s,%(message)s'
        # },
    },
    'handlers': {
        'console': {
            'level': 'DEBUG',
            'class': 'logging.StreamHandler',
            'formatter': 'verbose',
        },
        'default': {
            'level': 'INFO',
            'class': LOG_HANDLER,
            'formatter': 'verbose',
            'filename': LOG_DIR + 'default.log',
            'when': 'midnight',
            'interval': 1,
            'backupCount': 360,
        },
        'error': {
            'level': 'INFO',
            'class': LOG_HANDLER,
            'formatter': 'verbose',
            'filename': LOG_DIR + 'error.log',
            'when': 'midnight',
            'interval': 1,
            'backupCount': 360,
        },
        'server_error': {
            'level': 'ERROR',
            'class': LOG_HANDLER,
            'formatter': 'verbose',
            'filename': LOG_DIR + 'server_error.log',
            'when': 'midnight',
            'interval': 1,
            'backupCount': 360,
        },
    },
    'loggers': {
        'default': {
            'handlers': ['default'],
            'level': 'INFO',
            'propagate': True,
        },
        'error': {
            'handlers': ['error'],
            'level': 'INFO',
            'propagate': True,
            'when': 'midnight',
            'interval': 1,
            'backupCount': 360,
        },
        'server_error': {
            'handlers': ['server_error'],
            'level': 'ERROR',
            'propagate': True,
            'when': 'midnight',
            'interval': 1,
            'backupCount': 360,
        },
    }
}


logging.config.dictConfig(LOGGING_CONF)
logger = Logger(loggers=list(LOGGING_CONF['loggers'].keys()))
