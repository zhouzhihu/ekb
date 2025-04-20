# -*- coding: utf-8 -*-
"""
    @project: ekb
    @Author：13560107927
    @file： retry_document_indexing_task.py
    @date：2025/4/19 星期六 18:01 
    @desc:
"""
import datetime
import logging
import time

import click
from celery import shared_task  # type: ignore

from core.indexing_runner import IndexingRunner
from core.rag.index_processor.index_processor_factory import IndexProcessorFactory
from dataset.models.data_set import Document, Dataset, Paragraph


@shared_task(queue="dataset")
def retry_document_indexing_task(dataset_id: str, document_ids: list[str]):
    """
    Async process document
    :param dataset_id:
    :param document_ids:

    Usage: retry_document_indexing_task.delay(dataset_id, document_ids)
    """
    documents: list[Document] = []
    start_at = time.perf_counter()

    dataset = Dataset.objects.filter(id=dataset_id).first()
    if not dataset:
        logging.info(click.style("Dataset not found: {}".format(dataset_id), fg="red"))
        return

    for document_id in document_ids:
        logging.info(click.style("Start retry document: {}".format(document_id), fg="green"))
        document = (
            Document.objects.filter(id=document_id, dataset_id=dataset_id).first()
        )
        if not document:
            logging.info(click.style("Document not found: {}".format(document_id), fg="yellow"))
            return
        try:
            # clean old data
            index_processor = IndexProcessorFactory(document.doc_form).init_index_processor()

            segments = Paragraph.objects.filter(document_id=document_id).all()
            if segments:
                index_node_ids = [segment.index_node_id for segment in segments]
                # delete from vector index
                index_processor.clean(dataset, index_node_ids, with_keywords=True, delete_child_chunks=True)

            for segment in segments:
                segment.delete()

            document.indexing_status = "parsing"
            document.processing_started_at = datetime.datetime.now(datetime.UTC).replace(tzinfo=None)
            document.save()

            indexing_runner = IndexingRunner()
            indexing_runner.run([document])
        except Exception as ex:
            document.indexing_status = "error"
            document.error = str(ex)
            document.stopped_at = datetime.datetime.now(datetime.UTC).replace(tzinfo=None)
            document.save()
            logging.info(click.style(str(ex), fg="yellow"))
    end_at = time.perf_counter()
    logging.info(click.style("Retry dataset: {} latency: {}".format(dataset_id, end_at - start_at), fg="green"))