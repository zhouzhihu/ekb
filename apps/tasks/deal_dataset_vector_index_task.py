# -*- coding: utf-8 -*-
"""
    @project: ekb
    @Author：13560107927
    @file： deal_dataset_vector_index_task.py
    @date：2025/4/19 星期六 17:00 
    @desc:
"""
import logging
import time

import click
from celery import shared_task  # type: ignore

from core.rag.index_processor.constant.index_type import IndexType
from core.rag.index_processor.index_processor_factory import IndexProcessorFactory
from core.rag.models.document import Document, ChildDocument
from dataset.models.data_set import Document as DatasetDocument, Dataset, Paragraph


@shared_task(queue="dataset")
def deal_dataset_vector_index_task(dataset_id: str, action: str):
    """
    Async deal dataset from index
    :param dataset_id: dataset_id
    :param action: action
    Usage: deal_dataset_vector_index_task.delay(dataset_id, action)
    """
    logging.info(click.style("Start deal dataset vector index: {}".format(dataset_id), fg="green"))
    start_at = time.perf_counter()

    try:
        dataset = Dataset.objects.filter(id=dataset_id).first()

        if not dataset:
            raise Exception("Dataset not found")
        index_type = dataset.doc_form or IndexType.PARAGRAPH_INDEX
        index_processor = IndexProcessorFactory(index_type).init_index_processor()
        if action == "remove":
            index_processor.clean(dataset, None, with_keywords=False)
        elif action == "add":
            dataset_documents = (
                DatasetDocument.objects
                .filter(
                    dataset_id=dataset_id,
                    indexing_status="completed",
                    is_active=True,
                )
                .all()
            )

            if dataset_documents:
                dataset_documents_ids = [doc.id for doc in dataset_documents]
                DatasetDocument.objects.filter(id__in=dataset_documents_ids).update(
                    **{"indexing_status": "indexing"}, synchronize_session=False
                )

                for dataset_document in dataset_documents:
                    try:
                        # add from vector index
                        segments = (
                            Paragraph.objects
                            .filter(document_id=dataset_document.id, is_active=True)
                            .order_by("position")
                            .all()
                        )
                        if segments:
                            documents = []
                            for segment in segments:
                                document = Document(
                                    page_content=segment.content,
                                    metadata={
                                        "doc_id": segment.index_node_id,
                                        "doc_hash": segment.index_node_hash,
                                        "document_id": segment.document_id,
                                        "dataset_id": segment.dataset_id,
                                    },
                                )

                                documents.append(document)
                            # save vector index
                            index_processor.load(dataset, documents, with_keywords=False)
                        DatasetDocument.objects.filter(id=dataset_document.id).update(
                            **{"indexing_status": "completed"}, synchronize_session=False
                        )
                    except Exception as e:
                        DatasetDocument.objects.filter(id=dataset_document.id).update(
                            **{"indexing_status": "error", "error": str(e)}, synchronize_session=False
                        )
        elif action == "update":
            dataset_documents = (
                DatasetDocument.objects
                .filter(
                    dataset_id=dataset_id,
                    indexing_status="completed",
                    is_active=True,
                )
                .all()
            )
            # add new index
            if dataset_documents:
                # update document status
                dataset_documents_ids = [doc.id for doc in dataset_documents]
                DatasetDocument.objects.filter(id__in=dataset_documents_ids).update(
                    **{"indexing_status": "indexing"}, synchronize_session=False
                )

                # clean index
                index_processor.clean(dataset, None, with_keywords=False, delete_child_chunks=False)

                for dataset_document in dataset_documents:
                    # update from vector index
                    try:
                        segments = (
                            Paragraph.objects
                            .filter(document_id=dataset_document.id, is_active=True)
                            .order_by("position")
                            .all()
                        )
                        if segments:
                            documents = []
                            for segment in segments:
                                document = Document(
                                    page_content=segment.content,
                                    metadata={
                                        "doc_id": segment.index_node_id,
                                        "doc_hash": segment.index_node_hash,
                                        "document_id": segment.document_id,
                                        "dataset_id": segment.dataset_id,
                                    },
                                )
                                if dataset_document.doc_form == IndexType.PARENT_CHILD_INDEX:
                                    child_chunks = segment.get_child_chunks()
                                    if child_chunks:
                                        child_documents = []
                                        for child_chunk in child_chunks:
                                            child_document = ChildDocument(
                                                page_content=child_chunk.content,
                                                metadata={
                                                    "doc_id": child_chunk.index_node_id,
                                                    "doc_hash": child_chunk.index_node_hash,
                                                    "document_id": segment.document_id,
                                                    "dataset_id": segment.dataset_id,
                                                },
                                            )
                                            child_documents.append(child_document)
                                        document.children = child_documents
                                documents.append(document)
                            # save vector index
                            index_processor.load(dataset, documents, with_keywords=False)
                        DatasetDocument.objects.filter(id=dataset_document.id).update(
                            **{"indexing_status": "completed"}, synchronize_session=False
                        )
                    except Exception as e:
                        DatasetDocument.objects.filter(id=dataset_document.id).update(
                            **{"indexing_status": "error", "error": str(e)}, synchronize_session=False
                        )
            else:
                # clean collection
                index_processor.clean(dataset, None, with_keywords=False, delete_child_chunks=False)

        end_at = time.perf_counter()
        logging.info(
            click.style("Deal dataset vector index: {} latency: {}".format(dataset_id, end_at - start_at), fg="green")
        )
    except Exception:
        logging.exception("Deal dataset vector index failed")