# -*- coding: utf-8 -*-
"""
    @project: ekb
    @Author：13560107927
    @file： model_open_api_serializers.py
    @date：2025/4/1 星期二 0:10 
    @desc:
"""
from drf_yasg import openapi
from django.utils.translation import gettext_lazy as _
from core.web.mixins.open_api_serializer_mixin import OpenApiSerializerMixin


class ModelOpenApiSerializer(OpenApiSerializerMixin):
    class ModelCreateApi(OpenApiSerializerMixin):
        @staticmethod
        def get_request_body_api():
            return openapi.Schema(type=openapi.TYPE_OBJECT,
                                  title=_('parameters required to call the function'),
                                  description=_('parameters required to call the function'),
                                  required=['provide', 'model_info'],
                                  properties={
                                      'name': openapi.Schema(type=openapi.TYPE_STRING,
                                                             title=_('name'),
                                                             description=_('name')),
                                      'provider': openapi.Schema(type=openapi.TYPE_STRING,
                                                                 title=_('provider'),
                                                                 description=_('provider')),
                                      'model_type': openapi.Schema(type=openapi.TYPE_STRING,
                                                                   title=_('model type'),
                                                                   description=_('model type')),
                                      'permission_type': openapi.Schema(type=openapi.TYPE_STRING, title=_('permission'),
                                                                        description="PUBLIC|PRIVATE"),
                                      'model_name': openapi.Schema(type=openapi.TYPE_STRING,
                                                                   title=_('model name'),
                                                                   description=_('model name')),
                                      'model_params_form': openapi.Schema(type=openapi.TYPE_ARRAY,
                                                                   title=_('model params form'),
                                                                   description=_('model params form'),
                                                                   items=openapi.Schema(type=openapi.TYPE_STRING)),
                                      'credential': openapi.Schema(type=openapi.TYPE_OBJECT,
                                                                   title=_('model certificate information'),
                                                                   description=_('model certificate information')),

                                  }
                                  )
    class ModelQueryApi(OpenApiSerializerMixin):
        @staticmethod
        def get_request_params_api():
            return [openapi.Parameter(name='name',
                                      in_=openapi.IN_QUERY,
                                      type=openapi.TYPE_STRING,
                                      required=False,
                                      description=_('name')),
                    openapi.Parameter(name='model_type', in_=openapi.IN_QUERY,
                                      type=openapi.TYPE_STRING,
                                      required=False,
                                      description=_('model type')),
                    openapi.Parameter(name='model_name', in_=openapi.IN_QUERY,
                                      type=openapi.TYPE_STRING,
                                      required=False,
                                      description=_('model name')),
                    openapi.Parameter(name='provider',
                                      in_=openapi.IN_QUERY,
                                      type=openapi.TYPE_STRING,
                                      required=False,
                                      description=_('provider')),
                    openapi.Parameter(name='permission_type',
                                      in_=openapi.IN_QUERY,
                                      type=openapi.TYPE_STRING,
                                      required=False,
                                      description=_('permission type')),
                    openapi.Parameter(name='create_user', in_=openapi.IN_QUERY,
                                      type=openapi.TYPE_STRING,
                                      required=False,
                                      description=_('create user')),
                    ]
    class ModelEditApi(OpenApiSerializerMixin):
        @staticmethod
        def get_request_body_api():
            return openapi.Schema(type=openapi.TYPE_OBJECT,
                                  title=_('parameters required to call the function'),
                                  description=_('parameters required to call the function'),
                                  required=['provide', 'model_info'],
                                  properties={
                                      'name': openapi.Schema(type=openapi.TYPE_STRING,
                                                             title=_('name'),
                                                             description=_('name')),
                                      'model_type': openapi.Schema(type=openapi.TYPE_STRING,
                                                                   title=_('model type'),
                                                                   description=_('model type')),
                                      'model_name': openapi.Schema(type=openapi.TYPE_STRING,
                                                                   title=_('model name'),
                                                                   description=_('model name')),
                                      'provider': openapi.Schema(type=openapi.TYPE_STRING,
                                                                 title=_('provider'),
                                                                 description=_('provider')),
                                      'credential': openapi.Schema(type=openapi.TYPE_OBJECT,
                                                                   title=_('model certificate information'),
                                                                   description=_('model certificate information'))
                                  }
                                  )
