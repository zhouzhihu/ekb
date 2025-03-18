# -*- coding: utf-8 -*-
"""
    @project: ekb
    @Author：13560107927
    @file： team_open_api_serializers.py
    @date：2025/3/18 星期二 12:16 
    @desc:
"""
from drf_yasg import openapi
from django.utils.translation import gettext_lazy as _
from core.web.mixins.open_api_serializer_mixin import OpenApiSerializerMixin


def get_response_body_api():
    return openapi.Schema(
        type=openapi.TYPE_OBJECT,
        required=['id', 'username', 'email', 'role', 'is_active', 'team_id', 'member_id'],
        properties={
            'id': openapi.Schema(type=openapi.TYPE_STRING, title=_('user id'), description=_('user id')),
            'username': openapi.Schema(type=openapi.TYPE_STRING, title=_('Username'), description=_('Username')),
            'email': openapi.Schema(type=openapi.TYPE_STRING, title=_('Email'), description=_('Email')),
            'role': openapi.Schema(type=openapi.TYPE_STRING, title=_('Role'), description=_('Role')),
            'is_active': openapi.Schema(type=openapi.TYPE_STRING, title=_('Is active'), description=_('Is active')),
            'team_id': openapi.Schema(type=openapi.TYPE_STRING, title=_('team id'), description=_('team id')),
            'member_id': openapi.Schema(type=openapi.TYPE_STRING, title=_('member id'), description=_('member id')),
        }
    )

class TeamMemberOpenApiSerializer(OpenApiSerializerMixin):
    @staticmethod
    def get_bach_request_body_api():
        return openapi.Schema(
            type=openapi.TYPE_ARRAY,
            title=_('user id list'),
            description=_('user id list'),
            items=openapi.Schema(type=openapi.TYPE_STRING)
        )

    @staticmethod
    def get_request_body_api():
        return openapi.Schema(
            type=openapi.TYPE_OBJECT,
            required=['username_or_email'],
            properties={
                'username_or_email': openapi.Schema(type=openapi.TYPE_STRING, title=_('Username or email'),
                                                    description=_('Username or email')),

            }
        )
    class Operate(OpenApiSerializerMixin):
        @staticmethod
        def get_request_params_api():
            return [openapi.Parameter(name='member_id',
                                      in_=openapi.IN_PATH,
                                      type=openapi.TYPE_STRING,
                                      required=True,
                                      description=_('member id')), ]

class TeamMemberPermissionOperateOpenApiSerializer(OpenApiSerializerMixin):
    @staticmethod
    def get_request_body_api():
        return openapi.Schema(type=openapi.TYPE_OBJECT,
                              title=_('type'),
                              description=_('Operation permissions USE, MANAGE permissions'),
                              properties={
                                  'USE': openapi.Schema(type=openapi.TYPE_BOOLEAN,
                                                        title=_('use permission'),
                                                        description=_('use permission True|False')),
                                  'MANAGE': openapi.Schema(type=openapi.TYPE_BOOLEAN,
                                                           title=_('manage permission'),
                                                           description=_('manage permission True|False'))
                              }
                              )
class UpdateTeamMemberItemPermissionSerializerOpenApiSerializer(OpenApiSerializerMixin):
    @staticmethod
    def get_request_body_api():
        return openapi.Schema(
            type=openapi.TYPE_OBJECT,
            required=['id', 'type', 'operate'],
            properties={
                'target_id': openapi.Schema(type=openapi.TYPE_STRING, title=_('dataset id/application id'),
                                            description=_('dataset id/application id')),
                'type': openapi.Schema(type=openapi.TYPE_STRING,
                                       title=_('type'),
                                       description="DATASET|APPLICATION",
                                       ),
                'operate': TeamMemberPermissionOperateOpenApiSerializer.get_request_body_api()
            }
        )
class UpdateTeamMemberPermissionSerializerOpenApiSerializer(OpenApiSerializerMixin):
    @staticmethod
    def get_request_body_api():
        return openapi.Schema(
            type=openapi.TYPE_OBJECT,
            required=['id'],
            properties={
                'team_member_permission_list':
                    openapi.Schema(type=openapi.TYPE_ARRAY, title=_('Permission data'),
                                   description=_('Permission data'),
                                   items=UpdateTeamMemberItemPermissionSerializerOpenApiSerializer.get_request_body_api()
                                   ),
            }
        )