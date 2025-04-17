# -*- coding: utf-8 -*-
"""
    @project: ekb
    @Author：13560107927
    @file： dataset_retrieval.py
    @date：2025/4/16 星期三 9:24 
    @desc:
"""
import threading
from typing import Any, Optional

from django.db.models import F

from core.app.app_config.entities import DatasetEntity, DatasetRetrieveConfigEntity
from core.app.entities.app_invoke_entities import InvokeFrom
from core.rag.data_post_processor.data_post_processor import DataPostProcessor
from core.rag.datasource.retrieval_service import RetrievalService
from core.rag.entities.context_entities import DocumentContext
from core.rag.index_processor.constant.index_type import IndexType
from core.rag.models.document import Document
from core.rag.rerank.rerank_type import RerankMode
from core.rag.retrieval.retrieval_methods import RetrievalMethod
from dataset.models.data_set import DatasetQuery, Paragraph, Dataset
from setting.models.model import Model
from dataset.models.data_set import Document as DatasetDocument

default_retrieval_model: dict[str, Any] = {
    "search_method": RetrievalMethod.SEMANTIC_SEARCH.value,
    "reranking_enable": False,
    "reranking_model": {"reranking_provider_name": "", "reranking_model_name": ""},
    "top_k": 2,
    "score_threshold_enabled": False,
}

class DatasetRetrieval:
    def __init__(self, application_generate_entity=None):
        self.application_generate_entity = application_generate_entity

    def retrieve(
        self,
        app_id: str,
        user_id: str,
        config: DatasetEntity,
        query: str,
        invoke_from: InvokeFrom,
    ) -> Optional[str]:
        """
        Retrieve dataset.
        :param app_id: app_id
        :param user_id: user_id
        :param config: dataset config
        :param query: query
        :param invoke_from: invoke from
        :return:
        """
        dataset_ids = config.dataset_ids
        if len(dataset_ids) == 0:
            return None
        retrieve_config = config.retrieve_config

        available_datasets = []
        for dataset_id in dataset_ids:
            # get dataset from dataset id
            dataset = Dataset.objects.filter(id=dataset_id).first()
            # pass if dataset is not available
            if not dataset:
                continue
            available_datasets.append(dataset)

        all_documents = []
        user_from = "account" if invoke_from in {InvokeFrom.EXPLORE, InvokeFrom.DEBUGGER} else "end_user"
        if retrieve_config.retrieve_strategy == DatasetRetrieveConfigEntity.RetrieveStrategy.SINGLE:
            pass
            # TODO 待实现通过PlanningStrategy来实现单个知识库选择

            # model_manager = ModelManager()
            # model_instance = model_manager.get_model_instance(
            #     user_id=user_id, model_type=ModelType.LLM.name, provider=model_config.provider, model_name=model_config.model
            # )
            #
            # # get model schema
            # model_schema = model_instance.get_model_schema()
            #
            # if not model_schema:
            #     return None
            #
            # planning_strategy = PlanningStrategy.REACT_ROUTER
            # features = model_schema.features
            # if features:
            #     if ModelFeature.TOOL_CALL in features or ModelFeature.MULTI_TOOL_CALL in features:
            #         planning_strategy = PlanningStrategy.ROUTER

            # all_documents = self.single_retrieve(
            #     app_id,
            #     user_id,
            #     user_from,
            #     available_datasets,
            #     query,
            #     model_instance,
            #     model_config,
            #     planning_strategy,
            #     message_id,
            #     metadata_filter_document_ids,
            #     metadata_condition,
            # )
        elif retrieve_config.retrieve_strategy == DatasetRetrieveConfigEntity.RetrieveStrategy.MULTIPLE:
            all_documents = self.multiple_retrieve(
                app_id,
                user_id,
                user_from,
                available_datasets,
                query,
                retrieve_config.top_k or 0,
                retrieve_config.score_threshold or 0,
                retrieve_config.rerank_mode or "reranking_model",
                retrieve_config.reranking_model,
                retrieve_config.weights,
                retrieve_config.reranking_enabled or True,
            )

        ekb_documents = [item for item in all_documents if item.provider == "ekb"]
        document_context_list = []
        retrieval_resource_list = []
        # deal with ekb documents
        if ekb_documents:
            records = RetrievalService.format_retrieval_documents(ekb_documents)
            if records:
                for record in records:
                    segment = record.segment
                    if segment.answer:
                        document_context_list.append(
                            DocumentContext(
                                content=f"question:{segment.get_sign_content()} answer:{segment.answer}",
                                score=record.score,
                            )
                        )
                    else:
                        document_context_list.append(
                            DocumentContext(
                                content=segment.get_sign_content(),
                                score=record.score,
                            )
                        )
                # if show_retrieve_source:
                #     for record in records:
                #         segment = record.segment
                #         dataset = Dataset.query.filter_by(id=segment.dataset_id).first()
                #         document = DatasetDocument.query.filter(
                #             DatasetDocument.id == segment.document_id,
                #             DatasetDocument.enabled == True,
                #             DatasetDocument.archived == False,
                #         ).first()
                #         if dataset and document:
                #             source = {
                #                 "dataset_id": dataset.id,
                #                 "dataset_name": dataset.name,
                #                 "document_id": document.id,
                #                 "document_name": document.name,
                #                 "data_source_type": document.data_source_type,
                #                 "segment_id": segment.id,
                #                 "retriever_from": invoke_from.to_source(),
                #                 "score": record.score or 0.0,
                #                 "doc_metadata": document.doc_metadata,
                #             }
                #
                #             if invoke_from.to_source() == "dev":
                #                 source["hit_count"] = segment.hit_count
                #                 source["word_count"] = segment.word_count
                #                 source["segment_position"] = segment.position
                #                 source["index_node_hash"] = segment.index_node_hash
                #             if segment.answer:
                #                 source["content"] = f"question:{segment.content} \nanswer:{segment.answer}"
                #             else:
                #                 source["content"] = segment.content
                #             retrieval_resource_list.append(source)
        # if hit_callback and retrieval_resource_list:
        #     retrieval_resource_list = sorted(retrieval_resource_list, key=lambda x: x.get("score") or 0.0, reverse=True)
        #     for position, item in enumerate(retrieval_resource_list, start=1):
        #         item["position"] = position
        #     hit_callback.return_retriever_resource_info(retrieval_resource_list)
        if document_context_list:
            document_context_list = sorted(document_context_list, key=lambda x: x.score or 0.0, reverse=True)
            return str("\n".join([document_context.content for document_context in document_context_list]))
        return ""

    def multiple_retrieve(
            self,
            app_id: str,
            user_id: str,
            user_from: str,
            available_datasets: list,
            query: str,
            top_k: int,
            score_threshold: float,
            reranking_mode: str,
            reranking_model: Optional[dict] = None,
            weights: Optional[dict[str, Any]] = None,
            reranking_enable: bool = True,
    ):
        if not available_datasets:
            return []
        threads = []
        all_documents: list[Document] = []
        dataset_ids = [dataset.id for dataset in available_datasets]
        embedding_model_check = all(
            item.embedding_mode_id == available_datasets[0].embedding_mode_id for item in available_datasets
        )
        if (
            reranking_enable
            and reranking_mode == "weighted_score"
            and (not embedding_model_check)
        ):
            raise ValueError(
                "The configured knowledge base list have different embedding model, please set embedding model."
            )
        embedding_model = Model.objects.filter(id=available_datasets[0].embedding_mode_id).first()
        if reranking_enable and reranking_mode == RerankMode.WEIGHTED_SCORE:
            if weights is not None:
                weights["vector_setting"]["embedding_provider_name"] = embedding_model.provider
                weights["vector_setting"]["embedding_model_name"] = embedding_model.model_name

        for dataset in available_datasets:
            retrieval_thread = threading.Thread(
                target=self._retriever,
                kwargs={
                    "dataset_id": dataset.id,
                    "query": query,
                    "top_k": top_k,
                    "all_documents": all_documents,
                },
            )
            threads.append(retrieval_thread)
            retrieval_thread.start()
        for thread in threads:
            thread.join()

        if reranking_enable:
            # do rerank for searched documents
            data_post_processor = DataPostProcessor(user_id, reranking_mode, reranking_model, weights, False)

            all_documents = data_post_processor.invoke(
                query=query, documents=all_documents, score_threshold=score_threshold, top_n=top_k
            )
        else:
            all_documents = self.calculate_vector_score(all_documents, top_k, score_threshold)

        self._on_query(query, dataset_ids, app_id, user_from, user_id)

        if all_documents:
            self._on_retrieval_end(all_documents)

        return all_documents

    def _retriever(
        self,
        dataset_id: str,
        query: str,
        top_k: int,
        all_documents: list,
        document_ids_filter: Optional[list[str]] = None,
    ):
        dataset = Dataset.objects.filter(id = dataset_id).first()

        if not dataset:
            return []
        # get retrieval model , if the model is not setting , using default
        retrieval_model = dataset.retrieval_model or default_retrieval_model

        if top_k > 0:
            # retrieval source
            documents = RetrievalService.retrieve(
                retrieval_method=retrieval_model["search_method"],
                dataset_id=str(dataset.id),
                query=query,
                top_k=retrieval_model.get("top_k") or 2,
                score_threshold=retrieval_model.get("score_threshold", 0.0)
                if retrieval_model["score_threshold_enabled"]
                else 0.0,
                reranking_model=retrieval_model.get("reranking_model", None)
                if retrieval_model["reranking_enable"]
                else None,
                reranking_mode=retrieval_model.get("reranking_mode") or "reranking_model",
                weights=retrieval_model.get("weights", None),
                document_ids_filter=document_ids_filter,
            )

            all_documents.extend(documents)

    def calculate_vector_score(
        self, all_documents: list[Document], top_k: int, score_threshold: float
    ) -> list[Document]:
        filter_documents = []
        for document in all_documents:
            if score_threshold is None or (document.metadata and document.metadata.get("score", 0) >= score_threshold):
                filter_documents.append(document)

        if not filter_documents:
            return []
        filter_documents = sorted(
            filter_documents, key=lambda x: x.metadata.get("score", 0) if x.metadata else 0, reverse=True
        )
        return filter_documents[:top_k] if top_k else filter_documents

    def _on_query(self, query: str, dataset_ids: list[str], app_id: str, user_from: str, user_id: str) -> None:
        """
        Handle query.
        """
        if not query:
            return
        for dataset_id in dataset_ids:
            dataset_query = DatasetQuery(
                dataset_id=dataset_id,
                content=query,
                source="app",
                source_app_id=app_id,
                user_id=user_id,
                user_from=user_from,
            )
            dataset_query.save()

    def _on_retrieval_end(
        self, documents: list[Document]
    ) -> None:
        """Handle retrieval end."""
        ekb_documents = [document for document in documents if document.provider == "ekb"]
        for document in ekb_documents:
            if document.metadata is not None:
                dataset_document = DatasetDocument.objects.filter(id=document.metadata["document_id"]).first()
                if dataset_document:
                    if dataset_document.doc_form == IndexType.PARENT_CHILD_INDEX:
                        pass
                        # TODO
                        # child_chunk = ChildChunk.query.filter(
                        #     ChildChunk.index_node_id == document.metadata["doc_id"],
                        #     ChildChunk.dataset_id == dataset_document.dataset_id,
                        #     ChildChunk.document_id == dataset_document.id,
                        # ).first()
                        # if child_chunk:
                        #     segment = DocumentSegment.query.filter(DocumentSegment.id == child_chunk.segment_id).update(
                        #         {DocumentSegment.hit_count: DocumentSegment.hit_count + 1}, synchronize_session=False
                        #     )
                        #     db.session.commit()
                    else:
                        query = Paragraph.objects.filter(index_node_id=document.metadata["doc_id"])

                        # if 'dataset_id' in document.metadata:
                        if "dataset_id" in document.metadata:
                            query = query.filter(dataset_id=document.metadata["dataset_id"])

                        # add hit count to document segment
                        query.update(hit_num=F('hit_num') + 1)

        # TODO get tracing instance
        # trace_manager: TraceQueueManager | None = (
        #     self.application_generate_entity.trace_manager if self.application_generate_entity else None
        # )
        # if trace_manager:
        #     trace_manager.add_trace_task(
        #         TraceTask(
        #             TraceTaskName.DATASET_RETRIEVAL_TRACE, message_id=message_id, documents=documents, timer=timer
        #         )
        #     )