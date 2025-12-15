# -*- coding: utf-8 -*-
"""
    @project: ekb
    @Author：13560107927
    @file： provider.py
    @date：2025/3/31 星期一 16:02 
    @desc:
"""
import uuid
from typing import Any

from django.db.models import QuerySet
from drf_yasg.utils import swagger_auto_schema
from langchain_core.messages import HumanMessage
from rest_framework.decorators import action
from rest_framework.views import APIView
from rest_framework.views import Request
from django.utils.translation import gettext_lazy as _

from core.app.app_config.entities import DatasetEntity, DatasetRetrieveConfigEntity
from core.app.entities.app_invoke_entities import InvokeFrom
from core.auth import TokenAuth
from core.auth.authentication import has_permissions
from core.auth.authentication_constants import PermissionConstants
from core.exception.exceptions import EkbApiException
from core.indexing_runner import IndexingRunner
from core.model_manager import ModelManager
from core.models_provider import provider_manager
from core.rag.datasource.retrieval_service import RetrievalService
from core.rag.extractor.entity.extract_setting import ExtractSetting
from core.rag.index_processor.index_processor_factory import IndexProcessorFactory
from core.rag.models.document import Document
from core.rag.retrieval.dataset_retrieval import DatasetRetrieval
from core.rag.retrieval.retrieval_methods import RetrievalMethod
from core.workflow.i_step_node import WorkFlowPostHandler
from core.workflow.workflow_manage import WorkflowManage, Flow
from dataset.models.data_set import Document as DatasetDocument, Dataset
from core.web import result
from setting.serializers.provider_open_api_serializers import ProviderOpenApiSerializer


class ProviderView(APIView):
    authentication_classes = [TokenAuth]

    @action(methods=['GET'], detail=False)
    @swagger_auto_schema(operation_summary=_('Get a list of model suppliers'),
                         operation_id=_('Get a list of model suppliers')
        , tags=[_('provider')])
    @has_permissions(PermissionConstants.MODEL_READ)
    def get(self, request: Request):
        return result.success(provider_manager.get_provider(model_type=request.query_params.get('model_type')))

    class ModelTypeList(APIView):
        authentication_classes = [TokenAuth]

        @staticmethod
        def workflow_test(user_id: str):

            ECHART_PROMPT_TEMPLATE = """
            ### 角色
            你是一个数据分析师，需要根据上个模型生成的 SQL 及其查询结果，优先回答用户问题，回答内容不要发散，并且将关联问题的结果进行分析并以 JSON 格式返回给用户。
            ### 参数
            - **用户问题：
            {{开始.question}}
            - **SQL 查询结果**：
            {{数据库.answer}}
            ### 图表使用场景
            - 线性图 ：适用于展示趋势变化的数据，例如时间序列数据（如每月、每年的变化）。
            - 柱状图 ：适用于比较不同类别之间的数量或占比，例如各市的占比情况。
            - 饼状图 ：适用于展示整体的组成部分及其比例，通常用于单维度的比例分布。
            ### 要求：
            1. 优先回答用户问题，回答内容不要发散。
            2. 根据用户问题正确使用线性图/柱状图/饼状图。
            3. 将返回内容放入到 JSON 中，格式如下：
            ```json
            {
            "results": "用md格式先回复用户问题，其它维度数据简单概括，但是数据一定要展示出来",
            "ECHarts": "1",  // 如果需要生成图表，则为 "1"；否则为 "0"
            "chartType": "线性图/柱状图/饼状图",  // 图表类型（仅当 ECHarts 为 true 时提供）
            "chartTitle": "图表标题",            // 图表标题（仅当 ECHarts 为 true 时提供）
            "chartData": "图表的数据，多个用;隔开", // 图表数据（仅当 ECHarts 为 true 时提供）
            "chartXAxis": "图表的X轴，多个用;隔开"   // 图表的X轴数据（仅当 ECHarts 为 true 时提供）
            }
            ```
            #### 注意事项：
            - 如果查询结果适合生成图表，则 ECHarts 设置为 "1"，并补充 chartType、chartTitle、chartData 和 chartXAxis 字段。
            - 如果查询结果不适合生成图表，则 ECHarts 设置为 "0"，并省略 chartType、chartTitle、chartData 和 chartXAxis 字段。
            - 咨询占比必须使用饼状图进行展示，饼状图chartData中应返回百分比。
            """

            code: str = """
import re
import json

def main(arg1: str) -> dict:
    # 默认返回值
    default_output = {
        "results": "",
        "ECHarts": "0",
        "chartType": "",
        "chartTitle": "",
        "chartData": "",
        "chartXAxis": ""
    }

    try:
        # 使用正则表达式提取被 ```json 和 ``` 包裹的内容
        match = re.search(r'```json\s*([\s\S]*?)\s*```', arg1)
        if not match:
            raise ValueError("输入字符串中未找到有效的 JSON 数据")

        # 提取 JSON 字符串
        json_str = match.group(1).strip()

        # 将 JSON 字符串解析为 Python 字典
        result_dict = json.loads(json_str)
    except Exception as e:
        # 如果解析失败，打印错误信息并返回默认输出
        print(f"解析失败: {e}")
        return default_output

    # 检查是否包含 ECHarts 字段
    if "ECHarts" not in result_dict:
        result_dict["ECHarts"] = "0"  # 默认设置为 "0"

    # 根据 ECHarts 的值动态检查图表相关字段
    if result_dict["ECHarts"] == "1":
        required_chart_fields = ["chartType", "chartTitle", "chartData", "chartXAxis"]
        for field in required_chart_fields:
            if field not in result_dict:
                result_dict[field] = ""  # 自动补全缺失字段为空字符串

    # 构造返回值
    return {
        "results": str(result_dict.get("results", "")),
        "ECHarts": str(result_dict.get("ECHarts", "0")),
        "chartType": str(result_dict.get("chartType", "")),
        "chartTitle": str(result_dict.get("chartTitle", "")),
        "chartData": str(result_dict.get("chartData", "")),
        "chartXAxis": str(result_dict.get("chartXAxis", ""))
    }
"""

            work_flow: dict = {
                "nodes": [
                    {
                        "id": "base-node",
                        "type": "base-node",
                        "x": 360,
                        "y": 2810,
                        "properties": {
                            "config": {

                            },
                            "height": 825.6,
                            "stepName": "基本信息",
                            "node_data": {
                                "desc": "",
                                "name": "maxkbapplication",
                                "prologue": "您好，我是 MaxKB 小助手，您可以向我提出 MaxKB 使用问题。\n- MaxKB 主要功能有什么？\n- MaxKB 支持哪些大语言模型？\n- MaxKB 支持哪些文档类型？"
                            },
                            "input_field_list": [

                            ]
                        }
                    },
                    {
                        "id": "start-node",
                        "type": "start-node",
                        "x": 430,
                        "y": 3660,
                        "properties": {
                            "config": {
                                "fields": [
                                    {
                                        "label": "用户问题",
                                        "value": "question"
                                    }
                                ],
                                "globalFields": [
                                    {
                                        "label": "当前时间",
                                        "value": "time"
                                    }
                                ]
                            },
                            "height": 276,
                            "stepName": "开始"
                        }
                    },
                    {
                        "id": "a931efe1-5b66-46e0-ae3b-0160cb18eeb5",
                        "type": "sql-agent-node",
                        "x": 520,
                        "y": 3210,
                        "properties": {
                            "config": {
                                "fields": [
                                    {
                                        "label": "执行结果",
                                        "value": "answer"
                                    }
                                ]
                            },
                            "height": 794,
                            "stepName": "数据库",
                            "node_data": {
                                "dialogue_number": 0,
                                "model_id": "c1f05290-f71f-11ef-9c20-0242ac110006",
                                "system": "",
                                "prompt": "{{开始.question}}",
                                "examples": [
                                    ["查询账户表Account的年龄字段为空的数量?", "select count(*) as count from \"account\" where age is null or age = ''"],
                                    ["查询账户表Account所有年龄字段", "select age from \"account\""],
                                    ["查询账户表Account所有年龄和性别字段数据", "select age, sex from \"account\""],
                                    ["查询账户表中时间为2025-5-4的数据", "select * from \"account\" where create_date AT TIME ZONE 'Asia/Shanghai' >= '2025-05-04 00:00:00' and create_date AT TIME ZONE 'Asia/Shanghai' < '2025-05-05 00:00:00'"],
                                    ["按时间统计账户表中数据", "SELECT to_char(create_date AT TIME ZONE 'Asia/Shanghai', 'YYYY-MM-DD')  AS date, COUNT(1) AS count FROM \"user\" GROUP BY date ORDER BY date"]
                                ],
                                "table_names_to_use": ["user", "dataset", "document"],
                                "db_uri": "postgresql://postgres:123@localhost:5432/maxkb"
                            }
                        }
                    }
                ],
                "edges": [
                    {
                        "id": "7d0f166f-c472-41b2-b9a2-c294f4c83d73",
                        "type": "app-edge",
                        "sourceNodeId": "start-node",
                        "targetNodeId": "a931efe1-5b66-46e0-ae3b-0160cb18eeb5",
                        "startPoint": {
                            "x": 590,
                            "y": 3660
                        },
                        "endPoint": {
                            "x": 680,
                            "y": 3210
                        },
                        "properties": {

                        },
                        "pointsList": [
                            {
                                "x": 590,
                                "y": 3660
                            },
                            {
                                "x": 700,
                                "y": 3660
                            },
                            {
                                "x": 570,
                                "y": 3210
                            },
                            {
                                "x": 680,
                                "y": 3210
                            }
                        ],
                        "sourceAnchorId": "start-node_right",
                        "targetAnchorId": "a931efe1-5b66-46e0-ae3b-0160cb18eeb5_left"
                    }
                ]
            }
            client_id: str = str(uuid.uuid1())
            client_type: str = 'App'
            work_flow_manage = WorkflowManage(
                Flow.new_instance(work_flow), {
                    'history_chat_record': [],
                    'question': '按创建时间统计用户个数？',
                    'chat_id': str(uuid.uuid1()),
                    'chat_record_id': str(uuid.uuid1()),
                    'stream': False,
                    're_chat': False,
                    'client_id': client_id,
                    'client_type': client_type,
                    'user_id': user_id
                },
                WorkFlowPostHandler(None, client_id, client_type),
                document_list=[{'file_id': '5634323c-fc96-11ef-83e7-0242ac110008', 'name': 'test.docx'}],
            )
            r = work_flow_manage.run()
            for x in r:
                print(x)

        @action(methods=['GET'], detail=False)
        @swagger_auto_schema(operation_summary=_('Get a list of model types'),
                             operation_id=_('Get a list of model types'),
                             manual_parameters=ProviderOpenApiSerializer.ModelTypeList.get_request_params_api(),
                             responses=result.get_api_array_response(ProviderOpenApiSerializer.ModelTypeList.get_response_body_api())
            , tags=[_('provider')])
        @has_permissions(PermissionConstants.MODEL_READ)
        def get(self, request: Request):
            # --------模型测试-------
            print(f"request.user.id = {request.user.id}")
            # model_instance = ModelManager().get_model_instance(user_id=str(request.user.id), model_type="LLM", model_name="deepseek-r1:32b", provider="model_ollama_provider")
            # model_instance.model.get_num_tokens("111111")
            # try:
            #     res = model_instance.invoke_llm([HumanMessage(content='你是谁？')])
            #     for chunk in res:
            #         print(chunk)
            # except Exception as e:
            #     if isinstance(e, EkbApiException):
            #         raise e
            #     raise EkbApiException("0000",'Verification failed, please check whether the parameters are correct')

            # 流程测试
            self.workflow_test(request.user.id)

            # 文档索引
            # IndexingRunner().run(dataset_documents=[QuerySet(DatasetDocument).filter(id="cf22a712-f976-11ef-864b-0242ac110008").first()])

            default_retrieval_model: dict[str, Any] = {
                "search_method": RetrievalMethod.SEMANTIC_SEARCH.value,
                "reranking_enable": True,
                "reranking_model": {"reranking_provider_name": "model_ollama_provider", "reranking_model_name": "linux6200/bge-reranker-v2-m3"},
                "top_k": 3,
                "score_threshold_enabled": False,
                "score_threshold": 0.9,
                "weights": None
            }
            all_documents: list[Document] = []
            exceptions: list[str] = []
            # 关键字搜索
            # RetrievalService.keyword_search(dataset_id="97cadec6-f8bd-11ef-a822-0242ac110008", query="通行证如何办理？", top_k=4, all_documents = all_documents, exceptions=exceptions)
            # 向量搜索
            # RetrievalService.embedding_search(
            #     dataset_id="97cadec6-f8bd-11ef-a822-0242ac110008",
            #     query="通行证如何办理？",
            #     top_k=4,
            #     all_documents=all_documents,
            #     retrieval_method=RetrievalMethod.SEMANTIC_SEARCH.value,
            #     reranking_model=default_retrieval_model["reranking_model"],
            #     exceptions=exceptions,
            #     score_threshold=0.1,
            # )
            # print("------------result----------")
            # for doc in all_documents:
            #     print(doc)
            # 全文匹配
            # RetrievalService.full_text_index_search(
            #     dataset_id="97cadec6-f8bd-11ef-a822-0242ac110008",
            #     query="办理方式",
            #     top_k=4,
            #     all_documents=all_documents,
            #     retrieval_method=RetrievalMethod.FULL_TEXT_SEARCH.value,
            #     reranking_model=default_retrieval_model["reranking_model"],
            #     exceptions=exceptions,
            #     score_threshold=0.1,
            # )
            # print("------------result----------")
            # for doc in all_documents:
            #     print(doc)
            # 聚合搜索
            # all_documents = RetrievalService.retrieve(
            #     dataset_id="43064688-19d7-11f0-854d-0242ac110008",
            #     query="不同申请事由需要提交哪些相应材料？",
            #     top_k=4,
            #     retrieval_method=RetrievalMethod.HYBRID_SEARCH.value,
            #     reranking_model=default_retrieval_model["reranking_model"],
            #     score_threshold=0.1,
            # )
            # print("------------all----------")
            # for doc in all_documents:
            #     print(doc)
            # 数据集入口搜索
            # dataset_entity = DatasetEntity(
            #     dataset_ids=["43064688-19d7-11f0-854d-0242ac110008"],
            #     retrieve_config=DatasetRetrieveConfigEntity(
            #         retrieve_strategy=DatasetRetrieveConfigEntity.RetrieveStrategy.MULTIPLE,
            #         top_k=4,
            #         score_threshold=0.9,
            #         rerank_mode="reranking_model",
            #         reranking_enabled=True,
            #         reranking_model={"reranking_provider_name":"model_ollama_provider","reranking_model_name":"linux6200/bge-reranker-v2-m3"}
            #     )
            # )
            # context, document_context_list = DatasetRetrieval().retrieve(
            #     app_id="21ca2c94-1a9f-11f0-9ded-0242ac110008",
            #     user_id="f0dd8f71-e4ee-11ee-8c84-a8a1595801ab",
            #     config=dataset_entity,
            #     query="收费依据",
            #     invoke_from=InvokeFrom.WEB_APP,
            # )
            # print(f"context: {context}")
            # for document_context in document_context_list:
            #     print(f"document_context: {document_context.segment_id}")
            # Dataset检索
            # dataset = Dataset.objects.filter(id="43064688-19d7-11f0-854d-0242ac110008").first()
            # retrieval_model = dataset.retrieval_model
            # all_documents = DatasetRetrieval().multiple_retrieve(
            #     app_id="11ca2c94-1a9f-11f0-9ded-0242ac110008",
            #     user_id=str(dataset.user_id),
            #     available_datasets=[dataset],
            #     query="通行证如何办理？",
            #     top_k=retrieval_model.get("top_k") or 2,
            #     score_threshold=retrieval_model.get("score_threshold", 0.0)
            #     if retrieval_model["score_threshold_enabled"]
            #     else 0.0,
            #     reranking_mode="reranking_model",
            #     reranking_model=retrieval_model.get("reranking_model", None)
            #     if retrieval_model["reranking_enable"]
            #     else None,
            #     user_from=InvokeFrom.WEB_APP.value,
            # )
            # print("------------dataset result----------")
            # for doc in all_documents:
            #     print(doc)
            # --------文档拆分测试--------
            # index_processor_test = IndexProcessorFactory("text_model").init_index_processor()
            # # extract
            # extract_setting_test = ExtractSetting(
            #     datasource_type="upload_file", document_model="text_model",
            #     upload_file_key="test.pdf", upload_file_user_id="123"
            # )
            # text_docs_test: list[Document] = index_processor_test.extract(extract_setting_test,
            #                                                               process_rule_mode="automatic")
            #
            # # transform
            # processing_rule = {
            #     "rules": {
            #         "pre_processing_rules": [
            #             {"id": "remove_extra_spaces", "enabled": True},
            #             {"id": "remove_urls_emails", "enabled": False},
            #         ],
            #         "segmentation": {"delimiter": "\n", "max_tokens": 500, "chunk_overlap": 50},
            #     }
            # }
            #
            # embedding_model_instance = ModelManager().get_model_instance(user_id=str(request.user.id), model_type="EMBEDDING",
            #                                                    model_name="quentinz/bge-large-zh-v1.5:latest",
            #                                                    provider="model_ollama_provider")
            # print(f"embedding_model_instance = {embedding_model_instance}")
            # documents = index_processor_test.transform(
            #     text_docs_test,
            #     embedding_model_instance=embedding_model_instance,
            #     process_rule=processing_rule,
            # )
            #
            # for doc in documents:
            #     print("------22")
            #     print(doc.page_content)
            a = ""
            return result.success(provider_manager.get_model_type_list(request.query_params.get('provider')))

    class ModelList(APIView):
        authentication_classes = [TokenAuth]

        @action(methods=['GET'], detail=False)
        @swagger_auto_schema(operation_summary=_('Get the model creation form'),
                             operation_id=_('Get the model creation form'),
                             manual_parameters=ProviderOpenApiSerializer.ModelList.get_request_params_api(),
                             responses=result.get_api_array_response(ProviderOpenApiSerializer.ModelList.get_response_body_api())
            , tags=[_('provider')]
                             )
        @has_permissions(PermissionConstants.MODEL_READ)
        def get(self, request: Request):
            print(f"user_id = {request.user.id}")
            provider = request.query_params.get('provider')
            model_type = request.query_params.get('model_type')
            return result.success(provider_manager.get_model_list(provider=provider, model_type=model_type))

    class ModelParamsForm(APIView):
        authentication_classes = [TokenAuth]

        @action(methods=['GET'], detail=False)
        @swagger_auto_schema(operation_summary=_('Get model default parameters'),
                             operation_id=_('Get the model creation form'),
                             manual_parameters=ProviderOpenApiSerializer.ModelParamsForm.get_request_params_api()
            , tags=[_('provider')]
                             )
        @has_permissions(PermissionConstants.MODEL_READ)
        def get(self, request: Request):
            return result.success(provider_manager.get_model_parameter(request.query_params.get('provider'),
                                                                       request.query_params.get('model_type'),
                                                                       request.query_params.get('model_name')))

    class ModelForm(APIView):
        authentication_classes = [TokenAuth]

        @action(methods=['GET'], detail=False)
        @swagger_auto_schema(operation_summary=_('Get the model creation form'),
                             operation_id=_('Get the model creation form'),
                             manual_parameters=ProviderOpenApiSerializer.ModelForm.get_request_params_api(),
                             tags=[_('provider')])
        @has_permissions(PermissionConstants.MODEL_READ)
        def get(self, request: Request):
            provider = request.query_params.get('provider')
            return result.success(provider_manager.get_provider_credential(provider=provider))