# -*- coding: utf-8 -*-
"""
    @project: ekb
    @Author：13560107927
    @file： error.py
    @date：2025/4/19 星期六 17:36 
    @desc:
"""
class ProviderTokenNotInitError(ValueError):
    """
    Custom exception raised when the provider token is not initialized.
    """

    description = "Provider Token Not Init"

    def __init__(self, *args, **kwargs):
        self.description = args[0] if args else self.description