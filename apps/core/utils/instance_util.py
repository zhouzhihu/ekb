# -*- coding: utf-8 -*-
"""
    @project: ekb
    @Author：13560107927
    @file： instance_util.py
    @date：2025/3/16 星期日 23:01 
    @desc:
"""
from importlib import import_module

def new_instance_by_class_path(class_path: str):
    parts = class_path.rpartition('.')
    package_path = parts[0]
    class_name = parts[2]
    module = import_module(package_path)
    handler_class = getattr(module, class_name)
    return handler_class()