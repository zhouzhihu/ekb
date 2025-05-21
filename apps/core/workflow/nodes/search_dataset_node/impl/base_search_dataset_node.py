# -*- coding: utf-8 -*-
"""
    @project: ekb
    @Author：13560107927
    @file： base_search_dataset_node.py
    @date：2025/4/26 星期六 13:46 
    @desc:
"""
import os

from django.db.models import QuerySet

from configs import PROJECT_DIR
from core.app.app_config.entities import DatasetEntity, DatasetRetrieveConfigEntity
from core.db.search_util import native_search
from core.rag.retrieval.dataset_retrieval import DatasetRetrieval
from core.utils.file_util import get_file_content
from core.workflow.i_step_node import NodeResult
from core.workflow.nodes.search_dataset_node.i_search_dataset_node import ISearchDatasetStepNode
from dataset.models.data_set import Paragraph


def get_none_result(question):
    return NodeResult(
        {'paragraph_list': [], 'is_hit_handling_method': [], 'question': question, 'data': '',
         'directly_return': ''}, {})

class BaseSearchDatasetNode(ISearchDatasetStepNode):

    def save_context(self, details, workflow_manage_context):
        result = details.get('paragraph_list', [])
        dataset_setting = self.node_params_serializer.data.get('dataset_setting')
        directly_return = '\n'.join(
            [f"{paragraph.get('title', '')}:{paragraph.get('content')}" for paragraph in result if
             paragraph.get('is_hit_handling_method')])
        self.context['paragraph_list'] = result
        self.context['question'] = details.get('question')
        self.context['run_time'] = details.get('run_time')
        self.context['is_hit_handling_method_list'] = [row for row in result if row.get('is_hit_handling_method')]
        self.context['data'] = '\n'.join(
            [f"{paragraph.get('title', '')}:{paragraph.get('content')}" for paragraph in
             result])[0:dataset_setting.get('max_paragraph_char_number', 5000)]
        self.context['directly_return'] = directly_return

    def execute(self, dataset_ids, retrieve_config, max_paragraph_char_number, directly_return_score, question,
                exclude_paragraph_id_list=None,
                **kwargs) -> NodeResult:
        self.context['question'] = question
        if len(dataset_ids) == 0:
            return get_none_result(question)
        user_id = self.flow_params_serializer.data.get('user_id')
        chat_id = self.flow_params_serializer.data.get('chat_id')
        client_type = self.flow_params_serializer.data.get('client_type')

        dataset_entity = DatasetEntity(
            dataset_ids=dataset_ids,
            retrieve_config=DatasetRetrieveConfigEntity(
                retrieve_strategy=retrieve_config["retrieve_strategy"],
                top_k=retrieve_config["top_k"],
                score_threshold=retrieve_config["score_threshold"],
                rerank_mode=retrieve_config["rerank_mode"],
                reranking_enabled=retrieve_config["reranking_enabled"],
                reranking_model={
                    "reranking_provider_name": retrieve_config["reranking_model"]["reranking_provider_name"],
                    "reranking_model_name": retrieve_config["reranking_model"]["reranking_model_name"]
                },
                weights={
                    "vector_setting": {
                        "vector_weight": retrieve_config["weight"]["vector_weight"],
                    },
                    "keyword_setting": {
                        "keyword_weight": retrieve_config["weight"]["keyword_weight"],
                    }
                }
            )
        )
        content, document_context_list = DatasetRetrieval().retrieve(
            app_id=chat_id,
            user_id=user_id,
            config=dataset_entity,
            query=question,
            invoke_from=client_type,
        )

        if document_context_list is None or len(document_context_list) == 0:
            return get_none_result(question)
        paragraph_id_list = [doc.segment_id for doc in document_context_list]
        paragraph_list = self.list_paragraph(paragraph_id_list)
        result = [{**paragraph} for paragraph in paragraph_list]
        filter_document_context_list = [doc for doc in document_context_list if doc.score > directly_return_score]
        filter_document_context_list = sorted(filter_document_context_list, key=lambda x: x.score or 0.0, reverse=True)
        return NodeResult({'paragraph_list': result,
                           'is_hit_handling_method_list': [],
                           'data': content[0:max_paragraph_char_number],
                           'directly_return': str("\n".join([document_context.content for document_context in filter_document_context_list])) if len(filter_document_context_list) > 0 else '',
                           'question': question},
                          {})

    @staticmethod
    def list_paragraph(paragraph_id_list: list[str]):
        paragraph_list = native_search(QuerySet(Paragraph).filter(id__in=paragraph_id_list),
                                       get_file_content(
                                           os.path.join(PROJECT_DIR, "apps", "application", 'sql',
                                                        'list_dataset_paragraph_by_paragraph_id.sql')),
                                       with_table_name=True)
        return paragraph_list

    def get_details(self, index: int, **kwargs):
        return {
            'name': self.node.properties.get('stepName'),
            'question': self.context.get('question'),
            "index": index,
            'run_time': self.context.get('run_time'),
            'paragraph_list': self.context.get('paragraph_list'),
            'type': self.node.type,
            'status': self.status,
            'err_message': self.err_message
        }