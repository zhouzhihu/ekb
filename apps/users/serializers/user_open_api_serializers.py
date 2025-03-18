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

class UserProfileOpenApiSerializer(OpenApiSerializerMixin):
    @staticmethod
    def get_response_body_api():
        return openapi.Schema(
            type=openapi.TYPE_OBJECT,
            required=['id', 'username', 'email', 'role', 'permissions', 'is_edit_password', 'language'],
            properties={
                'id': openapi.Schema(type=openapi.TYPE_STRING, title="ID", description="ID"),
                'username': openapi.Schema(type=openapi.TYPE_STRING, title=_("Username"), description=_("Username")),
                'email': openapi.Schema(type=openapi.TYPE_STRING, title=_("Email"), description=_("Email")),
                'role': openapi.Schema(type=openapi.TYPE_STRING, title=_("Role"), description=_("Role")),
                "permissions": openapi.Schema(type=openapi.TYPE_ARRAY, title=_("Permissions"),
                                              description=_("Permissions"),
                                              items=openapi.Schema(type=openapi.TYPE_STRING)),
                'is_edit_password': openapi.Schema(type=openapi.TYPE_BOOLEAN, title=_("Is edit password"), description=_("Is edit password")),
                'language': openapi.Schema(type=openapi.TYPE_STRING, title=_("Language"), description=_("Language")),
            }
        )

class UserOpenApiSerializer(OpenApiSerializerMixin):
    @staticmethod
    def get_response_body_api():
        return openapi.Schema(
            type=openapi.TYPE_OBJECT,
            required=['id', 'username', 'email', 'role', 'is_active'],
            properties={
                'id': openapi.Schema(type=openapi.TYPE_STRING, title="ID", description="ID"),
                'username': openapi.Schema(type=openapi.TYPE_STRING, title=_("Username"), description=_("Username")),
                'email': openapi.Schema(type=openapi.TYPE_STRING, title=_("Email"), description=_("Email")),
                'role': openapi.Schema(type=openapi.TYPE_STRING, title=_("Role"), description=_("Role")),
                'is_active': openapi.Schema(type=openapi.TYPE_STRING, title=_("Is active"), description=_("Is active"))
            }
        )
    class Query(OpenApiSerializerMixin):
        @staticmethod
        def get_request_params_api():
            return [openapi.Parameter(name='email_or_username',
                                      in_=openapi.IN_QUERY,
                                      type=openapi.TYPE_STRING,
                                      required=True,
                                      description=_("Email or username"))]
        @staticmethod
        def get_response_body_api():
            return openapi.Schema(
                type=openapi.TYPE_OBJECT,
                required=['username', 'email', 'id'],
                properties={
                    'id': openapi.Schema(type=openapi.TYPE_STRING, title='ID', description="ID"),
                    'username': openapi.Schema(type=openapi.TYPE_STRING, title=_("Username"),
                                               description=_("Username")),
                    'email': openapi.Schema(type=openapi.TYPE_STRING, title=_("Email"), description=_("Email"))
                }
            )

class UserInstanceOpenApiSerializer(OpenApiSerializerMixin):
    @staticmethod
    def get_response_body_api():
        return openapi.Schema(
            type=openapi.TYPE_OBJECT,
            required=['id', 'username', 'email', 'phone', 'is_active', 'role', 'nick_name', 'create_time',
                      'update_time'],
            properties={
                'id': openapi.Schema(type=openapi.TYPE_STRING, title="ID", description="ID"),
                'username': openapi.Schema(type=openapi.TYPE_STRING, title=_("Username"), description=_("Username")),
                'email': openapi.Schema(type=openapi.TYPE_STRING, title=_("Email"), description=_("Email")),
                'phone': openapi.Schema(type=openapi.TYPE_STRING, title=_("Phone"), description=_("Phone")),
                'is_active': openapi.Schema(type=openapi.TYPE_BOOLEAN, title=_("Is active"),
                                            description=_("Is active")),
                'role': openapi.Schema(type=openapi.TYPE_STRING, title=_("Role"), description=_("Role")),
                'source': openapi.Schema(type=openapi.TYPE_STRING, title=_("Source"), description=_("Source")),
                'nick_name': openapi.Schema(type=openapi.TYPE_STRING, title=_("Name"), description=_("Name")),
                'create_time': openapi.Schema(type=openapi.TYPE_STRING, title=_("Create time"),
                                              description=_("Create time")),
                'update_time': openapi.Schema(type=openapi.TYPE_STRING, title=_("Update time"),
                                              description=_("Update time"))
            }
        )

    @staticmethod
    def get_request_params_api():
        return [openapi.Parameter(name='user_id',
                                  in_=openapi.IN_PATH,
                                  type=openapi.TYPE_STRING,
                                  required=True,
                                  description='ID')]

class UserManageOpenApiSerializer(OpenApiSerializerMixin):
    class Query(OpenApiSerializerMixin):
        @staticmethod
        def get_request_params_api():
            return [openapi.Parameter(name='email_or_username',
                                      in_=openapi.IN_QUERY,
                                      type=openapi.TYPE_STRING,
                                      required=False,
                                      description=_("Email or username"))]
        @staticmethod
        def get_response_body_api():
            return openapi.Schema(
                type=openapi.TYPE_OBJECT,
                required=['username', 'email', 'id'],
                properties={
                    'id': openapi.Schema(type=openapi.TYPE_STRING, title='ID', description="ID"),
                    'username': openapi.Schema(type=openapi.TYPE_STRING, title=_("Username"),
                                               description=_("Username")),
                    'email': openapi.Schema(type=openapi.TYPE_STRING, title=_("Email"), description=_("Email"))
                }
            )
    class UserInstance(OpenApiSerializerMixin):
        @staticmethod
        def get_request_body_api():
            return openapi.Schema(
                type=openapi.TYPE_OBJECT,
                required=['username', 'email', 'password', 'phone', 'nick_name'],
                properties={
                    'username': openapi.Schema(type=openapi.TYPE_STRING, title=_("Username"),
                                               description=_("Username")),
                    'email': openapi.Schema(type=openapi.TYPE_STRING, title=_("Email"), description=_("Email")),
                    'password': openapi.Schema(type=openapi.TYPE_STRING, title=_("Password"),
                                               description=_("Password")),
                    'phone': openapi.Schema(type=openapi.TYPE_STRING, title=_("Phone"), description=_("Phone")),
                    'nick_name': openapi.Schema(type=openapi.TYPE_STRING, title=_("Name"), description=_("Name"))
                }
            )
    class UserEditInstance(OpenApiSerializerMixin):
        @staticmethod
        def get_request_body_api():
            return openapi.Schema(
                type=openapi.TYPE_OBJECT,
                properties={
                    'email': openapi.Schema(type=openapi.TYPE_STRING, title=_("Email"), description=_("Email")),
                    'nick_name': openapi.Schema(type=openapi.TYPE_STRING, title=_("Name"), description=_("Name")),
                    'phone': openapi.Schema(type=openapi.TYPE_STRING, title=_("Phone"), description=_("Phone")),
                    'is_active': openapi.Schema(type=openapi.TYPE_BOOLEAN, title=_("Is active"),
                                                description=_("Is active")),
                }
            )
    class RePasswordInstance(OpenApiSerializerMixin):
        @staticmethod
        def get_request_body_api():
            return openapi.Schema(
                type=openapi.TYPE_OBJECT,
                required=['password', 're_password'],
                properties={
                    'password': openapi.Schema(type=openapi.TYPE_STRING, title=_("Password"),
                                               description=_("Password")),
                    're_password': openapi.Schema(type=openapi.TYPE_STRING, title=_("Confirm Password"),
                                                  description=_("Confirm Password")),
                }
            )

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

class RegisterOpenApiSerializer(OpenApiSerializerMixin):
    @staticmethod
    def get_request_body_api():
        return openapi.Schema(
            type=openapi.TYPE_OBJECT,
            required=['username', 'email', 'password', 're_password'],
            properties={
                'username': openapi.Schema(type=openapi.TYPE_STRING, title=_("Username"), description=_("Username")),
                'email': openapi.Schema(type=openapi.TYPE_STRING, title=_("Email"), description=_("Email")),
                'password': openapi.Schema(type=openapi.TYPE_STRING, title=_("Password"), description=_("Password")),
                're_password': openapi.Schema(type=openapi.TYPE_STRING, title=_("Confirm Password"), description=_("Confirm Password")),
            }
        )

class ResetPasswordOpenApiSerializer(OpenApiSerializerMixin):
    @staticmethod
    def get_request_body_api():
        return openapi.Schema(
            type=openapi.TYPE_OBJECT,
            required=['email', "password", 're_password'],
            properties={
                'email': openapi.Schema(type=openapi.TYPE_STRING, title=_("Email"), description=_("Email")),
                'password': openapi.Schema(type=openapi.TYPE_STRING, title=_("Password"), description=_("Password")),
                're_password': openapi.Schema(type=openapi.TYPE_STRING, title=_("Confirm Password"),
                                              description=_("Confirm Password"))
            }
        )