# -*- coding: utf-8 -*-
"""
    @project: ekb
    @Author：13560107927
    @file： url_util.py
    @date：2025/3/30 星期日 15:32 
    @desc:
"""
from urllib.parse import urlparse, ParseResult

def get_base_url(url: str):
    parse = urlparse(url)
    result_url = ParseResult(scheme=parse.scheme, netloc=parse.netloc, path=parse.path, params='',
                             query='',
                             fragment='').geturl()
    return result_url[:-1] if result_url.endswith("/") else result_url