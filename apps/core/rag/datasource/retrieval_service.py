# -*- coding: utf-8 -*-
"""
    @project: ekb
    @Author：13560107927
    @file： retrieval_service.py
    @date：2025/4/9 星期三 18:19 
    @desc:
"""
import concurrent.futures
import logging
from concurrent.futures import ThreadPoolExecutor
from typing import Optional

from django.db.models import QuerySet

from configs import ekb_config
from core.rag.data_post_processor.data_post_processor import DataPostProcessor
from core.rag.datasource.keyword.keyword_factory import Keyword
from core.rag.datasource.vdb.vector_factory import Vector
from core.rag.models.document import Document
from core.rag.rerank.rerank_type import RerankMode
from core.rag.retrieval.retrieval_methods import RetrievalMethod
from dataset.models.data_set import Dataset


logger = logging.getLogger(__name__)

class RetrievalService:

    @classmethod
    def retrieve(
        cls,
        retrieval_method: str,
        dataset_id: str,
        query: str,
        top_k: int,
        score_threshold: Optional[float] = 0.0,
        reranking_model: Optional[dict] = None,
        reranking_mode: str = "reranking_model",
        weights: Optional[dict] = None,
        document_ids_filter: Optional[list[str]] = None,
    ):
        if not query:
            return []
        dataset = cls._get_dataset(dataset_id)
        if not dataset:
            return []

        all_documents: list[Document] = []
        exceptions: list[str] = []

        # Optimize multithreading with thread pools
        with ThreadPoolExecutor(max_workers=ekb_config.RETRIEVAL_SERVICE_EXECUTORS) as executor:  # type: ignore
            futures = []
            if retrieval_method == "keyword_search":
                futures.append(
                    executor.submit(
                        cls.keyword_search,
                        dataset_id=dataset_id,
                        query=query,
                        top_k=top_k,
                        all_documents=all_documents,
                        exceptions=exceptions,
                        document_ids_filter=document_ids_filter,
                    )
                )
            if RetrievalMethod.is_support_semantic_search(retrieval_method):
                futures.append(
                    executor.submit(
                        cls.embedding_search,
                        dataset_id=dataset_id,
                        query=query,
                        top_k=top_k,
                        score_threshold=score_threshold,
                        reranking_model=reranking_model,
                        all_documents=all_documents,
                        retrieval_method=retrieval_method,
                        exceptions=exceptions,
                        document_ids_filter=document_ids_filter,
                    )
                )
            if RetrievalMethod.is_support_fulltext_search(retrieval_method):
                futures.append(
                    executor.submit(
                        cls.full_text_index_search,
                        dataset_id=dataset_id,
                        query=query,
                        top_k=top_k,
                        score_threshold=score_threshold,
                        reranking_model=reranking_model,
                        all_documents=all_documents,
                        retrieval_method=retrieval_method,
                        exceptions=exceptions,
                        document_ids_filter=document_ids_filter,
                    )
                )
            concurrent.futures.wait(futures, timeout=30, return_when=concurrent.futures.ALL_COMPLETED)

        if exceptions:
            raise ValueError(";\n".join(exceptions))

        if retrieval_method == RetrievalMethod.HYBRID_SEARCH.value:
            data_post_processor = DataPostProcessor(
                str(dataset.user_id), reranking_mode, reranking_model, weights, False
            )
            all_documents = data_post_processor.invoke(
                query=query,
                documents=all_documents,
                score_threshold=score_threshold,
                top_n=top_k,
            )

        return all_documents

    @classmethod
    def keyword_search(
            cls,
            dataset_id: str,
            query: str,
            top_k: int,
            all_documents: list,
            exceptions: list,
            document_ids_filter: Optional[list[str]] = None,
    ):
        try:
            dataset = cls._get_dataset(dataset_id)
            if not dataset:
                raise ValueError("dataset not found")

            keyword = Keyword(dataset=dataset)

            documents = keyword.search(
                cls.escape_query_for_search(query), top_k=top_k, document_ids_filter=document_ids_filter
            )
            logger.info("------------keyword_search----------")
            for doc in documents:
                logger.info(doc)
            all_documents.extend(documents)
        except Exception as e:
            exceptions.append(str(e))

    @classmethod
    def embedding_search(
            cls,
            dataset_id: str,
            query: str,
            top_k: int,
            score_threshold: Optional[float],
            reranking_model: Optional[dict],
            all_documents: list,
            retrieval_method: str,
            exceptions: list,
            document_ids_filter: Optional[list[str]] = None,
    ):
            try:
                dataset = cls._get_dataset(dataset_id)
                if not dataset:
                    raise ValueError("dataset not found")

                vector = Vector(dataset=dataset)
                documents = vector.search_by_vector(
                    query,
                    search_type="similarity_score_threshold",
                    top_k=top_k,
                    score_threshold=score_threshold,
                    filter={"group_id": [dataset.id]},
                    document_ids_filter=document_ids_filter,
                )
                logger.info("------------embedding_search----------")
                for doc in documents:
                    logger.info(doc)
                if documents:
                    if (
                        reranking_model
                        and reranking_model.get("reranking_model_name")
                        and reranking_model.get("reranking_provider_name")
                        and retrieval_method == RetrievalMethod.SEMANTIC_SEARCH.value
                    ):
                        data_post_processor = DataPostProcessor(
                            str(dataset.user_id), str(RerankMode.RERANKING_MODEL.value), reranking_model, None, False
                        )
                        all_documents.extend(
                            data_post_processor.invoke(
                                query=query,
                                documents=documents,
                                score_threshold=score_threshold,
                                top_n=len(documents),
                            )
                        )
                    else:
                        all_documents.extend(documents)
            except Exception as e:
                exceptions.append(str(e))
                raise e

    @classmethod
    def full_text_index_search(
            cls,
            dataset_id: str,
            query: str,
            top_k: int,
            score_threshold: Optional[float],
            reranking_model: Optional[dict],
            all_documents: list,
            retrieval_method: str,
            exceptions: list,
            document_ids_filter: Optional[list[str]] = None,
    ):
        try:
            dataset = cls._get_dataset(dataset_id)
            if not dataset:
                raise ValueError("dataset not found")

            vector_processor = Vector(dataset=dataset)

            documents = vector_processor.search_by_full_text(
                cls.escape_query_for_search(query), top_k=top_k, document_ids_filter=document_ids_filter
            )
            logger.info("------------full_text_index_search----------")
            for doc in documents:
                logger.info(doc)
            if documents:
                if (
                        reranking_model
                        and reranking_model.get("reranking_model_name")
                        and reranking_model.get("reranking_provider_name")
                        and retrieval_method == RetrievalMethod.FULL_TEXT_SEARCH.value
                ):
                    data_post_processor = DataPostProcessor(
                        str(dataset.user_id), str(RerankMode.RERANKING_MODEL.value), reranking_model, None, False
                    )
                    all_documents.extend(
                        data_post_processor.invoke(
                            query=query,
                            documents=documents,
                            score_threshold=score_threshold,
                            top_n=len(documents),
                        )
                    )
                else:
                    all_documents.extend(documents)
        except Exception as e:
            exceptions.append(str(e))

    @classmethod
    def _get_dataset(cls, dataset_id: str) -> Optional[Dataset]:
        return QuerySet(Dataset).filter(id=dataset_id).first()

    @staticmethod
    def escape_query_for_search(query: str) -> str:
        return query.replace('"', '\\"')