# -*- coding: utf-8 -*-
"""
    @project: ekb
    @Author：13560107927
    @file： clean_document_task.py
    @date：2025/4/15 星期二 17:53 
    @desc:
"""
import logging
import time
from typing import Optional

import click
from celery import shared_task  # type: ignore

from core.rag.index_processor.index_processor_factory import IndexProcessorFactory
from dataset.models.data_set import Dataset, Paragraph, UploadFile
from extensions.ext_storage import storage
from tasks.clean_dataset_task import get_image_upload_file_ids


@shared_task(queue="dataset")
def clean_document_task(document_id: str, dataset_id: str, doc_form: str, file_id: Optional[str]):
    """
        Clean document when document deleted.
        :param document_id: document id
        :param dataset_id: dataset id
        :param doc_form: doc_form
        :param file_id: file id

        Usage: clean_document_task.delay(document_id, dataset_id)
        """
    logging.info(click.style("Start clean document when document deleted: {}".format(document_id), fg="green"))
    start_at = time.perf_counter()

    try:
        dataset = Dataset.objects.filter(id=dataset_id).first()

        if not dataset:
            raise Exception("Document has no dataset")

        segments = Paragraph.objects.filter(document_id=document_id).all()
        # check segment is exist
        if segments:
            index_node_ids = [segment.index_node_id for segment in segments]
            index_processor = IndexProcessorFactory(doc_form).init_index_processor()
            index_processor.clean(dataset, index_node_ids, with_keywords=True, delete_child_chunks=True)

            for segment in segments:
                image_upload_file_ids = get_image_upload_file_ids(segment.content)
                for upload_file_id in image_upload_file_ids:
                    image_file = UploadFile.objects.filter(id=upload_file_id).first()
                    if image_file is None:
                        continue
                    try:
                        storage.delete(image_file.key)
                    except Exception:
                        logging.exception(
                            "Delete image_files failed when storage deleted, \
                                          image_upload_file_is: {}".format(upload_file_id)
                        )
                    image_file.delete()
                segment.delete()
        if file_id:
            file = UploadFile.objects.filter(id=file_id).first()
            if file:
                try:
                    storage.delete(file.key)
                except Exception:
                    logging.exception("Delete file failed when document deleted, file_id: {}".format(file_id))

        end_at = time.perf_counter()
        logging.info(
            click.style(
                "Cleaned document when document deleted: {} latency: {}".format(document_id, end_at - start_at),
                fg="green",
            )
        )
    except Exception:
        logging.exception("Cleaned document when document deleted failed")