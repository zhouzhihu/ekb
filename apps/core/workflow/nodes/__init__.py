# -*- coding: utf-8 -*-
"""
    @project: ekb
    @Author：13560107927
    @file： __init__.py.py
    @date：2025/4/22 星期二 8:57 
    @desc:
"""
from .http_request_node import BaseHttpRequestNodeNode
from .start_node import *
from .direct_reply_node import *
from .search_dataset_node import *
from .ai_chat_step_node import *
from .question_node import *
from .condition_node import *
from .function_node import *
from .document_extract_node import *
from .sql_agent_node import *
from .variable_assign_node import *
from .mcp_node import *

node_list = [BaseStartStepNode, BaseReplyNode, BaseSearchDatasetNode,
             BaseChatNode, BaseQuestionNode, BaseConditionNode,
             BaseFunctionNodeNode, BaseHttpRequestNodeNode, BaseDocumentExtractNode,
             BaseSqlAgentNode, BaseVariableAssignNode, BaseMcpNode]

def get_node(node_type):
    find_list = [node for node in node_list if node.type == node_type]
    if len(find_list) > 0:
        return find_list[0]
    return None