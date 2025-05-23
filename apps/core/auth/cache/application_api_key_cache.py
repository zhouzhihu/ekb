# -*- coding: utf-8 -*-
"""
    @project: ekb
    @Author：13560107927
    @file： application_api_key_cache.py
    @date：2025/5/23 星期五 8:44 
    @desc:
"""
from django.core.cache import cache
from django.db.models import QuerySet

from application.models.api_key_model import ApplicationApiKey
from core.auth.cache_code_constants import CacheCodeConstants
from core.utils.cache_util import get_cache


@get_cache(cache_key=lambda secret_key, use_get_data: secret_key,
           use_get_data=lambda secret_key, use_get_data: use_get_data,
           version=CacheCodeConstants.APPLICATION_API_KEY_CACHE.value)
def get_application_api_key(secret_key, use_get_data):
    application_api_key = QuerySet(ApplicationApiKey).filter(secret_key=secret_key).first()
    return {'allow_cross_domain': application_api_key.allow_cross_domain,
            'cross_domain_list': application_api_key.cross_domain_list}


def del_application_api_key(secret_key):
    cache.delete(secret_key, version=CacheCodeConstants.APPLICATION_API_KEY_CACHE.value)
