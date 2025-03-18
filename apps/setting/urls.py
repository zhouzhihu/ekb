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

app_name = "team"
urlpatterns = [
    path('team/member', views.TeamMemberView.as_view(), name="team"),
    path('team/member/_batch', views.TeamMemberView.Batch.as_view()),
    path('team/member/<str:member_id>', views.TeamMemberView.Operate.as_view(), name='member'),
    path('email_setting', views.SystemSettingView.Email.as_view(), name='email_setting'),
]
