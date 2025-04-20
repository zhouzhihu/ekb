# -*- coding: utf-8 -*-
"""
    @project: ekb
    @Author：13560107927
    @file： add_document_to_index_task.py
    @date：2025/4/19 星期六 13:29 
    @desc:
"""
import datetime
import logging
import time

import click
from celery import shared_task  # type: ignore

from core.rag.index_processor.constant.index_type import IndexType
from core.rag.index_processor.index_processor_factory import IndexProcessorFactory
from core.rag.models.document import Document, ChildDocument
from dataset.models.data_set import Document as DatasetDocument, Paragraph


@shared_task(queue="ekb")
def add_document_to_index_task(dataset_document_id: str):

    """
    Async Add document to index
    :param dataset_document_id:

    Usage: add_document_to_index_task.delay(dataset_document_id)
    """
    logging.info(click.style("Start add document to index: {}".format(dataset_document_id), fg="green"))
    start_at = time.perf_counter()

    dataset_document = DatasetDocument.objects.filter(id=dataset_document_id).first()
    if not dataset_document:
        logging.info(click.style("Document not found: {}".format(dataset_document_id), fg="red"))
        return

    if dataset_document.indexing_status != "completed":
        return

    try:
        dataset = dataset_document.dataset
        if not dataset:
            raise Exception(f"Document {dataset_document.id} dataset {dataset_document.dataset_id} doesn't exist.")

        segments = (
            Paragraph.objects
            .filter(
                document_id=dataset_document.id,
                is_active=False,
                status="completed",
            )
            .order_by("position")
            .all()
        )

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

        index_type = dataset.doc_form
        index_processor = IndexProcessorFactory(index_type).init_index_processor()
        index_processor.load(dataset, documents)

        # delete auto disable log
        # db.session.query(DatasetAutoDisableLog).filter(
        #     DatasetAutoDisableLog.document_id == dataset_document.id
        # ).delete()

        # update segment to enable
        Paragraph.objects.filter(document_id=dataset_document.id).update(
            **{
                "is_active": True,
                "disabled_at": None,
                "disabled_user_id": None,
                "update_time": datetime.datetime.now(datetime.UTC).replace(tzinfo=None),
            }
        )

        end_at = time.perf_counter()
        logging.info(
            click.style(
                "Document added to index: {} latency: {}".format(dataset_document.id, end_at - start_at), fg="green"
            )
        )
    except Exception as e:
        logging.exception("add document to index failed")
        dataset_document.is_active = False
        dataset_document.disabled_at = datetime.datetime.now(datetime.UTC).replace(tzinfo=None)
        dataset_document.status = "error"
        dataset_document.error = str(e)
        dataset_document.save()