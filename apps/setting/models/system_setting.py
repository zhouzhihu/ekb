# -*- coding: utf-8 -*-
"""
    @project: ekb
    @Author：13560107927
    @file： system_setting.py
    @date：2025/3/18 星期二 14:35 
    @desc:
"""

from django.db import models

from core.web.mixins.model_mixin import ModelMixin


class SettingType(models.IntegerChoices):
    """系统设置类型"""
    EMAIL = 0, '邮箱'

    RSA = 1, "私钥秘钥"


class SystemSetting(ModelMixin):
    """
     系统设置
    """
    type = models.IntegerField(primary_key=True, verbose_name='设置类型', choices=SettingType.choices,
                               default=SettingType.EMAIL)

    meta = models.JSONField(verbose_name="配置数据", default=dict)

    class Meta:
        db_table = "system_setting"