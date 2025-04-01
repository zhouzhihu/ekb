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
    path('provider', views.ProviderView.as_view(), name='provider'),
    path('provider/model_type_list', views.ProviderView.ModelTypeList.as_view(), name="provider/model_type_list"),
    path('provider/model_list', views.ProviderView.ModelList.as_view(), name="provider/model_name_list"),
    path('provider/model_params_form', views.ProviderView.ModelParamsForm.as_view(), name="provider/model_params_form"),
    path('provider/model_form', views.ProviderView.ModelForm.as_view(), name="provider/model_form"),
    path('model', views.ModelView.as_view(), name='model'),
    path('model/<str:model_id>', views.ModelView.Operate.as_view(), name='model/operate'),
    path('model/<str:model_id>/meta', views.ModelView.ModelMeta.as_view(), name='model/operate/meta'),
    path('model/<str:model_id>/model_params_form', views.ModelView.ModelParamsForm.as_view(), name='model/model_params_form'),
]
