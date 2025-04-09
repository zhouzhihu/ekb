# -*- coding: utf-8 -*-
"""
    @project: ekb
    @Author：13560107927
    @file： dataset_docstore.py
    @date：2025/4/8 星期二 10:32 
    @desc:
"""
from collections.abc import Sequence
from typing import Optional

from django.db.models import Max, QuerySet

from core.model_manager import ModelManager
from core.models_provider.entities.model_entities import ModelType
from core.rag.models.document import Document
from dataset.models.data_set import Dataset, Paragraph
from setting.models.model import Model


class DatasetDocumentStore:
    def __init__(
        self,
        dataset: Dataset,
        user_id: str,
        document_id: Optional[str] = None,
    ):
        self._dataset = dataset
        self._user_id = user_id
        self._document_id = document_id
        self.model_manager = ModelManager()

    def add_documents(self, docs: Sequence[Document], allow_update: bool = True, save_child: bool = False) -> None:
        # get embedding model instance
        embedding_model_instance = None
        if self._dataset.embedding_mode_id:
            model = Model.objects.filter(id=self._dataset.embedding_mode_id).first()
            if model:
                embedding_model_instance = self.model_manager.get_model_instance(
                    user_id=str(self._dataset.user_id),
                    provider=model.provider,
                    model_type=ModelType.EMBEDDING.name,
                    model_name=model.model_name,
                )
        if not embedding_model_instance:
            embedding_model_instance = self.model_manager.get_model_instance(
                user_id=str(self._dataset.user_id),
                model_type=ModelType.EMBEDDING.name,
            )

        if embedding_model_instance:
            page_content_list = [doc.page_content for doc in docs]
            tokens_list = embedding_model_instance.get_text_embedding_num_tokens(page_content_list)
        else:
            tokens_list = [0] * len(docs)
        # get max position
        max_position = Paragraph.objects.aggregate(max_position=Max('position'))['max_position']
        if max_position is None:
            max_position = 0
        for doc, tokens in zip(docs, tokens_list):
            if not isinstance(doc, Document):
                raise ValueError("doc must be a Document")

            if doc.metadata is None:
                raise ValueError("doc.metadata must be a dict")

            segment_document = self.get_document_segment(doc_id=doc.metadata["doc_id"])

            # NOTE: doc could already exist in the store, but we overwrite it
            if not allow_update and segment_document:
                raise ValueError(
                    f"doc_id {doc.metadata['doc_id']} already exists. Set allow_update to True to overwrite."
                )

            if not segment_document:
                max_position += 1

                segment_document = Paragraph(
                    document_id=self._document_id,
                    dataset_id=self._dataset.id,
                    position=max_position,
                    content=doc.page_content,
                    word_count=len(doc.page_content),
                    tokens=tokens,
                    index_node_id=doc.metadata["doc_id"],
                    index_node_hash=doc.metadata["doc_hash"],
                )
                if doc.metadata.get("answer"):
                    segment_document.answer = doc.metadata.pop("answer", "")
                segment_document.save()
                # TODO 保存文档子片段
                # if save_child:
                #     if doc.children:
                #         for postion, child in enumerate(doc.children, start=1):
                #             child_segment = ChildChunk(
                #                 tenant_id=self._dataset.tenant_id,
                #                 dataset_id=self._dataset.id,
                #                 document_id=self._document_id,
                #                 segment_id=segment_document.id,
                #                 position=postion,
                #                 index_node_id=child.metadata.get("doc_id"),
                #                 index_node_hash=child.metadata.get("doc_hash"),
                #                 content=child.page_content,
                #                 word_count=len(child.page_content),
                #                 type="automatic",
                #                 created_by=self._user_id,
                #             )
                #             db.session.add(child_segment)
            else:
                segment_document.content = doc.page_content
                if doc.metadata.get("answer"):
                    segment_document.answer = doc.metadata.pop("answer", "")
                segment_document.index_node_hash = doc.metadata.get("doc_hash")
                segment_document.word_count = len(doc.page_content)
                segment_document.tokens = tokens
                segment_document.save()
                # TODO 保存文档子片段
                # if save_child and doc.children:
                #     # delete the existing child chunks
                #     db.session.query(ChildChunk).filter(
                #         ChildChunk.tenant_id == self._dataset.tenant_id,
                #         ChildChunk.dataset_id == self._dataset.id,
                #         ChildChunk.document_id == self._document_id,
                #         ChildChunk.segment_id == segment_document.id,
                #     ).delete()
                #     # add new child chunks
                #     for position, child in enumerate(doc.children, start=1):
                #         child_segment = ChildChunk(
                #             tenant_id=self._dataset.tenant_id,
                #             dataset_id=self._dataset.id,
                #             document_id=self._document_id,
                #             segment_id=segment_document.id,
                #             position=position,
                #             index_node_id=child.metadata.get("doc_id"),
                #             index_node_hash=child.metadata.get("doc_hash"),
                #             content=child.page_content,
                #             word_count=len(child.page_content),
                #             type="automatic",
                #             created_by=self._user_id,
                #         )
                #         db.session.add(child_segment)

    def get_document_segment(self, doc_id: str) -> Optional[Paragraph]:
        document_segment = (
            QuerySet(Paragraph).filter(dataset_id=self._dataset.id, index_node_id=doc_id).first()
        )

        return document_segment