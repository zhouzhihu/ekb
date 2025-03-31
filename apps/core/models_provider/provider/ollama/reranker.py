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
from langchain_core.callbacks import Callbacks
from langchain_core.documents import Document
from sklearn.metrics.pairwise import cosine_similarity
from pydantic import BaseModel, Field

from core.models_provider.model_manager import ModelInstance


class OllamaRerankerModel(ModelInstance, OllamaEmbeddings, BaseModel):
    top_n: Optional[int] = Field(3, description="Number of top documents to return")

    @staticmethod
    def create(model_name, model_credential: Dict[str, Any], **kwargs):
        return OllamaRerankerModel(
            model=model_name,
            base_url=model_credential.get('api_base'),
            **kwargs
        )

    def compress_documents(self, documents: Sequence[Document], query: str, callbacks: Optional[Callbacks] = None) -> \
            Sequence[Document]:
        """Rank documents based on their similarity to the query.

              Args:
                  query: The query text.
                  documents: The list of document texts to rank.

              Returns:
                  List of documents sorted by relevance to the query.
              """
        # 获取查询和文档的嵌入
        query_embedding = self.embed_query(query)
        documents = [doc.page_content for doc in documents]
        document_embeddings = self.embed_documents(documents)
        # 计算相似度
        similarities = cosine_similarity([query_embedding], document_embeddings)[0]
        ranked_docs = [(doc,_) for _, doc in sorted(zip(similarities, documents), reverse=True)][:self.top_n]
        return [
            Document(
                page_content=doc,  # 第一个值是文档内容
                metadata={'relevance_score': score}  # 第二个值是相似度分数
            )
            for doc, score in ranked_docs
        ]