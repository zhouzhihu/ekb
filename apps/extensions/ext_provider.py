# -*- coding: utf-8 -*-
"""
    @project: ekb
    @Author：13560107927
    @file： ext_provider.py
    @date：2025/3/27 星期四 15:26 
    @desc:
"""
from core.provider_configuration import ProviderConfiguration

provider_configuration = ProviderConfiguration()

def init_app():
    provider_configuration.init_app()