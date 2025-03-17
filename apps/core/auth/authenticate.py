# -*- coding: utf-8 -*-
"""
    @project: ekb
    @Author：13560107927
    @file： authenticate.py
    @date：2025/3/16 星期日 21:00 
    @desc: 认证类
"""
import logging
import traceback
from django.core import signing
from django.conf import settings
from rest_framework.authentication import TokenAuthentication
from django.utils.translation import gettext_lazy as _

from core.utils.instance_util import new_instance_by_class_path
from core.exception.exceptions import EkbAuthenticationFailed, \
    EkbEmbedIdentityFailed, EkbChatNumOutOfBoundsFailed, EkbApiException

ekb = logging.getLogger("ekb")

class AnonymousAuthentication(TokenAuthentication):
    def authenticate(self, request):
        return None, None

handles = [new_instance_by_class_path(class_path) for class_path in settings.AUTH_HANDLES]

class TokenDetails:
    token_details = None
    is_load = False

    def __init__(self, token: str):
        self.token = token

    def get_token_details(self):
        if self.token_details is None and not self.is_load:
            try:
                self.token_details = signing.loads(self.token)
            except Exception as e:
                self.is_load = True
        return self.token_details

class OpenAIKeyAuth(TokenAuthentication):
    def authenticate(self, request):
        auth = request.META.get('HTTP_AUTHORIZATION')
        auth = auth.replace('Bearer ', '')
        # 未认证
        if auth is None:
            raise EkbAuthenticationFailed(1003, _('Not logged in, please log in first'))
        try:
            token_details = TokenDetails(auth)
            for handle in handles:
                if handle.support(request, auth, token_details.get_token_details):
                    return handle.handle(request, auth, token_details.get_token_details)
            raise EkbAuthenticationFailed(1002, _('Authentication information is incorrect! illegal user'))
        except Exception as e:
            traceback.format_exc()
            if isinstance(e, EkbEmbedIdentityFailed) or isinstance(e, EkbChatNumOutOfBoundsFailed) or isinstance(e,
                                                                                                                 EkbApiException):
                raise e
            raise EkbAuthenticationFailed(1002, _('Authentication information is incorrect! illegal user'))

class TokenAuth(TokenAuthentication):
    # 重新 authenticate 方法，自定义认证规则
    def authenticate(self, request):
        auth = request.META.get('HTTP_AUTHORIZATION')
        # 未认证
        if auth is None:
            raise EkbAuthenticationFailed(1003, _('Not logged in, please log in first'))
        try:
            token_details = TokenDetails(auth)
            for handle in handles:
                if handle.support(request, auth, token_details.get_token_details):
                    return handle.handle(request, auth, token_details.get_token_details)
            raise EkbAuthenticationFailed(1002, _('Authentication information is incorrect! illegal user'))
        except Exception as e:
            traceback.format_exc()
            if isinstance(e, EkbEmbedIdentityFailed) or isinstance(e, EkbChatNumOutOfBoundsFailed) or isinstance(e,
                                                                                                                 EkbApiException):
                raise e
            raise EkbAuthenticationFailed(1002, _('Authentication information is incorrect! illegal user'))