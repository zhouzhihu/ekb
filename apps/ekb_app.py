# -*- coding: utf-8 -*-
"""
    @project: ekb
    @Author：13560107927
    @file： ekb_app.py
    @date：2025/3/22 星期六 15:33 
    @desc:
"""
import os
import django
from django.core.handlers.wsgi import WSGIHandler

from core.utils.instance_util import DBModelManage


class EkbApp(WSGIHandler):
    def __init__(self):
        os.environ.setdefault("DJANGO_SETTINGS_MODULE", "configs.django.settings")
        django.setup()
        DBModelManage.init()
        super().__init__()

