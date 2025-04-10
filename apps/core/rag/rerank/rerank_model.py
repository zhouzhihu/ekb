# -*- coding: utf-8 -*-
"""
    @project: ekb
    @Author：13560107927
    @file： rerank_model.py
    @date：2025/4/10 星期四 9:30 
    @desc:
"""
import logging
from typing import Optional, Sequence

from core.model_manager import ModelInstance
from core.rag.models.document import Document
from langchain_core.documents import Document as LangchainDocument
from core.rag.rerank.rerank_base import BaseRerankRunner

logger = logging.getLogger(__name__)

class RerankModelRunner(BaseRerankRunner):

    def __init__(self, rerank_model_instance: ModelInstance) -> None:
        self.rerank_model_instance = rerank_model_instance

    def run(
            self,
            query: str,
            documents: list[Document],
            score_threshold: Optional[float] = None,
            top_n: Optional[int] = None,
            user: Optional[str] = None,
    ) -> list[Document]:
        """
        Run rerank model
        :param query: search query
        :param documents: documents for reranking
        :param score_threshold: score threshold
        :param top_n: top n
        :param user: unique user id if needed
        :return:
        """
        docs = []
        doc_ids = set()
        unique_documents = []
        for document in documents:
            if document.metadata is not None and document.metadata["doc_id"] not in doc_ids:
                doc_ids.add(document.metadata["doc_id"])
                docs.append(document.page_content)
                unique_documents.append(document)

        documents = unique_documents
        logger.info("------需要重排的文档----------")
        for doc in documents:
            logger.info(f"doc: {doc}")
        rerank_result = self.rerank_model_instance.invoke_rerank(
            query=query, docs=docs, score_threshold=score_threshold, top_n=top_n
        )
        logger.info("------重排后的文档----------")
        for doc_result in rerank_result:
            logger.info(f"doc_result: {doc_result.page_content}")
            logger.info(f"score: {doc_result.metadata.get('relevance_score')}")

        return reset_result_list(rerank_result, documents)

def reset_result_list(result_list: Sequence[LangchainDocument], document_list: list[Document]):
    r = []
    document_list = document_list.copy()
    for result in result_list:
        filter_result_list = [document for document in document_list if
                              document.page_content == result.page_content]
        if len(filter_result_list) > 0:
            item = filter_result_list[0]
            document_list.remove(item)
            r.append(Document(page_content=item.page_content,
                              metadata={**item.metadata,
                                        'score': result.metadata.get('relevance_score')}))
        else:
            r.append(result)
    return r

