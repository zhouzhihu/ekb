# -*- coding: utf-8 -*-
"""
    @project: ekb
    @Author：13560107927
    @file： provider.py
    @date：2025/3/31 星期一 16:02 
    @desc:
"""
from drf_yasg.utils import swagger_auto_schema
from rest_framework.decorators import action
from rest_framework.views import APIView
from rest_framework.views import Request
from django.utils.translation import gettext_lazy as _

from core.auth import TokenAuth
from core.auth.authentication import has_permissions
from core.auth.authentication_constants import PermissionConstants
from core.models_provider import provider_manager
from core.web import result
from setting.serializers.provider_open_api_serializers import ProviderOpenApiSerializer


class ProviderView(APIView):
    authentication_classes = [TokenAuth]

    @action(methods=['GET'], detail=False)
    @swagger_auto_schema(operation_summary=_('Get a list of model suppliers'),
                         operation_id=_('Get a list of model suppliers')
        , tags=[_('provider')])
    @has_permissions(PermissionConstants.MODEL_READ)
    def get(self, request: Request):
        return result.success(provider_manager.get_provider(model_type=request.query_params.get('model_type')))

    class ModelTypeList(APIView):
        authentication_classes = [TokenAuth]

        @action(methods=['GET'], detail=False)
        @swagger_auto_schema(operation_summary=_('Get a list of model types'),
                             operation_id=_('Get a list of model types'),
                             manual_parameters=ProviderOpenApiSerializer.ModelTypeList.get_request_params_api(),
                             responses=result.get_api_array_response(ProviderOpenApiSerializer.ModelTypeList.get_response_body_api())
            , tags=[_('provider')])
        @has_permissions(PermissionConstants.MODEL_READ)
        def get(self, request: Request):
            return result.success(provider_manager.get_model_type_list(request.query_params.get('provider')))

    class ModelList(APIView):
        authentication_classes = [TokenAuth]

        @action(methods=['GET'], detail=False)
        @swagger_auto_schema(operation_summary=_('Get the model creation form'),
                             operation_id=_('Get the model creation form'),
                             manual_parameters=ProviderOpenApiSerializer.ModelList.get_request_params_api(),
                             responses=result.get_api_array_response(ProviderOpenApiSerializer.ModelList.get_response_body_api())
            , tags=[_('provider')]
                             )
        @has_permissions(PermissionConstants.MODEL_READ)
        def get(self, request: Request):
            provider = request.query_params.get('provider')
            model_type = request.query_params.get('model_type')
            return result.success(provider_manager.get_model_list(provider=provider, model_type=model_type))

    class ModelParamsForm(APIView):
        authentication_classes = [TokenAuth]

        @action(methods=['GET'], detail=False)
        @swagger_auto_schema(operation_summary=_('Get model default parameters'),
                             operation_id=_('Get the model creation form'),
                             manual_parameters=ProviderOpenApiSerializer.ModelParamsForm.get_request_params_api()
            , tags=[_('provider')]
                             )
        @has_permissions(PermissionConstants.MODEL_READ)
        def get(self, request: Request):
            return result.success(provider_manager.get_model_parameter(request.query_params.get('provider'),
                                                                       request.query_params.get('model_type'),
                                                                       request.query_params.get('model_name')))

    class ModelForm(APIView):
        authentication_classes = [TokenAuth]

        @action(methods=['GET'], detail=False)
        @swagger_auto_schema(operation_summary=_('Get the model creation form'),
                             operation_id=_('Get the model creation form'),
                             manual_parameters=ProviderOpenApiSerializer.ModelForm.get_request_params_api(),
                             tags=[_('provider')])
        @has_permissions(PermissionConstants.MODEL_READ)
        def get(self, request: Request):
            provider = request.query_params.get('provider')
            return result.success(provider_manager.get_provider_credential(provider=provider))