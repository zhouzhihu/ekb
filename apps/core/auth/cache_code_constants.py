# -*- coding: utf-8 -*-
"""
    @project: ekb
    @Author：13560107927
    @file： cache_code_constants.py
    @date：2025/5/23 星期五 8:48 
    @desc:
"""
from enum import Enum


class CacheCodeConstants(Enum):
    # 应用ACCESS_TOKEN缓存
    APPLICATION_ACCESS_TOKEN_CACHE = 'APPLICATION_ACCESS_TOKEN_CACHE'
    # 应用API_KEY缓存
    APPLICATION_API_KEY_CACHE = 'APPLICATION_API_KEY_CACHE'
