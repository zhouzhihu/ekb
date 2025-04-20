# -*- coding: utf-8 -*-
"""
    @project: ekb
    @Author：13560107927
    @file： remove_document_from_index_task.py
    @date：2025/4/19 星期六 14:35 
    @desc:
"""
import datetime
import logging
import time

import click
from celery import shared_task  # type: ignore

from core.rag.index_processor.index_processor_factory import IndexProcessorFactory
from dataset.models.data_set import Document, Paragraph


@shared_task(queue="dataset")
def remove_document_from_index_task(document_id: str):
    """
        Async Remove document from index
        :param document_id: document id

        Usage: remove_document_from_index.delay(document_id)
        """
    logging.info(click.style("Start remove document segments from index: {}".format(document_id), fg="green"))
    start_at = time.perf_counter()

    document = Document.objects.filter(id=document_id).first()
    if not document:
        logging.info(click.style("Document not found: {}".format(document_id), fg="red"))
        return

    if document.indexing_status != "completed":
        logging.info(click.style("Document is not completed, remove is not allowed: {}".format(document_id), fg="red"))
        return

    try:
        dataset = document.dataset

        if not dataset:
            raise Exception("Document has no dataset")

        segments = Paragraph.objects.filter(document_id=document.id).all()
        index_node_ids = [segment.index_node_id for segment in segments]
        if index_node_ids:
            try:
                index_processor = IndexProcessorFactory(document.doc_form).init_index_processor()
                index_processor.clean(dataset, index_node_ids, with_keywords=True, delete_child_chunks=False)
            except Exception:
                logging.exception(f"clean dataset {dataset.id} from index failed")
        # update segment to disable
        Paragraph.objects.filter(document_id=document.id).update(
            **{
                "is_active": False,
                "disabled_at": datetime.datetime.now(datetime.UTC).replace(tzinfo=None),
                "disabled_user_id": document.disabled_user_id,
                "update_time": datetime.datetime.now(datetime.UTC).replace(tzinfo=None),
            }
        )

        end_at = time.perf_counter()
        logging.info(
            click.style(
                "Document removed from index: {} latency: {}".format(document.id, end_at - start_at), fg="green"
            )
        )
    except Exception:
        logging.exception("remove document from index failed")
        document.enabled = True
        document.save()