# -*- coding: utf-8 -*-
"""
    @project: ekb
    @Author：13560107927
    @file： base_document_extract_node.py
    @date：2025/4/29 星期二 15:26 
    @desc:
"""
from typing import cast

from django.db.models import QuerySet

from core.workflow.i_step_node import NodeResult
from core.workflow.nodes.document_extract_node.executor import extract_text_by_file_extension
from core.workflow.nodes.document_extract_node.i_document_extract_node import IDocumentExtractNode
from dataset.models.data_set import UploadFile
from extensions.ext_storage import storage


splitter = '\n`-----------------------------------`\n'

class BaseDocumentExtractNode(IDocumentExtractNode):
    def save_context(self, details, workflow_manage_context):
        self.context['content'] = details.get('content')

    def execute(self, document, **kwargs) -> NodeResult:
        if document is None or not isinstance(document, list):
            return NodeResult({'content': ''}, {})

        content = []
        for doc in document:
            file = QuerySet(UploadFile).filter(id=doc['file_id']).first()
            if not file:
                return NodeResult({'content': ''}, {})
            file = cast(UploadFile, file)
            file_content = storage.load(file.key, stream=False)
            if not isinstance(file_content, bytes):
                raise ValueError(f"file {file.key} is not a bytes object")
            extracted_text = extract_text_by_file_extension(file_content=file_content, file_extension='.'+file.extension)
            content.append('### ' + doc['name'] + '\n' + extracted_text)
        return NodeResult({'content': splitter.join(content)}, {})

    def get_details(self, index: int, **kwargs):
        content = self.context.get('content', '').split(splitter)
        # 不保存content全部内容，因为content内容可能会很大
        return {
            'name': self.node.properties.get('stepName'),
            "index": index,
            'run_time': self.context.get('run_time'),
            'type': self.node.type,
            'content': [file_content[:500] for file_content in content],
            'status': self.status,
            'err_message': self.err_message,
            'document_list': self.context.get('document_list')
        }

