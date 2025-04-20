# -*- coding: utf-8 -*-
"""
    @project: ekb
    @Author：13560107927
    @file： disable_segment_from_index_task.py
    @date：2025/4/20 星期日 9:42 
    @desc:
"""
import logging
import time

import click
from celery import shared_task  # type: ignore

from core.rag.index_processor.index_processor_factory import IndexProcessorFactory
from dataset.models.data_set import Paragraph


@shared_task(queue="dataset")
def disable_segment_from_index_task(segment_id: str):
    """
    Async disable segment from index
    :param segment_id:

    Usage: disable_segment_from_index_task.delay(segment_id)
    """
    logging.info(click.style("Start disable segment from index: {}".format(segment_id), fg="green"))
    start_at = time.perf_counter()

    segment = Paragraph.objects.filter(id=segment_id).first()
    if not segment:
        logging.info(click.style("Segment not found: {}".format(segment_id), fg="red"))
        return

    if segment.status != "completed":
        logging.info(click.style("Segment is not completed, disable is not allowed: {}".format(segment_id), fg="red"))
        return

    try:
        dataset = segment.belong_dataset

        if not dataset:
            logging.info(click.style("Segment {} has no dataset, pass.".format(segment.id), fg="cyan"))
            return

        dataset_document = segment.belong_document

        if not dataset_document:
            logging.info(click.style("Segment {} has no document, pass.".format(segment.id), fg="cyan"))
            return

        if not dataset_document.is_active or dataset_document.indexing_status != "completed":
            logging.info(click.style("Segment {} document status is invalid, pass.".format(segment.id), fg="cyan"))
            return

        index_type = dataset_document.doc_form
        index_processor = IndexProcessorFactory(index_type).init_index_processor()
        index_processor.clean(dataset, [segment.index_node_id])

        end_at = time.perf_counter()
        logging.info(
            click.style("Segment removed from index: {} latency: {}".format(segment.id, end_at - start_at), fg="green")
        )
    except Exception:
        logging.exception("remove segment from index failed")
        segment.enabled = True
        segment.save()