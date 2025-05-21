# -*- coding: utf-8 -*-
"""
    @project: ekb
    @Author：13560107927
    @file： base_http_request_node.py
    @date：2025/4/28 星期一 11:35 
    @desc:
"""
import time
from configs import ekb_config
from core.workflow.i_step_node import NodeResult
from core.workflow.nodes.http_request_node.entities import HttpRequestNodeData, HttpRequestNodeTimeout
from core.workflow.nodes.http_request_node.executor import Executor
from core.workflow.nodes.http_request_node.i_http_request_node import IHttpRequestNode

HTTP_REQUEST_DEFAULT_TIMEOUT = HttpRequestNodeTimeout(
    connect=ekb_config.HTTP_REQUEST_MAX_CONNECT_TIMEOUT,
    read=ekb_config.HTTP_REQUEST_MAX_READ_TIMEOUT,
    write=ekb_config.HTTP_REQUEST_MAX_WRITE_TIMEOUT,
)

def write_context(step_variable: dict, global_variable: dict, node, workflow):
    if step_variable is not None:
        for key in step_variable:
            node.context[key] = step_variable[key]
        if workflow.is_result(node, NodeResult(step_variable, global_variable)) and 'result' in step_variable:
            result = str(step_variable['result']) + '\n'
            yield result
            node.answer_text = result
    node.context['run_time'] = time.time() - node.context['start_time']

class BaseHttpRequestNodeNode(IHttpRequestNode):

    def save_context(self, details, workflow_manage_context):
        self.context['result'] = details.get('result')
        self.context['status_code'] = details.get('status_code')
        if self.node_params.get('is_result', False):
            self.answer_text = str(details.get('result'))

    @staticmethod
    def _get_request_timeout(node_data: HttpRequestNodeData) -> HttpRequestNodeTimeout:
        timeout = node_data.timeout
        if timeout is None:
            return HTTP_REQUEST_DEFAULT_TIMEOUT

        timeout.connect = timeout.connect or HTTP_REQUEST_DEFAULT_TIMEOUT.connect
        timeout.read = timeout.read or HTTP_REQUEST_DEFAULT_TIMEOUT.read
        timeout.write = timeout.write or HTTP_REQUEST_DEFAULT_TIMEOUT.write
        return timeout

    def execute(self, node_data: HttpRequestNodeData, **kwargs) -> NodeResult:
        http_executor = Executor(
            node_data=node_data,
            timeout=self._get_request_timeout(node_data),
            max_retries=0,
        )
        response = http_executor.invoke()
        if not response.response.is_success:
            raise ValueError(f"Request failed with status code {response.status_code}")
        return NodeResult({'result': response.text, "status_code": response.status_code}, {}, _write_context=write_context)

    def get_details(self, index: int, **kwargs):
        return {
            'name': self.node.properties.get('stepName'),
            "index": index,
            "result": self.context.get('result'),
            "status_code": self.context.get('status_code'),
            'run_time': self.context.get('run_time'),
            'type': self.node.type,
            'status': self.status,
            'err_message': self.err_message
        }