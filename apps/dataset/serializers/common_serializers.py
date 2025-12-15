# -*- coding: utf-8 -*-
"""
    @project: ekb
    @Author：13560107927
    @file： common_serializers.py
    @date：2025/4/14 星期一 12:05 
    @desc:
"""
import os
import re
import uuid
import zipfile
from typing import List

from django.db.models import QuerySet
from drf_yasg import openapi
from rest_framework import serializers
from django.utils.translation import gettext_lazy as _

from configs import PROJECT_DIR
from core.db.search_util import native_search
from core.exception.exceptions import EkbApiException
from core.utils.field_message import ErrMessage
from core.utils.file_util import get_file_content
from core.utils.fork import Fork
from dataset.models.data_set import Paragraph


class MetaSerializer(serializers.Serializer):
    class WebMeta(serializers.Serializer):
        source_url = serializers.CharField(required=True, error_messages=ErrMessage.char(_('source url')))
        selector = serializers.CharField(required=False, allow_null=True, allow_blank=True,
                                         error_messages=ErrMessage.char(_('selector')))

        def is_valid(self, *, raise_exception=False):
            super().is_valid(raise_exception=True)
            source_url = self.data.get('source_url')
            response = Fork(source_url, []).fork()
            if response.status == 500:
                raise EkbApiException(500, _('URL error, cannot parse [{source_url}]').format(source_url=source_url))

    class BaseMeta(serializers.Serializer):
        def is_valid(self, *, raise_exception=False):
            super().is_valid(raise_exception=True)

def list_paragraph(paragraph_list: List[str]):
    if paragraph_list is None or len(paragraph_list) == 0:
        return []
    return native_search(QuerySet(Paragraph).filter(index_node_id__in=paragraph_list), get_file_content(
        os.path.join(PROJECT_DIR, "apps", "dataset", 'sql', 'list_paragraph.sql')))