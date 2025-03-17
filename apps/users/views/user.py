# -*- coding: utf-8 -*-
"""
    @project: ekb
    @Author：13560107927
    @file： user.py
    @date：2025/3/15 星期六 15:05 
    @desc:
"""
import logging
from django.core import cache
from drf_yasg.utils import swagger_auto_schema
from django.utils.translation import gettext_lazy as _
from rest_framework.permissions import AllowAny
from rest_framework.views import APIView, Request
from rest_framework.decorators import action, permission_classes
from core.auth import TokenAuth
from core.web import result
from core.web.result import get_api_response
from users.serializers.user_open_api_serializers import LoginOpenApiSerializer, LogoutOpenApiSerializer
from users.serializers.user_serializers import LoginSerializer
from web.settings import JWT_AUTH

logger = logging.getLogger("ekb")
logger_error = logging.getLogger("ekb_error")

token_cache = cache.caches['token_cache']

class User(APIView):
    authentication_classes = [TokenAuth]

    @action(detail=False, methods=['GET'])
    def get(self, request: Request):
        logger.info(f"request.method: {request.method}")
        logger.info(f"request.path: {request.path}")
        logger_error.error(f"request.method: {request.method}")
        return result.success(["request ok"])

class Login(APIView):
    @action(detail=False, methods=['POST'])
    @swagger_auto_schema(operation_summary=_("Log in"),
                         operation_id=_("Log in"),
                         request_body=LoginOpenApiSerializer.get_request_body_api(),
                         responses=get_api_response(LoginOpenApiSerializer.get_response_body_api()),
                         security=[],
                         tags=[_("User")])
    def post(self, request):
        login_result = LoginSerializer(data=request.data)
        user = login_result.is_valid(raise_exception=True)
        token = login_result.get_user_token()
        token_cache.set(token, user, timeout=JWT_AUTH['JWT_EXPIRATION_DELTA'])
        return result.success(token)

class Logout(APIView):
    authentication_classes = [TokenAuth]

    @action(detail=False, methods=['POST'])
    @permission_classes((AllowAny,))
    @swagger_auto_schema(operation_summary=_("Sign out"),
                         operation_id=_("Sign out"),
                         responses=get_api_response(LogoutOpenApiSerializer.get_response_body_api()),
                         tags=[_("User")])
    def post(self, request):
        token_cache.delete(request.META.get('HTTP_AUTHORIZATION'))
        return result.success(True)