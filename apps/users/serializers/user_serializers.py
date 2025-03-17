# -*- coding: utf-8 -*-
"""
    @project: ekb
    @Author：13560107927
    @file： user_serializers.py
    @date：2025/3/17 星期一 10:32 
    @desc:
"""
import re
import uuid

from django.core import signing, validators
from django.db import transaction
from django.db.models import QuerySet, Q
from rest_framework import serializers
from django.utils.translation import gettext_lazy as _
from core.auth.authentication_constants import RoleConstants
from core.auth.authentication_type import AuthenticationType
from core.exception.exception_constants import ExceptionConstants
from core.exception.exceptions import EkbApiException
from core.utils.field_message import ErrMessage
from users.models.user import password_encrypt, User

class LoginSerializer(serializers.Serializer):
    username = serializers.CharField(required=True,
                                     error_messages=ErrMessage.char(_("Username")))

    password = serializers.CharField(required=True, error_messages=ErrMessage.char(_("Password")))

    def is_valid(self, *, raise_exception=False):
        """
        校验参数
        :param raise_exception: Whether to throw an exception can only be True
        :return: User information
        """
        super().is_valid(raise_exception=True)
        username = self.data.get("username")
        password = password_encrypt(self.data.get("password"))
        user = QuerySet(User).filter(Q(username=username,
                                       password=password) | Q(email=username,
                                                              password=password)).first()
        if user is None:
            raise ExceptionConstants.INCORRECT_USERNAME_AND_PASSWORD.value.to_ekb_api_exception()
        if not user.is_active:
            raise EkbApiException(1005, _("The user has been disabled, please contact the administrator!"))
        return user

    def get_user_token(self):
        """
        Get user token
        :return: User Token (authentication information)
        """
        user = self.is_valid()
        token = signing.dumps({'username': user.username, 'id': str(user.id), 'email': user.email,
                               'type': AuthenticationType.USER.value})
        return token

    class Meta:
        model = User
        fields = '__all__'

class RegisterSerializer(serializers.Serializer):
    email = serializers.EmailField(
        required=True,
        error_messages=ErrMessage.char(_("Email")),
        validators=[validators.EmailValidator(message=ExceptionConstants.EMAIL_FORMAT_ERROR.value.message,
                                              code=ExceptionConstants.EMAIL_FORMAT_ERROR.value.code)])

    username = serializers.CharField(required=True,
                                     error_messages=ErrMessage.char(_("Username")),
                                     max_length=20,
                                     min_length=6,
                                     validators=[
                                         validators.RegexValidator(regex=re.compile("^.{6,20}$"),
                                                                   message=_("Username must be 6-20 characters long"))
                                     ])
    password = serializers.CharField(required=True, error_messages=ErrMessage.char(_("Password")),
                                     validators=[validators.RegexValidator(regex=re.compile(
                                         "^(?![a-zA-Z]+$)(?![A-Z0-9]+$)(?![A-Z_!@#$%^&*`~.()-+=]+$)(?![a-z0-9]+$)(?![a-z_!@#$%^&*`~()-+=]+$)"
                                         "(?![0-9_!@#$%^&*`~()-+=]+$)[a-zA-Z0-9_!@#$%^&*`~.()-+=]{6,20}$")
                                         , message=_(
                                             "The password must be 6-20 characters long and must be a combination of letters, numbers, and special characters."))])

    re_password = serializers.CharField(required=True,
                                        error_messages=ErrMessage.char(_("Confirm Password")),
                                        validators=[validators.RegexValidator(regex=re.compile(
                                            "^(?![a-zA-Z]+$)(?![A-Z0-9]+$)(?![A-Z_!@#$%^&*`~.()-+=]+$)(?![a-z0-9]+$)(?![a-z_!@#$%^&*`~()-+=]+$)"
                                            "(?![0-9_!@#$%^&*`~()-+=]+$)[a-zA-Z0-9_!@#$%^&*`~.()-+=]{6,20}$")
                                            , message=_(
                                                "The password must be 6-20 characters long and must be a combination of letters, numbers, and special characters."))])

    class Meta:
        model = User
        fields = '__all__'

    def is_valid(self, *, raise_exception=False):
        super().is_valid(raise_exception=True)
        if self.data.get('password') != self.data.get('re_password'):
            raise ExceptionConstants.PASSWORD_NOT_EQ_RE_PASSWORD.value.to_ekb_api_exception()
        username = self.data.get("username")
        email = self.data.get("email")
        u = QuerySet(User).filter(Q(username=username) | Q(email=email)).first()
        if u is not None:
            if u.email == email:
                raise ExceptionConstants.EMAIL_IS_EXIST.value.to_app_api_exception()
            if u.username == username:
                raise ExceptionConstants.USERNAME_IS_EXIST.value.to_app_api_exception()
        return True

    @transaction.atomic
    def save(self, **kwargs):
        m = User(
            **{'id': uuid.uuid1(), 'email': self.data.get("email"), 'username': self.data.get("username"),
               'role': RoleConstants.USER.name})
        m.set_password(self.data.get("password"))
        m.save()
        # Team(**{'user': m, 'name': m.username + _("team")}).save()