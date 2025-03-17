# -*- coding: utf-8 -*-
"""
    @project: ekb
    @Author：13560107927
    @file： application_key.py
    @date：2025/3/16 星期日 22:53 
    @desc:
"""
from core.auth.handle.auth_base_handle import AuthBaseHandler

class ApplicationKey(AuthBaseHandler):
    def support(self, request, token: str, get_token_details):
        return str(token).startswith("application-")

    def handle(self, request, token: str, get_token_details):
        # TODO
        pass