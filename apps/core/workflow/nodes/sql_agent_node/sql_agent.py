# -*- coding: utf-8 -*-
"""
    @project: ekb
    @Author：13560107927
    @file： sql_agent.py
    @date：2025/5/12 星期一 16:24 
    @desc:
"""
import asyncio
from typing import Literal

from langchain_community.agent_toolkits import SQLDatabaseToolkit
from langchain_community.utilities import SQLDatabase
from langchain_core.language_models import BaseLanguageModel
from langchain_core.messages import AIMessage, AIMessageChunk, SystemMessage, HumanMessage, ToolMessage
from langgraph.graph import END, START, MessagesState, StateGraph
from langgraph.prebuilt import ToolNode

tool_message_template = """
<details>
    <summary>
        <strong>Called Tool: <em>%s</em></strong>
    </summary>

```text
%s
```
</details>

"""

class SqlAgent:
    def __init__(self, db: SQLDatabase, llm: BaseLanguageModel):
        self.db = db
        self.llm = llm
        toolkit = SQLDatabaseToolkit(db=db, llm=llm)
        self.tools = toolkit.get_tools()
        self.get_schema_tool = next(tool for tool in self.tools if tool.name == "sql_db_schema")
        self.get_schema_node = ToolNode([self.get_schema_tool], name="get_schema")
        self.run_query_tool = next(tool for tool in self.tools if tool.name == "sql_db_query")
        self.run_query_node = ToolNode([self.run_query_tool], name="run_query")
        self.generate_query_system_prompt = """
                You are an agent designed to interact with a SQL database.
                Given an input question, create a syntactically correct {dialect} query to run,
                then look at the results of the query and return the answer.

                You can order the results by a relevant column to return the most interesting
                examples in the database. Never query for all the columns from a specific table,
                only ask for the relevant columns given the question.

                DO NOT make any DML statements (INSERT, UPDATE, DELETE, DROP etc.) to the database.
                表结构说明如下：
                -- field1：所属应用系统
                -- field2：服务器名称
                -- field3：服务器唯一标识
                -- field4：服务器主机名
                -- field5：服务器IP地址
                -- field6：CPU型号及核心数
                -- field7：内存大小（GB）
                -- field8：磁盘类型及容量
                -- field9：操作系统及版本
                -- field10：运行状态（在线/维护/下线）
                -- field11：服务器在机架中的位置
                -- field12：服务器购买日期
                -- field13：保修到期日期
                """.format(
            dialect=db.dialect,
            top_k=5,
        )
        self.check_query_system_prompt = """
        You are a SQL expert with a strong attention to detail.
        Double check the {dialect} query for common mistakes, including:
        - Using NOT IN with NULL values
        - Using UNION when UNION ALL should have been used
        - Using BETWEEN for exclusive ranges
        - Data type mismatch in predicates
        - Properly quoting identifiers
        - Using the correct number of arguments for functions
        - Casting to the correct data type
        - Using the proper columns for joins

        If there are any of the above mistakes, rewrite the query. If there are no mistakes,
        just reproduce the original query.

        You will call the appropriate tool to execute the query after running this check.
        """.format(dialect=db.dialect)

    def build(self):
        def should_continue(state: MessagesState) -> Literal[END, "check_query"]:
            messages = state["messages"]
            last_message = messages[-1]
            if not last_message.tool_calls:
                return END
            else:
                return "check_query"

        builder = StateGraph(MessagesState)
        builder.add_node(self.list_tables)
        builder.add_node(self.call_get_schema)
        builder.add_node(self.get_schema_node, "get_schema")
        builder.add_node(self.generate_query)
        builder.add_node(self.check_query)
        builder.add_node(self.run_query_node, "run_query")

        builder.add_edge(START, "list_tables")
        builder.add_edge("list_tables", "call_get_schema")
        builder.add_edge("call_get_schema", "get_schema")
        builder.add_edge("get_schema", "generate_query")
        builder.add_conditional_edges(
            "generate_query",
            should_continue,
        )
        builder.add_edge("check_query", "run_query")
        builder.add_edge("run_query", "generate_query")

        return builder.compile()

    async def _yield_response(self, message_list):
        agent = self.build()
        response = agent.astream({"messages": message_list}, stream_mode='messages')
        async for chunk in response:
            if isinstance(chunk[0], ToolMessage):
                content = tool_message_template % (chunk[0].name, chunk[0].content)
                chunk[0].content = content
                yield chunk[0]
            if isinstance(chunk[0], AIMessageChunk):
                yield chunk[0]


    def generator(self, message_list):
        loop = asyncio.new_event_loop()
        try:
            async_gen = self._yield_response(message_list)
            while True:
                try:
                    chunk = loop.run_until_complete(self.anext_async(async_gen))
                    yield chunk
                except StopAsyncIteration:
                    break
        except Exception as e:
            print(f'exception: {e}')
        finally:
            loop.close()

    async def anext_async(self, agen):
        return await agen.__anext__()

    # Example: create a predetermined tool call
    def list_tables(self, state: MessagesState):
        tool_call = {
            "name": "sql_db_list_tables",
            "args": {},
            "id": "abc123",
            "type": "tool_call",
        }
        tool_call_message = AIMessage(content="", tool_calls=[tool_call])

        list_tables_tool = next(tool for tool in self.tools if tool.name == "sql_db_list_tables")
        tool_message = list_tables_tool.invoke(tool_call)
        response = AIMessage(f"Available tables: {tool_message.content}")
        print(f"list_tables response: {response}")
        return {"messages": [tool_call_message, tool_message, response]}


    # Example: force a model to create a tool call
    def call_get_schema(self, state: MessagesState):
        # Note that LangChain enforces that all models accept `tool_choice="any"`
        # as well as `tool_choice=<string name of tool>`.
        llm_with_tools = self.llm.bind_tools([self.get_schema_tool], tool_choice="any")
        response = llm_with_tools.invoke(state["messages"])
        print(f"call_get_schema response: {response}")
        return {"messages": [response]}


    def generate_query(self, state: MessagesState):
        system_message = SystemMessage(self.generate_query_system_prompt)
        # We do not force a tool call here, to allow the model to
        # respond naturally when it obtains the solution.
        llm_with_tools = self.llm.bind_tools([self.run_query_tool])
        response = llm_with_tools.invoke([system_message] + state["messages"])
        print(f"generate_query response: {response}")
        return {"messages": [response]}

    def check_query(self, state: MessagesState):
        system_message = SystemMessage(self.check_query_system_prompt)
        # Generate an artificial user message to check
        tool_call = state["messages"][-1].tool_calls[0]
        user_message = HumanMessage(tool_call["args"]["query"])
        llm_with_tools = self.llm.bind_tools([self.run_query_tool], tool_choice="any")
        response = llm_with_tools.invoke([system_message, user_message])
        response.id = state["messages"][-1].id
        return {"messages": [response]}