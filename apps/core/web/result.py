# -*- coding: utf-8 -*-
"""
    @project: ekb
    @Author：13560107927
    @file： result.py
    @date：2025/3/16 星期日 10:59 
    @desc: response响应对象封装
"""
from typing import List
from django.http import JsonResponse
from django.utils.translation import gettext_lazy as _
from drf_yasg import openapi
from rest_framework import status

class Page(dict):
    """
    分页对象
    """
    def __init__(self, total: int, records: List, current_page: int, page_size: int, **kwargs):
        super().__init__(**{'total': total, 'records': records, 'current': current_page, 'size': page_size})

def get_page_request_params(other_request_params=None):
    if other_request_params is None:
        other_request_params = []
    current_page = openapi.Parameter(name='current_page',
                                     in_=openapi.IN_PATH,
                                     type=openapi.TYPE_INTEGER,
                                     required=True,
                                     description=_('current page'))

    page_size = openapi.Parameter(name='page_size',
                                  in_=openapi.IN_PATH,
                                  type=openapi.TYPE_INTEGER,
                                  required=True,
                                  description=_('page size'))
    result = [current_page, page_size]
    for other_request_param in other_request_params:
        result.append(other_request_param)
    return result


def get_page_api_response(response_data_schema: openapi.Schema):
    """
        获取统一返回 响应Api
    """
    return openapi.Responses(responses={200: openapi.Response(description=_('response parameters'),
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
                                                                      "data": openapi.Schema(
                                                                          type=openapi.TYPE_OBJECT,
                                                                          properties={
                                                                              'total': openapi.Schema(
                                                                                  type=openapi.TYPE_INTEGER,
                                                                                  title=_('total number of data'),
                                                                                  default=1,
                                                                                  description=_('total number of data')),
                                                                              "records": openapi.Schema(
                                                                                  type=openapi.TYPE_ARRAY,
                                                                                  items=response_data_schema),
                                                                              "current": openapi.Schema(
                                                                                  type=openapi.TYPE_INTEGER,
                                                                                  title=_('current page'),
                                                                                  default=1,
                                                                                  description=_('current page')),
                                                                              "size": openapi.Schema(
                                                                                  type=openapi.TYPE_INTEGER,
                                                                                  title=_('page size'),
                                                                                  default=10,
                                                                                  description=_('page size'))

                                                                          }
                                                                      )

                                                                  }
                                                              ),
                                                              )})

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

def get_api_int_response():
    """
    返回值为Integer默认响应
    """
    return get_api_response(openapi.Schema(type=openapi.TYPE_INTEGER))

def get_api_array_response(response_data_schema: openapi.Schema):
    """
    返回值为数组响应Api
    """
    return get_api_response(openapi.Schema(type=openapi.TYPE_ARRAY, items=response_data_schema))