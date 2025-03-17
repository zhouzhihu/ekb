# -*- coding: utf-8 -*-
"""
    @project: ekb
    @Author：13560107927
    @file： urls.py
    @date：2025/3/15 星期六 15:41 
    @desc: user模块的URL配置
"""
from . import views
from django.urls import path

urlpatterns = [
    path('user', views.User.as_view(), name='user'),
    path('user/login', views.Login.as_view(), name='login'),
    path('user/logout', views.Logout.as_view(), name='logout'),
]
