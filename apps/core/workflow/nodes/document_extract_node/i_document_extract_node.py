# -*- coding: utf-8 -*-
"""
    @project: ekb
    @Author：13560107927
    @file： i_document_extract_node.py
    @date：2025/4/29 星期二 15:26 
    @desc:
"""
from abc import abstractmethod
from typing import Type, cast

from pydantic import BaseModel
from rest_framework import serializers

from core.workflow.i_step_node import INode, NodeResult
from core.workflow.nodes.document_extract_node.entities import DocumentExtractorNodeData


class IDocumentExtractNode(INode):
    type = 'document-extract-node'

    def get_node_params_serializer_class(self) -> Type[serializers.Serializer] | Type[BaseModel]:
        return DocumentExtractorNodeData

    def _run(self):
        self.node_params_serializer = cast(DocumentExtractorNodeData, self.node_params_serializer)
        res = self.workflow_manage.context_manager.get_reference_field(self.node_params_serializer.document_list[0],
                                                       self.node_params_serializer.document_list[1:])
        return self.execute(document=res, **self.flow_params_serializer.data)

    @abstractmethod
    def execute(self, document, **kwargs) -> NodeResult:
        pass