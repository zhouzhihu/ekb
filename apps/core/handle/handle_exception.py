# -*- coding: utf-8 -*-
"""
    @project: ekb
    @Author：13560107927
    @file： handle_exception.py
    @date：2025/3/16 星期日 18:21 
    @desc:
"""
import logging
import traceback
from rest_framework.exceptions import APIException, ErrorDetail, ValidationError
from rest_framework.views import exception_handler
from core.web import result
from core.exception.exceptions import EkbApiException

def validation_error_to_result(exc: ValidationError):
    """
    校验异常转响应对象
    :param exc: 校验异常
    :return: 接口响应对象
    """
    try:
        v = find_err_detail(exc.detail)
        if v is None:
            return result.error(str(exc.detail))
        return result.error(str(v))
    except Exception as e:
        return result.error(str(exc.detail))

def find_err_detail(exc_detail):
    if isinstance(exc_detail, ErrorDetail):
        return exc_detail
    if isinstance(exc_detail, dict):
        keys = exc_detail.keys()
        for key in keys:
            _value = exc_detail[key]
            if isinstance(_value, list):
                return find_err_detail(_value)
            if isinstance(_value, ErrorDetail):
                return _value
            if isinstance(_value, dict) and len(_value.keys()) > 0:
                return find_err_detail(_value)
    if isinstance(exc_detail, list):
        for v in exc_detail:
            r = find_err_detail(v)
            if r is not None:
                return r

def handle_exception(exc, context):
    exception_class = exc.__class__
    response = exception_handler(exc, context)
    if issubclass(exception_class, APIException):
        return result.error(exc.detail)
    if issubclass(exception_class, ValidationError):
        return validation_error_to_result(exc)
    if issubclass(exception_class, EkbApiException):
        return result.Result(exc.code, exc.message, response_status=exc.status_code)
    if response is None:
        logging.getLogger("ekb_error").error(f'{str(exc)}:{traceback.format_exc()}')
        return result.error(str(exc))
    return response
