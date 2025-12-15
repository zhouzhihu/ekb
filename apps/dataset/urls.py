# -*- coding: utf-8 -*-
"""
    @project: ekb
    @Author：13560107927
    @file： urls.py
    @date：2025/4/1 星期二 18:35 
    @desc:
"""
from . import views
from django.urls import path

app_name = "dataset"
urlpatterns = [
    path('dataset', views.Dataset.as_view(), name="dataset"),
    path('dataset/<int:current_page>/<int:page_size>', views.Dataset.Page.as_view(), name="dataset"),
    path('dataset/<str:dataset_id>', views.Dataset.Operate.as_view(), name="dataset_key"),
    path('dataset/<str:dataset_id>/re_embedding', views.Dataset.Embedding.as_view(), name="dataset_key"),
    path('dataset/<str:dataset_id>/hit_test', views.Dataset.HitTest.as_view()),
    path('dataset/<str:dataset_id>/model', views.Dataset.Model.as_view()),

    # path('dataset/<str:dataset_id>/document', views.Document.as_view(), name='document'),
]