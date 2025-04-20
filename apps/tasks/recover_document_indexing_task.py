# -*- coding: utf-8 -*-
"""
    @project: ekb
    @Author：13560107927
    @file： recover_document_indexing_task.py
    @date：2025/4/19 星期六 17:22 
    @desc:
"""
import logging
import time

import click
from celery import shared_task  # type: ignore

from core.indexing_runner import IndexingRunner, DocumentIsPausedError
from dataset.models.data_set import Document


@shared_task(queue="dataset")
def recover_document_indexing_task(dataset_id: str, document_id: str):
    """
    Async recover document
    :param dataset_id:
    :param document_id:

    Usage: recover_document_indexing_task.delay(dataset_id, document_id)
    """
    logging.info(click.style("Recover document: {}".format(document_id), fg="green"))
    start_at = time.perf_counter()

    document = Document.objects.filter(id=document_id, dataset_id=dataset_id).first()

    if not document:
        logging.info(click.style("Document not found: {}".format(document_id), fg="red"))
        return

    try:
        indexing_runner = IndexingRunner()
        if document.indexing_status in {"waiting", "parsing", "cleaning"}:
            indexing_runner.run([document])
        elif document.indexing_status == "splitting":
            indexing_runner.run_in_splitting_status(document)
        elif document.indexing_status == "indexing":
            indexing_runner.run_in_indexing_status(document)
        end_at = time.perf_counter()
        logging.info(
            click.style("Processed document: {} latency: {}".format(document.id, end_at - start_at), fg="green")
        )
    except DocumentIsPausedError as ex:
        logging.info(click.style(str(ex), fg="yellow"))
    except Exception:
        pass