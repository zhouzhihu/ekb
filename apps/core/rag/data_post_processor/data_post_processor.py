# -*- coding: utf-8 -*-
"""
    @project: ekb
    @Author：13560107927
    @file： data_post_processor.py
    @date：2025/4/10 星期四 8:39 
    @desc:
"""
from typing import Optional

from core.model_manager import ModelManager, ModelInstance
from core.models_provider.entities.model_entities import ModelType
from core.rag.data_post_processor.reorder import ReorderRunner
from core.rag.models.document import Document
from core.rag.rerank.entity.weight import VectorSetting, Weights, KeywordSetting
from core.rag.rerank.rerank_base import BaseRerankRunner
from core.rag.rerank.rerank_factory import RerankRunnerFactory
from core.rag.rerank.rerank_type import RerankMode


class DataPostProcessor:
    def __init__(
            self,
            user_id: str,
            reranking_mode: str,
            reranking_model: Optional[dict] = None,
            weights: Optional[dict] = None,
            reorder_enabled: bool = False,
    ):
        self.model_manager = ModelManager()
        self.rerank_runner = self._get_rerank_runner(reranking_mode, user_id, reranking_model, weights)
        self.reorder_runner = self._get_reorder_runner(reorder_enabled)

    def invoke(
        self,
        query: str,
        documents: list[Document],
        score_threshold: Optional[float] = None,
        top_n: Optional[int] = None,
        user: Optional[str] = None,
    ) -> list[Document]:
        if self.rerank_runner:
            documents = self.rerank_runner.run(query, documents, score_threshold, top_n, user)

        if self.reorder_runner:
            documents = self.reorder_runner.run(documents)

        return documents

    def _get_rerank_runner(
        self,
        reranking_mode: str,
        user_id: str,
        reranking_model: Optional[dict] = None,
        weights: Optional[dict] = None,
    ) -> Optional[BaseRerankRunner]:
        if reranking_mode == RerankMode.WEIGHTED_SCORE.value and weights:
            runner = RerankRunnerFactory.create_rerank_runner(
                runner_type=reranking_mode,
                user_id=user_id,
                weights=Weights(
                    vector_setting=VectorSetting(
                        vector_weight=weights["vector_setting"]["vector_weight"],
                        embedding_provider_name=weights["vector_setting"]["embedding_provider_name"],
                        embedding_model_name=weights["vector_setting"]["embedding_model_name"],
                    ),
                    keyword_setting=KeywordSetting(
                        keyword_weight=weights["keyword_setting"]["keyword_weight"],
                    ),
                ),
            )
            return runner
        elif reranking_mode == RerankMode.RERANKING_MODEL.value:
            rerank_model_instance = self._get_rerank_model_instance(user_id, reranking_model)
            if rerank_model_instance is None:
                return None
            runner = RerankRunnerFactory.create_rerank_runner(
                runner_type=reranking_mode, rerank_model_instance=rerank_model_instance
            )
            return runner
        return None

    def _get_reorder_runner(self, reorder_enabled) -> Optional[ReorderRunner]:
        if reorder_enabled:
            return ReorderRunner()
        return None

    def _get_rerank_model_instance(self, user_id: str, reranking_model: Optional[dict]) -> ModelInstance | None:
        if reranking_model:
            reranking_provider_name = reranking_model.get("reranking_provider_name")
            reranking_model_name = reranking_model.get("reranking_model_name")
            if not reranking_provider_name or not reranking_model_name:
                return None
            rerank_model_instance = self.model_manager.get_model_instance(
                user_id=user_id,
                provider=reranking_provider_name,
                model_type=ModelType.RERANKER.name,
                model_name=reranking_model_name,
            )
            return rerank_model_instance
        return None