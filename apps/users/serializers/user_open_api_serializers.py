# -*- coding: utf-8 -*-
"""
    @project: ekb
    @Author：13560107927
    @file： user_open_api_serializers.py
    @date：2025/3/17 星期一 15:24 
    @desc:
"""
from drf_yasg import openapi
from django.utils.translation import gettext_lazy as _
from core.web.mixins.open_api_serializer_mixin import OpenApiSerializerMixin

class LoginOpenApiSerializer(OpenApiSerializerMixin):
    @staticmethod
    def get_request_body_api():
        return openapi.Schema(
            type=openapi.TYPE_OBJECT,
            required=['username', 'password'],
            properties={
                'username': openapi.Schema(type=openapi.TYPE_STRING, title=_("Username"), description=_("Username")),
                'password': openapi.Schema(type=openapi.TYPE_STRING, title=_("Password"), description=_("Password"))
            }
        )

    @staticmethod
    def get_response_body_api():
        return openapi.Schema(
            type=openapi.TYPE_STRING,
            title="token",
            default="xxxx",
            description="认证token"
        )
class LogoutOpenApiSerializer(OpenApiSerializerMixin):
    @staticmethod
    def get_response_body_api():
        return openapi.Schema(
            type=openapi.TYPE_BOOLEAN,
            description="是否成功"
        )