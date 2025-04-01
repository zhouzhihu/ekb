# -*- coding: utf-8 -*-
"""
    @project: ekb
    @Author：13560107927
    @file： model.py
    @date：2025/3/31 星期一 23:29 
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
from core.utils.common import query_params_to_single_dict
from core.web import result
from setting.serializers.model_open_api_serializers import ModelOpenApiSerializer
from setting.serializers.model_serializers import ModelSerializer


class ModelView(APIView):
    authentication_classes = [TokenAuth]

    @action(methods=['POST'], detail=False)
    @swagger_auto_schema(operation_summary=_('Create model'),
                         operation_id=_('Create model'),
                         request_body=ModelOpenApiSerializer.ModelCreateApi.get_request_body_api()
        , tags=[_('model')])
    @has_permissions(PermissionConstants.MODEL_CREATE)
    def post(self, request: Request):
        return result.success(
            ModelSerializer.Create(data={**request.data, 'user_id': str(request.user.id)}).insert(request.user.id,
                                                                                                  with_valid=True))

    @action(methods=['PUT'], detail=False)
    @swagger_auto_schema(operation_summary=_('Download model, trial only with Ollama platform'),
                         operation_id=_('Download model, trial only with Ollama platform'),
                         request_body=ModelOpenApiSerializer.ModelCreateApi.get_request_body_api()
        , tags=[_('model')])
    @has_permissions(PermissionConstants.MODEL_CREATE)
    def put(self, request: Request):
        return result.success(
            ModelSerializer.Create(data={**request.data, 'user_id': str(request.user.id)}).insert(request.user.id,
                                                                                                  with_valid=True))

    @action(methods=['GET'], detail=False)
    @swagger_auto_schema(operation_summary=_('Get model list'),
                         operation_id=_('Get model list'),
                         manual_parameters=ModelOpenApiSerializer.ModelQueryApi.get_request_params_api()
        , tags=[_('model')])
    @has_permissions(PermissionConstants.MODEL_READ)
    def get(self, request: Request):
        return result.success(
            ModelSerializer.Query(
                data={**query_params_to_single_dict(request.query_params), 'user_id': request.user.id}).list(
                with_valid=True))

    class Operate(APIView):
        authentication_classes = [TokenAuth]

        @action(methods=['PUT'], detail=False)
        @swagger_auto_schema(operation_summary=_('Update model'),
                             operation_id=_('Update model'),
                             request_body=ModelOpenApiSerializer.ModelEditApi.get_request_body_api()
            , tags=[_('model')])
        @has_permissions(PermissionConstants.MODEL_CREATE)
        def put(self, request: Request, model_id: str):
            return result.success(
                ModelSerializer.Operate(data={'id': model_id, 'user_id': request.user.id}).edit(request.data,
                                                                                                str(request.user.id)))

        @action(methods=['DELETE'], detail=False)
        @swagger_auto_schema(operation_summary=_('Delete model'),
                             operation_id=_('Delete model'),
                             responses=result.get_api_boolean_response()
            , tags=[_('model')])
        @has_permissions(PermissionConstants.MODEL_DELETE)
        def delete(self, request: Request, model_id: str):
            return result.success(
                ModelSerializer.Operate(data={'id': model_id, 'user_id': request.user.id}).delete())

        @action(methods=['GET'], detail=False)
        @swagger_auto_schema(operation_summary=_('Query model details'),
                             operation_id=_('Query model details'),
                             tags=[_('model')])
        @has_permissions(PermissionConstants.MODEL_READ)
        def get(self, request: Request, model_id: str):
            return result.success(
                ModelSerializer.Operate(data={'id': model_id, 'user_id': request.user.id}).one(with_valid=True))

    class ModelMeta(APIView):
        authentication_classes = [TokenAuth]

        @action(methods=['GET'], detail=False)
        @swagger_auto_schema(operation_summary=_(
            'Query model meta information, this interface does not carry authentication information'),
            operation_id=_(
                'Query model meta information, this interface does not carry authentication information'),
            tags=[_('model')])
        @has_permissions(PermissionConstants.MODEL_READ)
        def get(self, request: Request, model_id: str):
            return result.success(
                ModelSerializer.Operate(data={'id': model_id, 'user_id': request.user.id}).one_meta(with_valid=True))

    class ModelParamsForm(APIView):
        authentication_classes = [TokenAuth]

        @action(methods=['GET'], detail=False)
        @swagger_auto_schema(operation_summary=_('Get model parameter form'),
                             operation_id=_('Get model parameter form'),
                             tags=[_('model')])
        @has_permissions(PermissionConstants.MODEL_READ)
        def get(self, request: Request, model_id: str):
            return result.success(
                ModelSerializer.ModelParams(data={'id': model_id, 'user_id': request.user.id}).get_model_params())

        @action(methods=['PUT'], detail=False)
        @swagger_auto_schema(operation_summary=_('Save model parameter form'),
                             operation_id=_('Save model parameter form'),
                             tags=[_('model')])
        @has_permissions(PermissionConstants.MODEL_READ)
        def put(self, request: Request, model_id: str):
            return result.success(
                ModelSerializer.ModelParamsForm(data={'id': model_id, 'user_id': request.user.id})
                .save_model_params_form(request.data))