# -*- coding: utf-8 -*-
"""
    @project: ekb
    @Author：13560107927
    @file： user_token.py
    @date：2025/3/16 星期日 22:50 
    @desc:
"""
from django.core import cache
from django.db.models import QuerySet
from django.utils.translation import gettext_lazy as _

from configs import ekb_config
from core.auth.authentication_constants import RoleConstants, get_permission_list_by_role, Auth
from core.auth.authentication_type import AuthenticationType
from core.auth.handle.auth_base_handle import AuthBaseHandler
from core.exception.exceptions import EkbAuthenticationFailed
from users.models.user import User, get_user_dynamics_permission

token_cache = cache.caches['token_cache']

class UserToken(AuthBaseHandler):
    def support(self, request, token: str, get_token_details):
        auth_details = get_token_details()
        if auth_details is None:
            return False
        return 'id' in auth_details and auth_details.get('type') == AuthenticationType.USER.value

    def handle(self, request, token: str, get_token_details):
        cache_token = token_cache.get(token)
        if cache_token is None:
            raise EkbAuthenticationFailed(1002, _('Login expired'))
        auth_details = get_token_details()
        user = QuerySet(User).get(id=auth_details['id'])
        # 续期
        token_cache.touch(token, timeout=ekb_config.JWT_EXPIRATION_DELTA.total_seconds())
        rule = RoleConstants[user.role]
        permission_list = get_permission_list_by_role(RoleConstants[user.role])
        # 获取用户的应用和知识库的权限
        permission_list += get_user_dynamics_permission(str(user.id))
        return user, Auth(role_list=[rule],
                          permission_list=permission_list,
                          client_id=str(user.id),
                          client_type=AuthenticationType.USER.value,
                          current_role=rule)