# -*- coding: utf-8 -*-
"""
    @project: ekb
    @Author：13560107927
    @file： authentication_type.py
    @date：2025/3/16 星期日 23:16 
    @desc:
"""
from enum import Enum

class AuthenticationType(Enum):
    # 普通用户
    USER = "USER"
    # 公共访问链接
    APPLICATION_ACCESS_TOKEN = "APPLICATION_ACCESS_TOKEN"
    # key API
    API_KEY = "API_KEY"
    # 第三方对接
    PLATFORM = 'PLATFORM'