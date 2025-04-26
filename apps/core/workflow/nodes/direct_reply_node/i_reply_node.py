# -*- coding: utf-8 -*-
"""
    @project: ekb
    @Author：13560107927
    @file： i_reply_node.py
    @date：2025/4/24 星期四 17:58 
    @desc:
"""
from typing import Type
from rest_framework import serializers
from django.utils.translation import gettext_lazy as _

from core.exception.exceptions import EkbApiException
from core.utils.field_message import ErrMessage
from core.workflow.i_step_node import INode, NodeResult


class ReplyNodeParamsSerializer(serializers.Serializer):
    reply_type = serializers.CharField(required=True, error_messages=ErrMessage.char(_("Response Type")))
    fields = serializers.ListField(required=False, error_messages=ErrMessage.list(_("Reference Field")))
    content = serializers.CharField(required=False, allow_blank=True, allow_null=True,
                                    error_messages=ErrMessage.char(_("Direct answer content")))
    is_result = serializers.BooleanField(required=False, error_messages=ErrMessage.boolean(_('Whether to return content')))

    def is_valid(self, *, raise_exception=False):
        super().is_valid(raise_exception=True)
        if self.data.get('reply_type') == 'referencing':
            if 'fields' not in self.data:
                raise EkbApiException(500, _("Reference field cannot be empty"))
            if len(self.data.get('fields')) < 2:
                raise EkbApiException(500, _("Reference field error"))
        else:
            if 'content' not in self.data or self.data.get('content') is None:
                raise EkbApiException(500, _("Content cannot be empty"))


class IReplyNode(INode):
    type = 'reply-node'

    def get_node_params_serializer_class(self) -> Type[serializers.Serializer]:
        return ReplyNodeParamsSerializer

    def _run(self):
        return self.execute(**self.node_params_serializer.data, **self.flow_params_serializer.data)

    def execute(self, reply_type, stream, fields=None, content=None, **kwargs) -> NodeResult:
        pass