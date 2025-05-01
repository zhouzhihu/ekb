# -*- coding: utf-8 -*-
"""
    @project: ekb
    @Author：13560107927
    @file： base_database_node.py
    @date：2025/4/30 星期三 11:06 
    @desc:
"""
import time
from core.workflow.i_step_node import NodeResult
from core.workflow.nodes.database_node.entities import DatabaseNodeData
from core.workflow.nodes.database_node.executor import SQLExecute, TableSchema
from core.workflow.nodes.database_node.i_database_node import IDatabaseNode

def write_context(step_variable: dict, global_variable: dict, node, workflow):
    if step_variable is not None:
        for key in step_variable:
            node.context[key] = step_variable[key]
        if workflow.is_result(node, NodeResult(step_variable, global_variable)) and 'result' in step_variable:
            result = str(step_variable['result']) + '\n'
            yield result
            node.answer_text = result
    node.context['run_time'] = time.time() - node.context['start_time']

class BaseDatabaseNode(IDatabaseNode):

    def execute(self, node_data: DatabaseNodeData, **kwargs) -> NodeResult:
        if node_data.type == 'sql':
            sql_execute = SQLExecute(
                db_uri=node_data.db_uri,
                query=node_data.query,
                format=node_data.format,
                config_options=node_data.config_options)
            result = sql_execute.execute()
            self.context["query"] = node_data.query
            self.context["format"] = node_data.format
            for r in result:
                return NodeResult({'result': r}, {},
                              _write_context=write_context)
        if node_data.type == 'schema':
            table_schema = TableSchema(
                db_uri=node_data.db_uri,
                db_schema=node_data.db_schema,
                tables=node_data.tables,
                config_options=node_data.config_options
            )
            result = table_schema.execute()
            self.context["schema"] = node_data.db_schema
            self.context["tables"] = node_data.tables
            for r in result:
                return NodeResult({'result': r}, {},
                                  _write_context=write_context)
        return NodeResult({}, {}, _write_context=write_context)

    def get_details(self, index: int, **kwargs):
        return {
            'name': self.node.properties.get('stepName'),
            "index": index,
            "result": self.context.get('result'),
            "query": self.context.get('query'),
            "format": self.context.get('format'),
            "schema": self.context.get('schema'),
            "tables": self.context.get('tables'),
            'run_time': self.context.get('run_time'),
            'type': self.node.type,
            'status': self.status,
            'err_message': self.err_message
        }