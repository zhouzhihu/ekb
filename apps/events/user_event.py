# -*- coding: utf-8 -*-
"""
    @project: ekb
    @Author：13560107927
    @file： user_event.py
    @date：2025/3/25 星期二 10:51 
    @desc:
"""
from blinker import signal

# 用户登录
user_login = signal('user_login')

#用户退出
user_logout = signal('user_logout')