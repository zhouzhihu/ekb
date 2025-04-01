# -*- coding: utf-8 -*-
"""
    @project: ekb
    @Author：13560107927
    @file： provider_open_api_serializers.py
    @date：2025/3/31 星期一 17:08 
    @desc:
"""
from drf_yasg import openapi
from django.utils.translation import gettext_lazy as _

from core.web.mixins.open_api_serializer_mixin import OpenApiSerializerMixin


class ProviderOpenApiSerializer(OpenApiSerializerMixin):
    class ModelTypeList(OpenApiSerializerMixin):
        @staticmethod
        def get_request_params_api():
            return [openapi.Parameter(name='provider',
                                      in_=openapi.IN_QUERY,
                                      type=openapi.TYPE_STRING,
                                      required=True,
                                      description=_('provider')),
                    ]

        @staticmethod
        def get_response_body_api():
            return openapi.Schema(
                type=openapi.TYPE_OBJECT,
                required=['key', 'value'],
                properties={
                    'key': openapi.Schema(type=openapi.TYPE_STRING, title=_('model type description'),
                                          description=_('model type description'), default=_('large language model')),
                    'value': openapi.Schema(type=openapi.TYPE_STRING, title=_('model type value'),
                                            description=_('model type value'), default="LLM"),
                }
            )

    class ModelList(OpenApiSerializerMixin):
        @staticmethod
        def get_request_params_api():
            return [openapi.Parameter(name='provider',
                                      in_=openapi.IN_QUERY,
                                      type=openapi.TYPE_STRING,
                                      required=True,
                                      description=_('provider')),
                    openapi.Parameter(name='model_type',
                                      in_=openapi.IN_QUERY,
                                      type=openapi.TYPE_STRING,
                                      required=True,
                                      description=_('model type')),
                    ]

        @staticmethod
        def get_response_body_api():
            return openapi.Schema(
                type=openapi.TYPE_OBJECT,
                required=['name', 'desc', 'model_type'],
                properties={
                    'name': openapi.Schema(type=openapi.TYPE_STRING, title=_('name'),
                                           description=_('name'), default=_('name')),
                    'desc': openapi.Schema(type=openapi.TYPE_STRING, title=_('model description'),
                                           description=_('model description')),
                    'model_type': openapi.Schema(type=openapi.TYPE_STRING, title=_('model type value'),
                                                 description=_('model type value'), default="LLM"),

                }
            )
    class ModelParamsForm(OpenApiSerializerMixin):
        @staticmethod
        def get_request_params_api():
            return [openapi.Parameter(name='provider',
                                      in_=openapi.IN_QUERY,
                                      type=openapi.TYPE_STRING,
                                      required=True,
                                      description=_('provider')),
                    openapi.Parameter(name='model_type',
                                      in_=openapi.IN_QUERY,
                                      type=openapi.TYPE_STRING,
                                      required=True,
                                      description=_('model type')),
                    openapi.Parameter(name='model_name',
                                      in_=openapi.IN_QUERY,
                                      type=openapi.TYPE_STRING,
                                      required=True,
                                      description=_('model name')),
                    ]

    class ModelForm(OpenApiSerializerMixin):
        @staticmethod
        def get_request_params_api():
            return [openapi.Parameter(name='provider',
                                      in_=openapi.IN_QUERY,
                                      type=openapi.TYPE_STRING,
                                      required=True,
                                      description=_('provider')),
                    ]