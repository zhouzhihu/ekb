# -*- coding: utf-8 -*-
"""
    @project: ekb
    @Author：13560107927
    @file： model_mixin.py
    @date：2025/3/17 星期一 10:22 
    @desc:
"""
from django.db import models

class ModelMixin(models.Model):
    create_time = models.DateTimeField(verbose_name="创建时间", auto_now_add=True)
    update_time = models.DateTimeField(verbose_name="修改时间", auto_now=True)

    class Meta:
        abstract = True
        ordering = ['create_time']