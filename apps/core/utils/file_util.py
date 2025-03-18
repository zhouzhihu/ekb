# -*- coding: utf-8 -*-
"""
    @project: ekb
    @Author：13560107927
    @file： file_util.py
    @date：2025/3/18 星期二 9:16 
    @desc:
"""
def get_file_content(path):
    with open(path, "r", encoding='utf-8') as file:
        content = file.read()
    return content