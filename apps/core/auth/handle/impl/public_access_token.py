# -*- coding: utf-8 -*-
"""
    @project: ekb
    @Author：13560107927
    @file： public_access_token.py
    @date：2025/3/16 星期日 22:52 
    @desc:
"""
from core.auth.authentication_type import AuthenticationType
from core.auth.handle.auth_base_handle import AuthBaseHandler

class PublicAccessToken(AuthBaseHandler):
    def support(self, request, token: str, get_token_details):
        token_details = get_token_details()
        if token_details is None:
            return False
        return (
                'application_id' in token_details and
                'access_token' in token_details and
                token_details.get('type') == AuthenticationType.APPLICATION_ACCESS_TOKEN.value)

    def handle(self, request, token: str, get_token_details):
        # TODO
        pass