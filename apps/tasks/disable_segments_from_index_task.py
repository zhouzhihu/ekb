# -*- coding: utf-8 -*-
"""
    @project: ekb
    @Author：13560107927
    @file： disable_segments_from_index_task.py
    @date：2025/4/20 星期日 10:20 
    @desc:
"""
import logging
import time

import click
from celery import shared_task  # type: ignore

from core.rag.index_processor.index_processor_factory import IndexProcessorFactory
from dataset.models.data_set import Dataset, Document as DatasetDocument, Paragraph


@shared_task(queue="dataset")
def disable_segments_from_index_task(segment_ids: list, dataset_id: str, document_id: str):
    """
    Async disable segments from index
    :param segment_ids: list of segment ids
    :param dataset_id: dataset id
    :param document_id: document id

    Usage: disable_segments_from_index_task.delay(segment_ids, dataset_id, document_id)
    """
    start_at = time.perf_counter()

    dataset = Dataset.objects.filter(id=dataset_id).first()
    if not dataset:
        logging.info(click.style("Dataset {} not found, pass.".format(dataset_id), fg="cyan"))
        return

    dataset_document = DatasetDocument.objects.filter(id=document_id).first()

    if not dataset_document:
        logging.info(click.style("Document {} not found, pass.".format(document_id), fg="cyan"))
        return
    if not dataset_document.is_active or dataset_document.indexing_status != "completed":
        logging.info(click.style("Document {} status is invalid, pass.".format(document_id), fg="cyan"))
        return
    # sync index processor
    index_processor = IndexProcessorFactory(dataset_document.doc_form).init_index_processor()

    segments = (
        Paragraph.objects
        .filter(
            id__in=segment_ids,
            dataset_id=dataset_id,
            document_id=document_id,
        )
        .all()
    )

    if not segments:
        return

    try:
        index_node_ids = [segment.index_node_id for segment in segments]
        index_processor.clean(dataset, index_node_ids, with_keywords=True, delete_child_chunks=False)

        end_at = time.perf_counter()
        logging.info(click.style("Segments removed from index latency: {}".format(end_at - start_at), fg="green"))
    except Exception:
        # update segment error msg
        Paragraph.objects.filter(
            id__in=segment_ids,
            dataset_id=dataset_id,
            document_id=document_id,
        ).update(
            **{
                "disabled_at": None,
                "disabled_user_id": None,
                "enabled": True,
            }
        )