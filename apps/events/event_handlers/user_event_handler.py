# -*- coding: utf-8 -*-
"""
    @project: ekb
    @Author：13560107927
    @file： user_event_handler.py
    @date：2025/3/25 星期二 10:57 
    @desc:
"""
from events.user_event import user_login, user_logout
from schedule.user_login import login
from schedule.user_logout import logout

@user_login.connect
def login_handle(sender, **kwargs):
    token = sender
    login.delay(token)

@user_logout.connect
def logout_handle(sender, **kwargs):
    token = sender
    logout.delay(token)
