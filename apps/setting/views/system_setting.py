# -*- coding: utf-8 -*-
"""
    @project: ekb
    @Author：13560107927
    @file： system_setting.py
    @date：2025/3/18 星期二 15:05 
    @desc:
"""
from drf_yasg.utils import swagger_auto_schema
from rest_framework.decorators import action
from rest_framework.request import Request
from rest_framework.views import APIView
from django.utils.translation import gettext_lazy as _

from core.auth import TokenAuth
from core.auth.authentication import has_permissions
from core.auth.authentication_constants import RoleConstants
from core.web import result
from setting.serializers.system_setting_open_api_serializers import SystemSettingEmailApi
from setting.serializers.system_setting_serializers import SystemSettingSerializer


class SystemSettingView(APIView):
    class Email(APIView):
        authentication_classes = [TokenAuth]

        @action(methods=['PUT'], detail=False)
        @swagger_auto_schema(operation_summary=_('Create or update email settings'),
                             operation_id=_('Create or update email settings'),
                             request_body=SystemSettingEmailApi.get_request_body_api(), tags=[_('Email settings')],
                             responses=result.get_api_response(SystemSettingEmailApi.get_response_body_api()))
        @has_permissions(RoleConstants.ADMIN)
        def put(self, request: Request):
            return result.success(
                SystemSettingSerializer.EmailSerializer.Create(
                    data=request.data).update_or_save())

        @action(methods=['POST'], detail=False)
        @swagger_auto_schema(operation_summary=_('Test email settings'),
                             operation_id=_('Test email settings'),
                             request_body=SystemSettingEmailApi.get_request_body_api(),
                             responses=result.get_api_boolean_response(),
                             tags=[_('Email settings')])
        @has_permissions(RoleConstants.ADMIN)
        def post(self, request: Request):
            return result.success(
                SystemSettingSerializer.EmailSerializer.Create(
                    data=request.data).is_valid())

        @action(methods=['GET'], detail=False)
        @swagger_auto_schema(operation_summary=_('Get email settings'),
                             operation_id=_('Get email settings'),
                             responses=result.get_api_response(SystemSettingEmailApi.get_response_body_api()),
                             tags=[_('Email settings')])
        @has_permissions(RoleConstants.ADMIN)
        def get(self, request: Request):
            return result.success(
                SystemSettingSerializer.EmailSerializer.one())