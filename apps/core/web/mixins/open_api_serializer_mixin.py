# -*- coding: utf-8 -*-
"""
    @project: ekb
    @Author：13560107927
    @file： open_api_serializer_mixin.py
    @date：2025/3/17 星期一 14:10 
    @desc:
"""
from rest_framework import serializers

class OpenApiSerializerMixin(serializers.Serializer):
    @staticmethod
    def get_request_params_api():
        pass

    @staticmethod
    def get_request_body_api():
        pass

    @staticmethod
    def get_response_body_api():
        pass