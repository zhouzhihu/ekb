# -*- coding: utf-8 -*-
"""
    @project: ekb
    @Author：13560107927
    @file： result.py
    @date：2025/3/16 星期日 10:59 
    @desc: response响应对象封装
"""
from django.http import JsonResponse
from django.utils.translation import gettext_lazy as _
from drf_yasg import openapi
from rest_framework import status

class Result(JsonResponse):
    charset = 'utf-8'
    """
        接口统一返回对象
    """
    def __init__(self, code=200, message=_('Success'), data=None, response_status=status.HTTP_200_OK, **kwargs):
        back_info_dict = {"code": code, "message": message, 'data': data}
        super().__init__(data=back_info_dict, status=response_status, **kwargs)

def success(data, **kwargs):
    """
    返回一个成功的响应对象
    :param data: 接口响应数据
    :return: 请求响应对象
    """
    return Result(data=data, **kwargs)

def error(message, **kwargs):
    """
    返回一个失败的响应请求
    :param message: 错误提示
    :return: 接口响应对象
    """
    return Result(code=500, message=message, **kwargs)


def get_api_response(response_data_schema: openapi.Schema):
    """
    获取统一返回 响应Api
    """
    return openapi.Responses(responses={
        200: openapi.Response(
            description=_('response parameters'),
            schema=openapi.Schema(
                type=openapi.TYPE_OBJECT,
                properties={
                    'code': openapi.Schema(
                        type=openapi.TYPE_INTEGER,
                        title=_('response code'),
                        default=200,
                        description=_('success:200 fail:other')),
                    "message": openapi.Schema(
                        type=openapi.TYPE_STRING,
                        title=_('prompt'),
                        default=_('success'),
                        description=_('error prompt')),
                    "data": response_data_schema
                }
            ),
        )
    })

def get_api_boolean_response():
    """
    返回值为Boolean默认响应
    """
    return get_api_response(openapi.Schema(type=openapi.TYPE_BOOLEAN))

def get_api_array_response(response_data_schema: openapi.Schema):
    """
    返回值为数组响应Api
    """
    return get_api_response(openapi.Schema(type=openapi.TYPE_ARRAY, items=response_data_schema))