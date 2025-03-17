# -*- coding: utf-8 -*-
"""
    @project: ekb
    @Author：13560107927
    @file： auth.py
    @date：2025/3/16 星期日 21:58 
    @desc:
"""
USER_TOKEN_AUTH = 'core.auth.handle.impl.user_token.UserToken'

PUBLIC_ACCESS_TOKEN_AUTH = 'core.auth.handle.impl.public_access_token.PublicAccessToken'

APPLICATION_KEY_AUTH = 'core.auth.handle.impl.application_key.ApplicationKey'

AUTH_HANDLES = [
    USER_TOKEN_AUTH,
    PUBLIC_ACCESS_TOKEN_AUTH,
    APPLICATION_KEY_AUTH
]