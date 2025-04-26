# -*- coding: utf-8 -*-
"""
    @project: ekb
    @Author：13560107927
    @file： i_search_dataset_node.py
    @date：2025/4/26 星期六 13:46 
    @desc:
"""
import re
from typing import Type
from django.core import validators
from rest_framework import serializers
from django.utils.translation import gettext_lazy as _

from core.utils.common import flat_map
from core.utils.field_message import ErrMessage
from core.workflow.i_step_node import INode, NodeResult


class RerankingModelSerializer(serializers.Serializer):
    reranking_provider_name = serializers.CharField(required=True, error_messages=ErrMessage.char(_("reranking provider name")))
    reranking_model_name = serializers.CharField(required=True, error_messages=ErrMessage.char(_("reranking model name")))

class WeightSerializer(serializers.Serializer):
    vector_weight = serializers.FloatField(required=True, error_messages=ErrMessage.char(_("vector weight")))
    keyword_weight = serializers.FloatField(required=True, error_messages=ErrMessage.char(_("keyword weight")))

class DatasetRetrieveConfigSerializer(serializers.Serializer):
    # 检索策略，single: 单数据集策略 | multiple: 多数据集策略
    retrieve_strategy = serializers.CharField(required=True, validators=[
        validators.RegexValidator(regex=re.compile("^single|multiple$"),
                                  message=_("The type only supports single|multiple"), code=500)
    ], error_messages=ErrMessage.char(_("Retrieve Strategy")))
    # 需要查询的条数
    top_k = serializers.IntegerField(required=True,
                                     error_messages=ErrMessage.integer(_("Reference segment number")))
    # 相似度 0-1之间
    score_threshold = serializers.FloatField(required=True, max_value=2, min_value=0,
                                        error_messages=ErrMessage.float(_('score threshold')))
    # 是否启用重排
    reranking_enabled = serializers.BooleanField(required=True, error_messages=ErrMessage.boolean(_('reranking enabled')))
    # 重排模式，reranking_model: 模型重排 | weighted_score: 权重分值重排
    rerank_mode = serializers.CharField(required=False, validators=[
        validators.RegexValidator(regex=re.compile("^reranking_model|weighted_score$"),
                                  message=_("The type only supports reranking_model|weighted_score"), code=500)
    ], error_messages=ErrMessage.char(_("Rerank Mode")))
    reranking_model = RerankingModelSerializer(required=False)
    weight = WeightSerializer(required=False)

class SearchDatasetStepNodeSerializer(serializers.Serializer):
    # 需要查询的数据集id列表
    dataset_ids = serializers.ListField(required=True, child=serializers.UUIDField(required=True),
                                            error_messages=ErrMessage.list(_("Dataset id list")))
    # 检索配置
    retrieve_config = DatasetRetrieveConfigSerializer(required=True)
    max_paragraph_char_number = serializers.IntegerField(required=True,
                                                         error_messages=ErrMessage.float(_("Maximum number of words in a quoted segment")))
    # 直接返回分数，设置该字段会将大于该分数的重新组装内容，别的环节可以引用该内容
    directly_return_score = serializers.FloatField(required=True, error_messages=ErrMessage.float(_('directly return score')))
    # 问题引用地址，数组类型，第一个：引用环节，第二个：引用环节字段
    question_reference_address = serializers.ListField(required=True)

    def is_valid(self, *, raise_exception=False):
        super().is_valid(raise_exception=True)

def get_paragraph_list(chat_record, node_id):
    return flat_map([chat_record.details[key].get('paragraph_list', []) for key in chat_record.details if
                     (chat_record.details[
                          key].get('type', '') == 'search-dataset-node') and chat_record.details[key].get(
                         'paragraph_list', []) is not None and key == node_id])

class ISearchDatasetStepNode(INode):
    type = 'search-dataset-node'

    def get_node_params_serializer_class(self) -> Type[serializers.Serializer]:
        return SearchDatasetStepNodeSerializer

    def _run(self):
        question = self.workflow_manage.context_manager.get_reference_field(
            self.node_params_serializer.data.get('question_reference_address')[0],
            self.node_params_serializer.data.get('question_reference_address')[1:])
        exclude_paragraph_id_list = []
        if self.flow_params_serializer.data.get('re_chat', False):
            history_chat_record = self.flow_params_serializer.data.get('history_chat_record', [])
            paragraph_id_list = [p.get('id') for p in flat_map(
                [get_paragraph_list(chat_record, self.runtime_node_id) for chat_record in history_chat_record if
                 chat_record.problem_text == question])]
            exclude_paragraph_id_list = list(set(paragraph_id_list))
        print(f"node_params_serializer_class: {self.node_params_serializer.data}")
        return self.execute(**self.node_params_serializer.data, question=str(question),
                            exclude_paragraph_id_list=exclude_paragraph_id_list)

    def execute(self, dataset_ids, retrieve_config, max_paragraph_char_number, directly_return_score, question,
                exclude_paragraph_id_list=None,
                **kwargs) -> NodeResult:
        pass