# -*- coding: utf-8 -*-
"""
    @project: ekb
    @Author：13560107927
    @file： application_key.py
    @date：2025/3/16 星期日 22:53 
    @desc:
"""
from django.db.models import QuerySet
from django.utils.translation import gettext_lazy as _

from application.models.api_key_model import ApplicationApiKey
from core.auth.authentication_constants import Permission, Group, Operate, Auth, RoleConstants
from core.auth.authentication_type import AuthenticationType
from core.auth.handle.auth_base_handle import AuthBaseHandler
from core.exception.exceptions import EkbAuthenticationFailed


class ApplicationKey(AuthBaseHandler):
    def support(self, request, token: str, get_token_details):
        return str(token).startswith("application-")

    def handle(self, request, token: str, get_token_details):
        application_api_key = QuerySet(ApplicationApiKey).filter(secret_key=token).first()
        if application_api_key is None:
            raise EkbAuthenticationFailed(500, _('Secret key is invalid'))
        if not application_api_key.is_active:
            raise EkbAuthenticationFailed(500, _('Secret key is invalid'))
        permission_list = [Permission(group=Group.APPLICATION,
                                      operate=Operate.USE,
                                      dynamic_tag=str(
                                          application_api_key.application_id)),
                           Permission(group=Group.APPLICATION,
                                      operate=Operate.MANAGE,
                                      dynamic_tag=str(
                                          application_api_key.application_id))
                           ]
        return application_api_key.user, Auth(role_list=[RoleConstants.APPLICATION_KEY],
                                              permission_list=permission_list,
                                              application_id=application_api_key.application_id,
                                              client_id=str(application_api_key.id),
                                              client_type=AuthenticationType.API_KEY.value,
                                              current_role=RoleConstants.APPLICATION_KEY
                                              )