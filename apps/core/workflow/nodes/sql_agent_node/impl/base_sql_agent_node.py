# -*- coding: utf-8 -*-
"""
    @project: ekb
    @Author：13560107927
    @file： base_sql_agent_node.py
    @date：2025/4/30 星期三 11:06 
    @desc:
"""
import re
import time
from functools import reduce
from typing import cast

from django.db.models import QuerySet
from langchain_community.utilities import SQLDatabase
from langchain_core.messages import SystemMessage, HumanMessage, AIMessage

from core.model_manager import ModelManager
from core.models_provider import provider_manager
from core.models_provider.__base.large_language_model import LargeLanguageModel
from core.workflow.i_step_node import NodeResult, INode
from core.workflow.nodes.sql_agent_node.entities import DatabaseNodeData
from core.workflow.nodes.sql_agent_node.i_sql_agent_node import ISqlAgentNode
from core.workflow.nodes.sql_agent_node.sql_agent import SqlAgent
from core.workflow.tools import Reasoning
from setting.models.model import Model

def _write_context(node_variable: dict, workflow_variable: dict, node: INode, workflow, answer: str,
                   reasoning_content: str):
    chat_model = node_variable.get('chat_model')
    model = cast(LargeLanguageModel, chat_model.model)
    message_tokens = model.get_num_tokens_from_messages(node_variable.get('message_list'))
    answer_tokens = model.get_num_tokens(answer)
    node.context['message_tokens'] = message_tokens
    node.context['answer_tokens'] = answer_tokens
    node.context['answer'] = answer
    node.context['history_message'] = node_variable['history_message']
    node.context['question'] = node_variable['question']
    node.context['run_time'] = time.time() - node.context['start_time']
    node.context['reasoning_content'] = reasoning_content
    if workflow.is_result(node, NodeResult(node_variable, workflow_variable)):
        node.answer_text = answer

def write_context_stream(node_variable: dict, workflow_variable: dict, node: INode, workflow):
    """
    写入上下文数据 (流式)
    @param node_variable:      节点数据
    @param workflow_variable:  全局数据
    @param node:               节点
    @param workflow:           工作流管理器
    """
    response = node_variable.get('result')
    answer = ''
    reasoning_content = ''
    model_setting = node.context.get('model_setting',
                                     {'reasoning_content_enable': True, 'reasoning_content_end': '</think>',
                                      'reasoning_content_start': '<think>'})
    reasoning = Reasoning(model_setting.get('reasoning_content_start', '<think>'),
                          model_setting.get('reasoning_content_end', '</think>'))
    response_reasoning_content = True

    for chunk in response:
        reasoning_chunk = reasoning.get_reasoning_content(chunk)
        content_chunk = reasoning_chunk.get('content')
        if 'reasoning_content' in chunk.additional_kwargs:
            response_reasoning_content = True
            reasoning_content_chunk = chunk.additional_kwargs.get('reasoning_content', '')
        else:
            reasoning_content_chunk = reasoning_chunk.get('reasoning_content')
        answer += content_chunk
        if reasoning_content_chunk is None:
            reasoning_content_chunk = ''
        reasoning_content += reasoning_content_chunk
        yield {'content': content_chunk,
               'reasoning_content': reasoning_content_chunk if model_setting.get('reasoning_content_enable',
                                                                                 False) else ''}

    reasoning_chunk = reasoning.get_end_reasoning_content()
    answer += reasoning_chunk.get('content')
    reasoning_content_chunk = ""
    if not response_reasoning_content:
        reasoning_content_chunk = reasoning_chunk.get(
            'reasoning_content')
    yield {'content': reasoning_chunk.get('content'),
           'reasoning_content': reasoning_content_chunk if model_setting.get('reasoning_content_enable',
                                                                             False) else ''}
    _write_context(node_variable, workflow_variable, node, workflow, answer, reasoning_content)

def get_node_message(chat_record, runtime_node_id):
    node_details = chat_record.get_node_details_runtime_node_id(runtime_node_id)
    if node_details is None:
        return []
    return [HumanMessage(node_details.get('question')), AIMessage(node_details.get('answer'))]

def get_workflow_message(chat_record):
    return [chat_record.get_human_message(), chat_record.get_ai_message()]

def get_message(chat_record, dialogue_type, runtime_node_id):
    return get_node_message(chat_record, runtime_node_id) if dialogue_type == 'NODE' else get_workflow_message(
        chat_record)

class BaseSqlAgentNode(ISqlAgentNode):

    def save_context(self, details, workflow_manage_context):
        self.context['answer'] = details.get('answer')
        self.context['question'] = details.get('question')
        self.context['reasoning_content'] = details.get('reasoning_content')
        if self.node_params.get('is_result', False):
            self.answer_text = details.get('answer')

    def execute(self, node_data: DatabaseNodeData, history_chat_record, stream, chat_id, **kwargs) -> NodeResult:
        if node_data.dialogue_type is None:
            node_data.dialogue_type = 'WORKFLOW'

        if node_data.model_setting is None:
            node_data.model_setting = {'reasoning_content_enable': False, 'reasoning_content_end': '</think>',
                             'reasoning_content_start': '<think>'}
        self.context['model_setting'] = node_data.model_setting

        # 获取模型实例
        model = QuerySet(Model).filter(id=node_data.model_id).first()
        if node_data.model_params_setting is None:
            node_data.model_params_setting = provider_manager.get_model_parameter_default_data(
                provider=model.provider,
                model_type=model.model_type,
                model_name=model.model_name,
            )
        chat_model = ModelManager().get_model_instance(
            user_id=self.flow_params_serializer.data.get('user_id'),
            provider=model.provider,
            model_type=model.model_type,
            model_name=model.model_name,
            **node_data.model_params_setting
        )

        field_value = self.workflow_manage.context_manager.get_reference_field("start-node", ["other"])
        include_tables: list[str] = []
        for v in field_value:
            include_tables.append(v)

        # 获取包含的表名
        # include_tables: list[str] = None
        # if node_data.table_names_to_use is not None:
        #     if (isinstance(node_data.table_names_to_use, list)
        #             and all(isinstance(item, str) for item in node_data.table_names_to_use)):
        #         include_tables = node_data.table_names_to_use
        #     if (
        #             isinstance(node_data.table_names_to_use, list)
        #             and all(
        #         isinstance(sub_list, list)
        #         and all(isinstance(item, str) for item in sub_list)
        #         for sub_list in node_data.table_names_to_use
        #     )
        #     ):
        #         include_tables.append(self.get_reference_content(fields) for fields in node_data.table_names_to_use)

        # 获取数据库
        db = SQLDatabase.from_uri(
            database_uri=node_data.db_uri,
            engine_args=node_data.config_options if node_data.config_options is not None else {},
            **{
                "include_tables": include_tables if include_tables is not None else None,
            }
        )

        history_message = self.get_history_message(history_chat_record, node_data.dialogue_number, node_data.dialogue_type,
                                                   self.runtime_node_id)
        self.context['history_message'] = history_message
        question = self.generate_prompt_question(node_data.prompt)
        self.context['question'] = question.content
        system = self.workflow_manage.generate_prompt(node_data.system)
        self.context['system'] = system
        message_list = self.generate_message_list(system, node_data.prompt, history_message)
        self.context['message_list'] = message_list

        sql_agent = SqlAgent(db, chat_model.model)
        message = sql_agent.generator(message_list)
        return NodeResult(
            {'result': message, 'chat_model': chat_model, 'message_list': message_list,
             'history_message': history_message, 'question': question.content}, {},
            _write_context=write_context_stream)

    @staticmethod
    def get_history_message(history_chat_record, dialogue_number, dialogue_type, runtime_node_id):
        for msg in history_chat_record:
            print(f"msg: {msg}")
        print(f"dialogue_number: {dialogue_number}")
        print(f"dialogue_type: {dialogue_type}")
        print(f"runtime_node_id: {runtime_node_id}")
        start_index = len(history_chat_record) - dialogue_number
        history_message = reduce(lambda x, y: [*x, *y], [
            get_message(history_chat_record[index], dialogue_type, runtime_node_id)
            for index in
            range(start_index if start_index > 0 else 0, len(history_chat_record))], [])
        for message in history_message:
            if isinstance(message.content, str):
                message.content = re.sub('<form_rander>[\d\D]*?<\/form_rander>', '', message.content)
        return history_message

    def get_reference_content(self, fields: list[str]):
        return str(self.workflow_manage.context_manager.get_reference_field(
            fields[0],
            fields[1:]))

    def generate_prompt_question(self, prompt):
        return HumanMessage(self.workflow_manage.generate_prompt(prompt))

    def generate_message_list(self, system: str, prompt: str, history_message):
        if system is not None and len(system) > 0:
            return [SystemMessage(self.workflow_manage.generate_prompt(system)), *history_message,
                    HumanMessage(self.workflow_manage.generate_prompt(prompt))]
        else:
            return [*history_message, HumanMessage(self.workflow_manage.generate_prompt(prompt))]

    def get_details(self, index: int, **kwargs):
        return {
            'name': self.node.properties.get('stepName'),
            "index": index,
            'run_time': self.context.get('run_time'),
            'system': self.context.get('system'),
            'history_message': [{'content': message.content, 'role': message.type} for message in
                                (self.context.get('history_message') if self.context.get(
                                    'history_message') is not None else [])],
            'question': self.context.get('question'),
            'answer': self.context.get('answer'),
            'reasoning_content': self.context.get('reasoning_content'),
            'type': self.node.type,
            'message_tokens': self.context.get('message_tokens'),
            'answer_tokens': self.context.get('answer_tokens'),
            'status': self.status,
            'err_message': self.err_message
        }