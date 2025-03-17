# -*- coding: utf-8 -*-
"""
    @project: ekb
    @Author：13560107927
    @file： exception_constants.py
    @date：2025/3/17 星期一 10:42 
    @desc:
"""
from enum import Enum
from django.utils.translation import gettext_lazy as _
from core.exception.exceptions import EkbApiException

class ExceptionConstantsValue:
    def __init__(self, code, message):
        self.code = code
        self.message = message

    def get_code(self):
        return self.code

    def get_message(self):
        return self.message

    def to_ekb_api_exception(self):
        return EkbApiException(code=self.code, message=self.message)

class ExceptionConstants(Enum):
    INCORRECT_USERNAME_AND_PASSWORD = ExceptionConstantsValue(1000, _('The username or password is incorrect'))
    NOT_AUTHENTICATION = ExceptionConstantsValue(1001, _('Please log in first and bring the user Token'))
    EMAIL_SEND_ERROR = ExceptionConstantsValue(1002, _('Email sending failed'))
    EMAIL_FORMAT_ERROR = ExceptionConstantsValue(1003, _('Email format error'))
    EMAIL_IS_EXIST = ExceptionConstantsValue(1004, _('The email has been registered, please log in directly'))
    EMAIL_IS_NOT_EXIST = ExceptionConstantsValue(1005, _('The email is not registered, please register first'))
    CODE_ERROR = ExceptionConstantsValue(1005,
                                             _('The verification code is incorrect or the verification code has expired'))
    USERNAME_IS_EXIST = ExceptionConstantsValue(1006, _('The username has been registered, please log in directly'))
    USERNAME_ERROR = ExceptionConstantsValue(1006,
                                                 _('The username cannot be empty and must be between 6 and 20 characters long.'))
    PASSWORD_NOT_EQ_RE_PASSWORD = ExceptionConstantsValue(1007,
                                                              _('Password and confirmation password are inconsistent'))