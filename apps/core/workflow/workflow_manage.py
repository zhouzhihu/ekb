# -*- coding: utf-8 -*-
"""
    @project: ekb
    @Author：13560107927
    @file： workflow_manage.py
    @date：2025/4/21 星期一 16:32 
    @desc:
"""
import traceback
from concurrent.futures import ThreadPoolExecutor
from functools import reduce
from typing import List, Dict, Any, Union, Callable
from django.utils.translation import gettext as _
from langchain_core.prompts import PromptTemplate
from rest_framework import status

from application.models.application import ChatRecord
from core.exception.exceptions import EkbApiException
from core.handle.base_to_response import BaseToResponse
from core.handle.system_to_response import SystemToResponse
from core.workflow import tools
from core.workflow.common import NodeChunk
from core.workflow.i_step_node import INode, NodeResult, WorkFlowPostHandler
from core.workflow.nodes import get_node
from core.workflow.tools import WorkflowNodeFutureManager

executor = ThreadPoolExecutor(max_workers=200)


class Edge:
    def __init__(self, _id: str, _type: str, sourceNodeId: str, targetNodeId: str, **keywords):
        self.id = _id
        self.type = _type
        self.sourceNodeId = sourceNodeId
        self.targetNodeId = targetNodeId
        for keyword in keywords:
            self.__setattr__(keyword, keywords.get(keyword))

class Node:
    def __init__(self, _id: str, _type: str, x: int, y: int, properties: dict, **kwargs):
        self.id = _id
        self.type = _type
        self.x = x
        self.y = y
        self.properties = properties
        for keyword in kwargs:
            self.__setattr__(keyword, kwargs.get(keyword))


end_nodes = ['ai-chat-node', 'reply-node', 'function-node', 'function-lib-node', 'application-node',
             'image-understand-node', 'speech-to-text-node', 'text-to-speech-node', 'image-generate-node']


class Flow:
    def __init__(self, nodes: List[Node], edges: List[Edge]):
        self.nodes = nodes
        self.edges = edges

    @staticmethod
    def new_instance(flow_obj: Dict) -> 'Flow':
        nodes = flow_obj.get('nodes')
        edges = flow_obj.get('edges')
        nodes = [Node(node.get('id'), node.get('type'), **node)
                 for node in nodes]
        edges = [Edge(edge.get('id'), edge.get('type'), **edge) for edge in edges]
        return Flow(nodes, edges)

    @staticmethod
    def is_valid_node_params(node: Node):
        get_node(node.type)(node, None, None)

    def get_node_by_id(self, node_id: str) -> Union[Node | None]:
        for node in self.nodes:
            if node.id == node_id:
                return node
        return None

    def get_start_node(self) -> Node:
        """
        获取开始节点
        :return:
        """
        start_node_list = [node for node in self.nodes if node.id == 'start-node']
        return start_node_list[0]

    def get_base_node(self):
        """
        获取基础节点
        @return:
        """
        base_node_list = [node for node in self.nodes if node.type == 'base-node']
        return base_node_list[0]

    def get_next_nodes(self, node: Node) -> List[Node]:
        edge_list = [edge for edge in self.edges if edge.sourceNodeId == node.id]
        node_list = reduce(lambda x, y: [*x, *y],
                           [[node for node in self.nodes if node.id == edge.targetNodeId] for edge in edge_list],
                           [])
        if len(node_list) == 0 and not end_nodes.__contains__(node.type):
            raise EkbApiException(500,
                                  _("The next node that does not exist"))
        return node_list

    def get_search_node(self) -> List[Node]:
        return [node for node in self.nodes if node.type == 'search-dataset-node']

    def get_node_fields(self) -> tuple[list[dict[str, Any]], list[dict[str, Any]]]:
        field_list = []
        global_field_list = []
        for node in self.nodes:
            properties = node.properties
            node_name = properties.get('stepName')
            node_id = node.id
            node_config = properties.get('config')
            if node_config is not None:
                fields = node_config.get('fields')
                if fields is not None:
                    for field in fields:
                        field_list.append({**field, 'node_id': node_id, 'node_name': node_name})
                global_fields = node_config.get('globalFields')
                if global_fields is not None:
                    for global_field in global_fields:
                        global_field_list.append({**global_field, 'node_id': node_id, 'node_name': node_name})
        field_list.sort(key=lambda f: len(f.get('node_name')), reverse=True)
        global_field_list.sort(key=lambda f: len(f.get('node_name')), reverse=True)
        return field_list, global_field_list

    def is_valid(self):
        """
        校验工作流数据
        """
        self.is_valid_start_node()
        self.is_valid_base_node()
        self.is_valid_work_flow()

    def is_valid_start_node(self):
        start_node_list = [node for node in self.nodes if node.id == 'start-node']
        if len(start_node_list) == 0:
            raise EkbApiException(500, _('The starting node is required'))
        if len(start_node_list) > 1:
            raise EkbApiException(500, _('There can only be one starting node'))

    def is_valid_base_node(self):
        base_node_list = [node for node in self.nodes if node.id == 'base-node']
        if len(base_node_list) == 0:
            raise EkbApiException(500, _('Basic information node is required'))
        if len(base_node_list) > 1:
            raise EkbApiException(500, _('There can only be one basic information node'))

    def is_valid_node(self, node: Node):
        self.is_valid_node_params(node)
        if node.type == 'condition-node':
            branch_list = node.properties.get('node_data').get('branch')
            for branch in branch_list:
                source_anchor_id = f"{node.id}_{branch.get('id')}_right"
                edge_list = [edge for edge in self.edges if edge.sourceAnchorId == source_anchor_id]
                if len(edge_list) == 0:
                    raise EkbApiException(500,
                                          _('The branch {branch} of the {node} node needs to be connected').format(
                                              node=node.properties.get("stepName"), branch=branch.get("type")))

        else:
            edge_list = [edge for edge in self.edges if edge.sourceNodeId == node.id]
            if len(edge_list) == 0 and not end_nodes.__contains__(node.type):
                raise EkbApiException(500, _("{node} Nodes cannot be considered as end nodes").format(
                    node=node.properties.get("stepName")))

    def is_valid_work_flow(self, up_node=None):
        if up_node is None:
            up_node = self.get_start_node()
        self.is_valid_node(up_node)
        next_nodes = self.get_next_nodes(up_node)
        for next_node in next_nodes:
            self.is_valid_work_flow(next_node)


class NodeResultFuture:
    def __init__(self, r, e, status=200):
        self.r = r
        self.e = e
        self.status = status

    def result(self):
        if self.status == 200:
            return self.r
        else:
            raise self.e

class NodeChunkManage:

    def __init__(self, work_flow):
        self.node_chunk_list: list[NodeChunk] = []
        self.current_node_chunk: NodeChunk = None
        self.work_flow: WorkflowManage = work_flow

    def add_node_chunk(self, node_chunk: NodeChunk):
        self.node_chunk_list.append(node_chunk)

    def contains(self, node_chunk: NodeChunk):
        return self.node_chunk_list.__contains__(node_chunk)

    def pop(self):
        if self.current_node_chunk is None:
            try:
                current_node_chunk = self.node_chunk_list.pop(0)
                self.current_node_chunk = current_node_chunk
            except IndexError as e:
                pass
        if self.current_node_chunk is not None:
            try:
                chunk = self.current_node_chunk.chunk_list.pop(0)
                return chunk
            except IndexError as e:
                if self.current_node_chunk.is_end():
                    self.current_node_chunk = None
                    if self.work_flow.context_manager.answer_is_not_empty():
                        chunk = self.work_flow.base_to_response.to_stream_chunk_response(
                            self.work_flow.params['chat_id'],
                            self.work_flow.params['chat_record_id'],
                            '\n\n', False, 0, 0)
                        self.work_flow.context_manager.append_answer('\n\n')
                        return chunk
                    return self.pop()
        return None

class WorkflowContextManager:
    def __init__(self, work_flow_manager, chat_record, start_node_id, start_node_data, child_node):
        self.work_flow_manager: WorkflowManage = work_flow_manager
        self.context: dict = {}
        self.node_context: list[INode] = []
        self.answer: str = ""
        self.answer_list: list[str] = ['']
        self.start_node: INode = None
        self.chat_record: ChatRecord = chat_record
        if start_node_id is not None:
            self.load_node(start_node_id, start_node_data, child_node)

    @staticmethod
    def dependent_node(up_node_id, node):
        if not node.node_chunk.is_end():
            return False
        if node.id == up_node_id:
            if node.type == 'form-node':
                if node.context.get('form_data', None) is not None:
                    return True
                return False
            return True

    def load_node(self, start_node_id, start_node_data, child_node):
        self.node_context = []
        self.answer = self.chat_record.answer_text
        self.answer_list = self.chat_record.answer_text_list
        self.answer_list.append('')
        for node_details in sorted(self.chat_record.details.values(), key=lambda d: d.get('index')):
            node_id = node_details.get('node_id')
            if node_details.get('runtime_node_id') == start_node_id:
                def get_node_params(n):
                    is_result = False
                    if n.type == 'application-node':
                        is_result = True
                    return {**n.properties.get('node_data'), 'form_data': start_node_data, 'node_data': start_node_data,
                            'child_node': child_node, 'is_result': is_result}

                self.start_node = self.work_flow_manager.get_node_instance_by_node_id(node_id, node_details.get('up_node_id_list'),
                                                          get_node_params=get_node_params)
                self.start_node.valid_args(
                    {**self.start_node.node_params, 'form_data': start_node_data}, self.start_node.workflow_params)
                if self.start_node.type == 'application-node':
                    application_node_dict = node_details.get('application_node_dict', {})
                    self.start_node.context['application_node_dict'] = application_node_dict
                self.node_context.append(self.start_node)
                continue

            node_id = node_details.get('node_id')
            node = self.work_flow_manager.get_node_instance_by_node_id(node_id, node_details.get('up_node_id_list'))
            node.valid_args(node.node_params, node.workflow_params)
            node.save_context(node_details, self)
            node.node_chunk.end()
            self.node_context.append(node)

    def append_node(self, node: INode):
        for index in range(len(self.node_context)):
            n = self.node_context[index]
            if node.id == n.node.id and node.runtime_node_id == n.runtime_node_id:
                self.node_context[index] = node
                return
        self.node_context.append(node)

    def append_answer(self, content):
        self.answer += content
        self.answer_list[-1] += content

    def answer_is_not_empty(self):
        return len(self.answer_list[-1]) > 0

    def get_workflow_content(self) -> dict:
        context = {
            'global': self.context,
        }

        for node in self.node_context:
            context[node.id] = node.context
        return context

    def get_reference_field(self, node_id: str, fields: List[str]):
        """
        @param node_id: 节点id
        @param fields:  字段
        @return:
        """
        if node_id == 'global':
            return INode.get_field(self.context, fields)
        else:
            return self.get_node_by_id(node_id).get_reference_field(fields)

    def get_runtime_details(self) -> dict:
        details_result = {}
        for index in range(len(self.node_context)):
            node = self.node_context[index]
            if self.chat_record is not None and self.chat_record.details is not None:
                details = self.chat_record.details.get(node.runtime_node_id)
                if details is not None and self.start_node.runtime_node_id != node.runtime_node_id:
                    details_result[node.runtime_node_id] = details
                    continue
            details = node.get_details(index)
            details['node_id'] = node.id
            details['up_node_id_list'] = node.up_node_id_list
            details['runtime_node_id'] = node.runtime_node_id
            details_result[node.runtime_node_id] = details
        return details_result

    def get_node_by_id(self, node_id: str) -> INode:
        for node in self.node_context:
            if node.id == node_id:
                return node
        return None

    def get_answer_text_list(self):
        result = []
        answer_list = reduce(lambda x, y: [*x, *y],
                             [n.get_answer_list() for n in self.node_context if n.get_answer_list() is not None],
                             [])
        up_node = None
        for index in range(len(answer_list)):
            current_answer = answer_list[index]
            if len(current_answer.content) > 0:
                if up_node is None or current_answer.view_type == 'single_view' or (
                        current_answer.view_type == 'many_view' and up_node.view_type == 'single_view'):
                    result.append([current_answer])
                else:
                    if len(result) > 0:
                        exec_index = len(result) - 1
                        if isinstance(result[exec_index], list):
                            result[exec_index].append(current_answer)
                    else:
                        result.insert(0, [current_answer])
                up_node = current_answer
        if len(result) == 0:
            # 如果没有响应 就响应一个空数据
            return [[]]
        return [[item.to_dict() for item in r] for r in result]

    def dependent_node_been_executed(self, node_id: str):
        """
        判断依赖节点是否都已执行
        @param node_id: 需要判断的节点id
        @return:
        """
        up_node_id_list = [edge.sourceNodeId for edge in self.work_flow_manager.flow.edges if edge.targetNodeId == node_id]
        return all([any([self.dependent_node(up_node_id, node) for node in self.node_context]) for up_node_id in
                    up_node_id_list])

class WorkflowManage:
    def __init__(
        self,
        flow: Flow,
        params: dict,
        work_flow_post_handler: WorkFlowPostHandler,
        base_to_response: BaseToResponse=SystemToResponse(),
        form_data: dict=None,
        image_list: list[str]=None,
        document_list: list[dict]=None,
        audio_list: list[str]=None,
        other_list: list[str]=None,
        start_node_id=None,
        start_node_data=None,
        chat_record: ChatRecord=None,
        child_node=None
    ):
        self.flow: Flow = flow
        self.params: dict = params
        self.work_flow_post_handler = work_flow_post_handler
        self.base_to_response: BaseToResponse = base_to_response
        self.status: int = 200

        if form_data is None:
            form_data = {}
        if image_list is None:
            image_list = []
        if document_list is None:
            document_list = []
        if audio_list is None:
            audio_list = []
        if other_list is None:
            other_list = []
        self.form_data = form_data
        self.image_list = image_list
        self.document_list = document_list
        self.audio_list = audio_list
        self.other_list = other_list

        self.field_list: list[dict] = []
        self.global_field_list: list[dict] = []
        self.init_fields()

        self.node_chunk_manage = NodeChunkManage(self)
        self.node_future_manager: WorkflowNodeFutureManager = WorkflowNodeFutureManager()
        self.context_manager: WorkflowContextManager = WorkflowContextManager(self, chat_record, start_node_id, start_node_data, child_node)

    def init_fields(self):
        """
        初始化流程节点字段
        :return:
        """
        self.field_list, self.global_field_list = self.flow.get_node_fields()

    def get_node_instance_by_node_id(
        self,
        node_id: str,
        up_node_id_list: list[str]=None,
        get_node_params: Callable[[Node], dict]=lambda node: node.properties.get('node_data')
    ) -> Union[INode | None]:
        """
        根据节点id获取节点实例
        :param node_id: 节点ID
        :param up_node_id_list: 父节点集合
        :param get_node_params: 获取节点参数方法
        :return: 节点实例
        """
        node: Node = self.flow.get_node_by_id(node_id)
        if node:
            return self.get_node_instance(node, up_node_id_list, get_node_params)
        return None

    def get_node_instance(
        self,
        node: Node,
        up_node_id_list: list[str]=None,
        get_node_params: Callable[[Node], dict]=lambda node: node.properties.get('node_data')
    ) -> INode:
        """
        根据节点获取节点实例
        :param node: 节点
        :param up_node_id_list: 父节点集合
        :param get_node_params: 获取节点参数方法
        :return: 节点实例
        """
        return get_node(node.type)(node, self.params, self, up_node_id_list, get_node_params)

    def reset_prompt(self, prompt: str) -> str:
        """
        替换提示词中变量
        :param prompt: 提示词信息
        :return: 替换后的提示词信息
        """
        placeholder = "{}"
        for field in self.field_list:
            globe_label = f"{field.get('node_name')}.{field.get('value')}"
            globe_value = f"context.get('{field.get('node_id')}',{placeholder}).get('{field.get('value', '')}','')"
            prompt = prompt.replace(globe_label, globe_value)
        for field in self.global_field_list:
            globe_label = f"全局变量.{field.get('value')}"
            globe_label_new = f"global.{field.get('value')}"
            globe_value = f"context.get('global').get('{field.get('value', '')}','')"
            prompt = prompt.replace(globe_label, globe_value).replace(globe_label_new, globe_value)
        return prompt

    def generate_prompt(self, prompt: str) -> str:
        """
        格式化生成提示词
        @param prompt: 提示词信息
        @return: 格式化后的提示词
        """
        context = self.context_manager.get_workflow_content()
        prompt = self.reset_prompt(prompt)
        prompt_template = PromptTemplate.from_template(prompt, template_format='jinja2')
        value = prompt_template.format(context=context)
        return value

    def is_result(self, node: INode, node_result: NodeResult | None) -> bool:
        """
        是否是输出结果环节，结果环节判断依据：
        1) 节点参数不为空并且is_result变量为True；
        2) 如果第1个条件不满足，则判断是否存在下一个环节，不存在则为结果环节；
        :param node: 流程节点实例
        :param node_result: 流程节点实例运行结果
        :return:
        """
        return node.node_params.get('is_result', not self._has_next_node(
            node, node_result)) if node.node_params is not None else False

    def _has_next_node(self, node: INode, node_result: NodeResult | None) -> bool | None:
        """
        判断是否有下一个可运行的节点，判断依据如下：
        1) 如果运行结果是断言结果，则查找是否存在sourceNodeId等于当前节点id，并且sourceAnchorId等于(当前节点id_运行结果_right)；
        2) 如果不满足第1点则判断是否存在sourceNodeId为当前节点id的环节；
        :param node: 流程节点实例
        :param node_result: 流程节点实例运行结果
        :return:
        """
        if node_result is not None and node_result.is_assertion_result():
            for edge in self.flow.edges:
                if (edge.sourceNodeId == node.id and
                        f"{edge.sourceNodeId}_{node_result.node_variable.get('branch_id')}_right" == edge.sourceAnchorId):
                    return True
        else:
            for edge in self.flow.edges:
                if edge.sourceNodeId == node.id:
                    return True

    def get_next_node_list(self, node: INode, node_result: NodeResult | None) -> list[INode]:
        """
        获取下一个可执行节点列表
        :param node: 流程节点实例
        :param node_result: 流程节点实例运行结果
        :return:
        """
        # 判断是否中断执行
        if node_result.is_interrupt_exec(node):
            return []
        node_list = []

        def add_node(node_id: str):
            """
            添加节点实例
            :param node_id: 节点ID
            :return:
            """
            append_node = self.flow.get_node_by_id(node_id)
            if not append_node:
                return
            if append_node.properties.get('condition', "AND") == 'AND':
                if self.context_manager.dependent_node_been_executed(node_id):
                    node_list.append(
                        self.get_node_instance_by_node_id(node_id, [*node.up_node_id_list, node.node.id]))
            else:
                node_list.append(
                    self.get_node_instance_by_node_id(node_id, [*node.up_node_id_list, node.node.id]))

        if node_result is not None and node_result.is_assertion_result():
            for edge in self.flow.edges:
                if (edge.sourceNodeId == node.id and
                        f"{edge.sourceNodeId}_{node_result.node_variable.get('branch_id')}_right" == edge.sourceAnchorId):
                    add_node(edge.targetNodeId)
        else:
            for edge in self.flow.edges:
                if edge.sourceNodeId == node.id:
                    add_node(edge.targetNodeId)
        return node_list

    def run(self):
        if self.params.get('stream'):
            return self.run_stream(node=self.context_manager.start_node)
        return self.run_block(node=self.context_manager.start_node)

    def run_block(self, node: INode):
        """
        非流式响应
        @return: 结果
        """
        self.run_chain_async(node)
        while self.node_future_manager.is_run():
            pass
        details = self.context_manager.get_runtime_details()
        message_tokens = sum([row.get('message_tokens') for row in details.values() if
                              'message_tokens' in row and row.get('message_tokens') is not None])
        answer_tokens = sum([row.get('answer_tokens') for row in details.values() if
                             'answer_tokens' in row and row.get('answer_tokens') is not None])
        answer_text_list = self.context_manager.get_answer_text_list()
        answer_text = '\n\n'.join(
            '\n\n'.join([a.get('content') for a in answer]) for answer in
            answer_text_list)
        answer_list = reduce(lambda pre, _n: [*pre, *_n], answer_text_list, [])
        # self.work_flow_post_handler.handler(self.params['chat_id'], self.params['chat_record_id'], self)
        return self.base_to_response.to_block_response(self.params['chat_id'],
                                                       self.params['chat_record_id'], answer_text, True
                                                       , message_tokens, answer_tokens,
                                                       _status=status.HTTP_200_OK if self.status == 200 else status.HTTP_500_INTERNAL_SERVER_ERROR,
                                                       other_params={'answer_list': answer_list})

    def run_stream(self, node: INode):
        """
        流式响应
        @return:
        """
        self.run_chain_async(node)
        return tools.to_stream_response_simple(self.await_result())

    def run_chain_async(self, node: INode):
        future = executor.submit(self.run_chain_manage, node)
        self.node_future_manager.add(future)

    def run_chain_manage(self, node: INode):
        if node is None:
            start_node: Node = self.flow.get_start_node()
            node = self.get_node_instance(start_node)
        self.node_chunk_manage.add_node_chunk(node.node_chunk)
        # 添加节点
        self.context_manager.append_node(node)
        result = self.run_chain(node)
        if result is None:
            return
        node_list = self.get_next_node_list(node, result)
        if len(node_list) == 1:
            self.run_chain_manage(node_list[0])
        elif len(node_list) > 1:
            sorted_node_run_list = sorted(node_list, key=lambda n: n.node.y)
            # 获取到可执行的子节点
            result_list = [{'node': node, 'future': executor.submit(self.run_chain_manage, node)} for
                           node in
                           sorted_node_run_list]
            for r in result_list:
                self.node_future_manager.add(r.get('future'))

    def run_chain(self, node: INode):
        node_result_future = self.run_node_future(node)
        try:
            is_stream = self.params.get('stream', True)
            result = self.hand_event_node_result(node,
                                                 node_result_future) if is_stream else self.hand_node_result(
                node, node_result_future)
            return result
        except Exception as e:
            traceback.print_exc()
        return None

    def run_node_future(self, node: INode):
        try:
            node.valid_args(node.node_params, node.workflow_params)
            result = self.run_node(node)
            return NodeResultFuture(result, None, 200)
        except Exception as e:
            return NodeResultFuture(None, e, 500)

    def run_node(self, node: INode):
        result = node.run()
        return result

    def hand_node_result(self, node: INode, node_result_future: NodeResultFuture):
        try:
            node_result = node_result_future.result()
            result = node_result.write_context(node, self)
            if result is not None:
                # 阻塞获取结果
                list(result)
            return node_result
        except Exception as e:
            traceback.print_exc()
            self.status = 500
            node.get_write_error_context(e)
            self.context_manager.answer += str(e)
        finally:
            node.node_chunk.end()

    def hand_event_node_result(self, current_node: INode, node_result_future: NodeResultFuture):
        runtime_node_id = current_node.runtime_node_id
        real_node_id = current_node.runtime_node_id
        child_node = {}
        view_type = current_node.view_type
        try:
            current_result = node_result_future.result()
            result = current_result.write_context(current_node, self)
            if result is not None:
                if self.is_result(current_node, current_result):
                    for r in result:
                        reasoning_content = ''
                        content = r
                        child_node = {}
                        node_is_end = False
                        view_type = current_node.view_type
                        if isinstance(r, dict):
                            content = r.get('content')
                            child_node = {'runtime_node_id': r.get('runtime_node_id'),
                                          'chat_record_id': r.get('chat_record_id')
                                , 'child_node': r.get('child_node')}
                            if r.__contains__('real_node_id'):
                                real_node_id = r.get('real_node_id')
                            if r.__contains__('node_is_end'):
                                node_is_end = r.get('node_is_end')
                            view_type = r.get('view_type')
                            reasoning_content = r.get('reasoning_content')
                        chunk = self.base_to_response.to_stream_chunk_response(self.params['chat_id'],
                                                                               self.params['chat_record_id'],
                                                                               current_node.id,
                                                                               current_node.up_node_id_list,
                                                                               content, False, 0, 0,
                                                                               {'node_type': current_node.type,
                                                                                'runtime_node_id': runtime_node_id,
                                                                                'view_type': view_type,
                                                                                'child_node': child_node,
                                                                                'node_is_end': node_is_end,
                                                                                'real_node_id': real_node_id,
                                                                                'reasoning_content': reasoning_content})
                        current_node.node_chunk.add_chunk(chunk)
                    chunk = (self.base_to_response
                             .to_stream_chunk_response(self.params['chat_id'],
                                                       self.params['chat_record_id'],
                                                       current_node.id,
                                                       current_node.up_node_id_list,
                                                       '', False, 0, 0, {'node_is_end': True,
                                                                         'runtime_node_id': runtime_node_id,
                                                                         'node_type': current_node.type,
                                                                         'view_type': view_type,
                                                                         'child_node': child_node,
                                                                         'real_node_id': real_node_id,
                                                                         'reasoning_content': ''}))
                    current_node.node_chunk.add_chunk(chunk)
                else:
                    list(result)
            return current_result
        except Exception as e:
            # 添加节点
            traceback.print_exc()
            chunk = self.base_to_response.to_stream_chunk_response(self.params['chat_id'],
                                                                   self.params['chat_record_id'],
                                                                   current_node.id,
                                                                   current_node.up_node_id_list,
                                                                   'Exception:' + str(e), False, 0, 0,
                                                                   {'node_is_end': True,
                                                                    'runtime_node_id': current_node.runtime_node_id,
                                                                    'node_type': current_node.type,
                                                                    'view_type': current_node.view_type,
                                                                    'child_node': {},
                                                                    'real_node_id': real_node_id})
            current_node.node_chunk.add_chunk(chunk)
            current_node.get_write_error_context(e)
            self.status = 500
            return None
        finally:
            current_node.node_chunk.end()

    def await_result(self):
        try:
            while self.node_future_manager.is_run():
                while True:
                    chunk = self.node_chunk_manage.pop()
                    if chunk is not None:
                        yield chunk
                    else:
                        break
            while True:
                chunk = self.node_chunk_manage.pop()
                if chunk is None:
                    break
                yield chunk
        finally:
            while self.node_future_manager.is_run():
                pass
            details = self.context_manager.get_runtime_details()
            message_tokens = sum([row.get('message_tokens') for row in details.values() if
                                  'message_tokens' in row and row.get('message_tokens') is not None])
            answer_tokens = sum([row.get('answer_tokens') for row in details.values() if
                                 'answer_tokens' in row and row.get('answer_tokens') is not None])
            # self.work_flow_post_handler.handler(self.params['chat_id'], self.params['chat_record_id'], self)
            yield self.base_to_response.to_stream_chunk_response(self.params['chat_id'],
                                                                 self.params['chat_record_id'],
                                                                 '',
                                                                 [],
                                                                 '', True, message_tokens, answer_tokens, {})


if __name__ == "__main__":
    pass