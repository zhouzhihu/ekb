# -*- coding: utf-8 -*-
"""
    @project: ekb
    @Author：13560107927
    @file： problem_serializers.py
    @date：2025/4/21 星期一 10:26 
    @desc:
"""
from rest_framework import serializers
from django.utils.translation import gettext_lazy as _

from core.utils.field_message import ErrMessage


class ProblemInstanceSerializer(serializers.Serializer):
    id = serializers.CharField(required=False, error_messages=ErrMessage.char(_('problem id')))

    content = serializers.CharField(required=True, max_length=256, error_messages=ErrMessage.char(_('content')))