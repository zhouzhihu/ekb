# -*- coding: utf-8 -*-
"""
    @project: ekb
    @Author：13560107927
    @file： exceptions.py
    @date：2025/3/16 星期日 18:02 
    @desc: 项目自定义异常
"""
from rest_framework import status

class EkbApiException(Exception):
    """
    项目内异常
    """
    status_code = status.HTTP_200_OK
    def __init__(self, code, message):
        self.code = code
        self.message = message

class EkbNotFound404(EkbApiException):
    """
    未认证(未登录)异常
    """
    status_code = status.HTTP_404_NOT_FOUND
    def __init__(self, code, message):
        self.code = code
        self.message = message

class EkbAuthenticationFailed(EkbApiException):
    """
    未认证(未登录)异常
    """
    status_code = status.HTTP_401_UNAUTHORIZED
    def __init__(self, code, message):
        self.code = code
        self.message = message

class EkbUnauthorizedFailed(EkbApiException):
    """
    未授权(没有权限)异常
    """
    status_code = status.HTTP_403_FORBIDDEN
    def __init__(self, code, message):
        self.code = code
        self.message = message

class EkbEmbedIdentityFailed(EkbApiException):
    """
    嵌入cookie异常
    """
    status_code = 460
    def __init__(self, code, message):
        self.code = code
        self.message = message

class EkbChatNumOutOfBoundsFailed(EkbApiException):
    """
      访问次数超过今日访问量
    """
    status_code = 461
    def __init__(self, code, message):
        self.code = code
        self.message = message

class EkbChatException(EkbApiException):
    """
    对话异常
    """
    status_code = 500
    def __init__(self, code, message):
        self.code = code
        self.message = message