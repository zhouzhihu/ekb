# -*- coding: utf-8 -*-
"""
    @project: ekb
    @Author：13560107927
    @file： paragraph_serializers.py
    @date：2025/4/21 星期一 10:25 
    @desc:
"""
from rest_framework import serializers
from django.utils.translation import gettext_lazy as _

from core.utils.field_message import ErrMessage
from dataset.serializers.problem_serializers import ProblemInstanceSerializer


class ParagraphInstanceSerializer(serializers.Serializer):
    """
    段落实例对象
    """
    content = serializers.CharField(required=True, error_messages=ErrMessage.char(_('content')),
                                    max_length=102400,
                                    min_length=1,
                                    allow_null=True, allow_blank=True)

    title = serializers.CharField(required=False, max_length=256, error_messages=ErrMessage.char(_('section title')),
                                  allow_null=True, allow_blank=True)

    problem_list = ProblemInstanceSerializer(required=False, many=True)

    is_active = serializers.BooleanField(required=False, error_messages=ErrMessage.char(_('Is active')))