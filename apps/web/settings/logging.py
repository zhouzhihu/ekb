# -*- coding: utf-8 -*-
"""
    @project: ekb
    @Author：13560107927
    @file： logging.py
    @date：2025/3/15 星期六 15:09 
    @desc:
"""
import os

from configs import ekb_config

os.makedirs(ekb_config.LOG_DIR, exist_ok=True)
EKB_LOG_FILE = os.path.join(ekb_config.LOG_DIR, "ekb.log")
DRF_EXCEPTION_LOG_FILE = os.path.join(ekb_config.LOG_DIR, "drf_exception.log")
UNEXPECTED_EXCEPTION_LOG_FILE = os.path.join(ekb_config.LOG_DIR, "unexpected_exception.log")
LOG_LEVEL = ekb_config.LOG_LEVEL
# logging
# https://docs.djangoproject.com/en/5.1/ref/settings/#logging
LOGGING = {
    'version': 1,
    'disable_existing_loggers': False,
    'formatters': {
        'verbose': {
            'format': ekb_config.LOG_FORMAT
        },
        'main': {
            'datefmt': ekb_config.LOG_DATEFORMAT,
            'format': '%(asctime)s [%(module)s %(levelname)s] %(message)s',
        },
        'exception': {
            'datefmt': ekb_config.LOG_DATEFORMAT,
            'format': '\n%(asctime)s [%(levelname)s] %(message)s',
        },
        'simple': {
            'format': '%(levelname)s %(message)s'
        },
        'syslog': {
            'format': 'jumpserver: %(message)s'
        },
        'msg': {
            'format': '%(message)s'
        }
    },
    'handlers': {
        'null': {
            'level': 'DEBUG',
            'class': 'logging.NullHandler',
        },
        'console': {
            'level': 'DEBUG',
            'class': 'logging.StreamHandler',
            'formatter': 'main'
        },
        'file': {
            'encoding': 'utf8',
            'level': 'DEBUG',
            'class': 'logging.handlers.RotatingFileHandler',
            'maxBytes': 1024 * 1024 * ekb_config.LOG_FILE_MAX_SIZE,
            'backupCount': ekb_config.LOG_FILE_BACKUP_COUNT,
            'formatter': 'main',
            'filename': EKB_LOG_FILE,
        },
        'drf_exception': {
            'encoding': 'utf8',
            'level': 'DEBUG',
            'class': 'logging.handlers.RotatingFileHandler',
            'formatter': 'exception',
            'maxBytes': 1024 * 1024 * ekb_config.LOG_FILE_MAX_SIZE,
            'backupCount': ekb_config.LOG_FILE_BACKUP_COUNT,
            'filename': DRF_EXCEPTION_LOG_FILE,
        },
        'unexpected_exception': {
            'encoding': 'utf8',
            'level': 'DEBUG',
            'class': 'logging.handlers.RotatingFileHandler',
            'formatter': 'exception',
            'maxBytes': 1024 * 1024 * ekb_config.LOG_FILE_MAX_SIZE,
            'backupCount': ekb_config.LOG_FILE_BACKUP_COUNT,
            'filename': UNEXPECTED_EXCEPTION_LOG_FILE,
        },
        'syslog': {
            'level': 'INFO',
            'class': 'logging.NullHandler',
            'formatter': 'syslog'
        },
    },
    'loggers': {
        'django': {
            'handlers': ['null'],
            'propagate': False,
            'level': LOG_LEVEL,
        },
        'django.request': {
            'handlers': ['console', 'file', 'syslog'],
            'level': LOG_LEVEL,
            'propagate': False,
        },
        'sqlalchemy': {
            'handlers': ['console', 'file', 'syslog'],
            'level': "ERROR",
            'propagate': False,
        },
        'django.db.backends': {
            'handlers': ['console', 'file', 'syslog'],
            'propagate': False,
            'level': LOG_LEVEL,
        },
        'django.server': {
            'handlers': ['console', 'file', 'syslog'],
            'level': LOG_LEVEL,
            'propagate': False,
        },
        'core': {
            'handlers': ['console', 'file', 'unexpected_exception'],
            'level': LOG_LEVEL,
            'propagate': False,
        },
        'ekb_error': {
            'handlers': ['console', 'unexpected_exception'],
            'level': LOG_LEVEL,
            'propagate': False,
        },
        'ekb': {
            'handlers': ['console', 'file'],
            'level': LOG_LEVEL,
            'propagate': False,
        },
    }
}

