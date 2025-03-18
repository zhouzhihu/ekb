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
    path('user', views.UserView.as_view(), name="profile"),
    path('user/list', views.UserView.Query.as_view()),
    path('user/language', views.UserLanguageView.as_view(), name='language'),
    path('user/login', views.LoginView.as_view(), name='login'),
    path('user/logout', views.LogoutView.as_view(), name='logout'),
    path('user/register', views.RegisterView.as_view(), name="register"),
    path("user/re_password", views.ResetPasswordView.as_view(), name='re_password'),
    path("user/current/reset_password", views.ResetCurrentUserPasswordView.as_view(), name="reset_password_current"),
    path("user_manage", views.UserManageView.as_view(), name="user_manage"),
    path("user_manage/<str:user_id>", views.UserManageView.Operate.as_view(), name="user_manage_operate"),
    path("user_manage/<str:user_id>/re_password", views.UserManageView.RePassword.as_view(),
         name="user_manage_re_password"),
    path("user_manage/<int:current_page>/<int:page_size>", views.UserManageView.Page.as_view(),
         name="user_manage_page"),
]
