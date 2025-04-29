# -*- coding: utf-8 -*-
"""
    @project: ekb
    @Author：13560107927
    @file： exc.py
    @date：2025/4/28 星期一 11:54 
    @desc:
"""
class HttpRequestNodeError(ValueError):
    """Custom error for HTTP request node."""


class AuthorizationConfigError(HttpRequestNodeError):
    """Raised when authorization config is missing or invalid."""


class FileFetchError(HttpRequestNodeError):
    """Raised when a file cannot be fetched."""


class InvalidHttpMethodError(HttpRequestNodeError):
    """Raised when an invalid HTTP method is used."""


class ResponseSizeError(HttpRequestNodeError):
    """Raised when the response size exceeds the allowed threshold."""


class RequestBodyError(HttpRequestNodeError):
    """Raised when the request body is invalid."""


class InvalidURLError(HttpRequestNodeError):
    """Raised when the URL is invalid."""
