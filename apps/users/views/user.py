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
from drf_yasg import openapi
from drf_yasg.utils import swagger_auto_schema
from django.utils.translation import gettext_lazy as _
from rest_framework.permissions import AllowAny
from rest_framework.views import APIView, Request
from rest_framework.decorators import action, permission_classes

from configs import ekb_config
from core.auth import TokenAuth
from core.auth.authentication import has_permissions
from core.auth.authentication_constants import PermissionConstants, ViewPermission, RoleConstants, CompareConstants
from core.web import result
from core.web.result import get_api_response, get_api_boolean_response
from events.user_event import user_login, user_logout
from users.serializers.user_open_api_serializers import LoginOpenApiSerializer, \
    RegisterOpenApiSerializer, ResetPasswordOpenApiSerializer, UserProfileOpenApiSerializer, UserOpenApiSerializer, \
    UserInstanceOpenApiSerializer, UserManageOpenApiSerializer
from users.serializers.user_serializers import LoginSerializer, RegisterSerializer, ResetPasswordSerializer, \
    UserProfileSerializer, UserLanguageSerializer, UserSerializer, UserManageSerializer

token_cache = cache.caches['token_cache']

class UserView(APIView):
    authentication_classes = [TokenAuth]

    @action(methods=['GET'], detail=False)
    @swagger_auto_schema(operation_summary=_("Get current user information"),
                         operation_id=_("Get current user information"),
                         responses=result.get_api_response(UserProfileOpenApiSerializer.get_response_body_api()),
                         tags=[_("User")])
    @has_permissions(PermissionConstants.USER_READ)
    def get(self, request: Request):
        return result.success(UserProfileSerializer.get_user_profile(request.user))

    class Query(APIView):
        authentication_classes = [TokenAuth]

        @action(methods=['GET'], detail=False)
        @swagger_auto_schema(operation_summary=_("Get user list"),
                             operation_id=_("Get user list"),
                             manual_parameters=UserOpenApiSerializer.Query.get_request_params_api(),
                             responses=result.get_api_array_response(UserOpenApiSerializer.Query.get_response_body_api()),
                             tags=[_("User")])
        @has_permissions(PermissionConstants.USER_READ)
        def get(self, request: Request):
            return result.success(
                UserSerializer.Query(data={'email_or_username': request.query_params.get('email_or_username')}).list())

class UserManageView(APIView):
    authentication_classes = [TokenAuth]

    @action(methods=['POST'], detail=False)
    @swagger_auto_schema(operation_summary=_("Add user"),
                         operation_id=_("Add user"),
                         request_body=UserManageOpenApiSerializer.UserInstance.get_request_body_api(),
                         responses=result.get_api_response(UserInstanceOpenApiSerializer.get_response_body_api()),
                         tags=[_("User management")]
                         )
    @has_permissions(ViewPermission(
        [RoleConstants.ADMIN],
        [PermissionConstants.USER_READ],
        compare=CompareConstants.AND))
    def post(self, request: Request):
        return result.success(UserManageSerializer().save(request.data))

    class Page(APIView):
        authentication_classes = [TokenAuth]

        @action(methods=['GET'], detail=False)
        @swagger_auto_schema(operation_summary=_("Get user paginated list"),
                             operation_id=_("Get user paginated list"),
                             tags=[_("User management")],
                             manual_parameters=UserManageOpenApiSerializer.Query.get_request_params_api(),
                             responses=result.get_page_api_response(UserInstanceOpenApiSerializer.get_response_body_api()),
                             )
        @has_permissions(ViewPermission(
            [RoleConstants.ADMIN],
            [PermissionConstants.USER_READ],
            compare=CompareConstants.AND))
        def get(self, request: Request, current_page, page_size):
            d = UserManageSerializer.Query(
                data={'email_or_username': request.query_params.get('email_or_username', None),
                      'user_id': str(request.user.id)})
            return result.success(d.page(current_page, page_size))

    class RePassword(APIView):
        authentication_classes = [TokenAuth]

        @action(methods=['PUT'], detail=False)
        @swagger_auto_schema(operation_summary=_("Change password"),
                             operation_id=_("Change password"),
                             manual_parameters=UserInstanceOpenApiSerializer.get_request_params_api(),
                             request_body=UserManageOpenApiSerializer.RePasswordInstance.get_request_body_api(),
                             responses=result.get_api_boolean_response(),
                             tags=[_("User management")])
        @has_permissions(ViewPermission(
            [RoleConstants.ADMIN],
            [PermissionConstants.USER_READ],
            compare=CompareConstants.AND))
        def put(self, request: Request, user_id):
            return result.success(
                UserManageSerializer.Operate(data={'id': user_id}).re_password(request.data, with_valid=True))

    class Operate(APIView):
        authentication_classes = [TokenAuth]

        @action(methods=['DELETE'], detail=False)
        @swagger_auto_schema(operation_summary=_("Delete user"),
                             operation_id=_("Delete user"),
                             manual_parameters=UserInstanceOpenApiSerializer.get_request_params_api(),
                             responses=result.get_api_boolean_response(),
                             tags=[_("User management")])
        @has_permissions(ViewPermission(
            [RoleConstants.ADMIN],
            [PermissionConstants.USER_READ],
            compare=CompareConstants.AND))
        def delete(self, request: Request, user_id):
            return result.success(UserManageSerializer.Operate(data={'id': user_id}).delete(with_valid=True))

        @action(methods=['GET'], detail=False)
        @swagger_auto_schema(operation_summary=_("Get user information"),
                             operation_id=_("Get user information"),
                             manual_parameters=UserInstanceOpenApiSerializer.get_request_params_api(),
                             responses=result.get_api_response(UserInstanceOpenApiSerializer.get_response_body_api()),
                             tags=[_("User management")]
                             )
        @has_permissions(ViewPermission(
            [RoleConstants.ADMIN],
            [PermissionConstants.USER_READ],
            compare=CompareConstants.AND))
        def get(self, request: Request, user_id):
            return result.success(UserManageSerializer.Operate(data={'id': user_id}).one(with_valid=True))

        @action(methods=['PUT'], detail=False)
        @swagger_auto_schema(operation_summary=_("Update user information"),
                             operation_id=_("Update user information"),
                             manual_parameters=UserInstanceOpenApiSerializer.get_request_params_api(),
                             request_body=UserManageOpenApiSerializer.UserEditInstance.get_request_body_api(),
                             responses=result.get_api_response(UserInstanceOpenApiSerializer.get_response_body_api()),
                             tags=[_("User management")]
                             )
        @has_permissions(ViewPermission(
            [RoleConstants.ADMIN],
            [PermissionConstants.USER_READ],
            compare=CompareConstants.AND))
        def put(self, request: Request, user_id):
            return result.success(
                UserManageSerializer.Operate(data={'id': user_id}).edit(request.data, with_valid=True))

class UserLanguageView(APIView):
    authentication_classes = [TokenAuth]

    @action(methods=['POST'], detail=False)
    @swagger_auto_schema(operation_summary=_("Switch Language"),
                         operation_id=_("Switch Language"),
                         request_body=openapi.Schema(
                             type=openapi.TYPE_OBJECT,
                             required=['language'],
                             properties={
                                 'language': openapi.Schema(type=openapi.TYPE_STRING, title=_("language"),
                                                            description=_("language")),
                             }
                         ),
                         responses=get_api_boolean_response(),
                         tags=[_("User")])
    def post(self, request: Request):
        data = {**request.data, 'user_id': request.user.id}
        return result.success(UserLanguageSerializer(data=data).switch())

class LoginView(APIView):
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
        token_cache.set(token, user, timeout=ekb_config.JWT_EXPIRATION_DELTA)
        user_login.send(token)
        return result.success(token)

class LogoutView(APIView):
    authentication_classes = [TokenAuth]

    @action(detail=False, methods=['POST'])
    @permission_classes((AllowAny,))
    @swagger_auto_schema(operation_summary=_("Sign out"),
                         operation_id=_("Sign out"),
                         responses=get_api_boolean_response(),
                         tags=[_("User")])
    def post(self, request):
        token_cache.delete(request.META.get('HTTP_AUTHORIZATION'))
        user_logout.send(request.META.get('HTTP_AUTHORIZATION'))
        return result.success(True)

class ResetCurrentUserPasswordView(APIView):
    authentication_classes = [TokenAuth]

    @action(detail=False, methods=['POST'])
    @swagger_auto_schema(operation_summary=_("Modify current user password"),
                         operation_id=_("Modify current user password"),
                         request_body=openapi.Schema(
                             type=openapi.TYPE_OBJECT,
                             required=["password", 're_password'],
                             properties={
                                 'password': openapi.Schema(type=openapi.TYPE_STRING, title=_("Password"), description=_("Password")),
                                 're_password': openapi.Schema(type=openapi.TYPE_STRING, title=_("Confirm Password"), description=_("Confirm Password"))
                                }
                         ),
                         responses=get_api_boolean_response(),
                         tags=[_("User")])
    def post(self, request):
        data = {'email': request.user.email}
        data.update(request.data)
        serializer_obj = ResetPasswordSerializer(data=data)
        return result.success(serializer_obj.reset_password())

class RegisterView(APIView):
    @action(methods=['POST'], detail=False)
    @permission_classes((AllowAny,))
    @swagger_auto_schema(operation_summary=_("User registration"),
                         operation_id=_("User registration"),
                         request_body=RegisterOpenApiSerializer.get_request_body_api(),
                         responses=get_api_boolean_response(),
                         security=[],
                         tags=[_("User")])
    def post(self, request: Request):
        serializer_obj = RegisterSerializer(data=request.data)
        if serializer_obj.is_valid(raise_exception=True):
            serializer_obj.save()
            return result.success(True)

class ResetPasswordView(APIView):
    @action(methods=['POST'], detail=False)
    @permission_classes((AllowAny,))
    @swagger_auto_schema(operation_summary=_("Change password"),
                         operation_id=_("Change password"),
                         request_body=ResetPasswordOpenApiSerializer.get_request_body_api(),
                         responses=get_api_boolean_response(),
                         security=[],
                         tags=[_("User")])
    def post(self, request: Request):
        serializer_obj = ResetPasswordSerializer(data=request.data)
        return result.success(serializer_obj.reset_password())
