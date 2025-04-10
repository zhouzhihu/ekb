# -*- coding: utf-8 -*-
"""
    @project: ekb
    @Author：13560107927
    @file： reranker.py
    @date：2025/3/30 星期日 15:01 
    @desc:
"""
from typing import Sequence, Optional, Any, Dict

from langchain_community.embeddings import OllamaEmbeddings
from langchain_core.documents import Document
from sklearn.metrics.pairwise import cosine_similarity

from core.models_provider.__base.rerank_model import RerankModel


class OllamaRerankerModel(OllamaEmbeddings, RerankModel):

    @staticmethod
    def create(model_name, model_credential: Dict[str, Any], **kwargs):
        return OllamaRerankerModel(
            model=model_name,
            base_url=model_credential.get('api_base'),
            **kwargs
        )

    def invoke(
            self,
            query: str,
            docs: list[str],
            score_threshold: Optional[float] = None,
            top_n: Optional[int] = None,
    ) -> Sequence[Document]:
        # 获取查询和文档的嵌入
        query_embedding = self.embed_query(query)
        document_embeddings = self.embed_documents(docs)
        # 计算相似度
        similarities = cosine_similarity([query_embedding], document_embeddings)[0]
        ranked_docs = [(doc,_) for _, doc in sorted(zip(similarities, docs), reverse=True)][:top_n]
        return [
            Document(
                page_content=doc,  # 第一个值是文档内容
                metadata={'relevance_score': score}  # 第二个值是相似度分数
            )
            for doc, score in ranked_docs
        ]