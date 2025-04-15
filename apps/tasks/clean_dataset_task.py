# -*- coding: utf-8 -*-
"""
    @project: ekb
    @Author：13560107927
    @file： clean_dataset_task.py
    @date：2025/4/15 星期二 9:38 
    @desc:
"""
import logging
import re

import click
from celery import shared_task   # type: ignore
import time

from core.rag.index_processor.index_processor_factory import IndexProcessorFactory
from dataset.models.data_set import Dataset, Document, Paragraph, Type, UploadFile, DatasetProcessRule, \
    ProblemParagraphMapping, Problem
from extensions.ext_storage import storage


@shared_task(queue="ekb")
def clean_dataset_task(
    dataset_id: str,
    user_id: str,
    index_struct: str,
    doc_form: str,
):
    start_at = time.perf_counter()
    try:
        dataset = Dataset(
            id=dataset_id,
            user_id=user_id,
            index_struct=index_struct,
        )
        documents = Document.objects.filter(dataset_id=dataset_id).all()
        segments = Paragraph.objects.filter(dataset_id=dataset_id).all()

        if documents is None or len(documents) == 0:
            logging.info(click.style("No documents found for dataset: {}".format(dataset_id), fg="green"))
        else:
            logging.info(click.style("Cleaning documents for dataset: {}".format(dataset_id), fg="green"))
            # Specify the index type before initializing the index processor
            if doc_form is None:
                raise ValueError("Index type must be specified.")
            index_processor = IndexProcessorFactory(doc_form).init_index_processor()
            index_processor.clean(dataset, None, with_keywords=True, delete_child_chunks=True)

            for document in documents:
                document.delete()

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

        DatasetProcessRule.objects.filter(dataset_id=dataset_id).delete()
        ProblemParagraphMapping.objects.filter(dataset_id=dataset_id).delete()
        Problem.objects.filter(dataset=dataset).delete()
        Dataset.objects.filter(id=dataset_id).delete()
        # delete files
        if documents:
            for document in documents:
                try:
                    if document.type == Type.base.value:
                        if document.data_source_info:
                            data_source_info = document.data_source_info_dict
                            if data_source_info and "upload_file_id" in data_source_info:
                                file_id = data_source_info["upload_file_id"]
                                file = UploadFile.objects.filter(user_id=document.user_id, id=file_id).first()
                                if not file:
                                    continue
                                storage.delete(file.key)
                except Exception:
                    continue
        end_at = time.perf_counter()
        logging.info(
            click.style(
                "Cleaned dataset when dataset deleted: {} latency: {}".format(dataset_id, end_at - start_at), fg="green"
            )
        )
    except Exception:
        logging.exception("Cleaned dataset when dataset deleted failed")

def get_image_upload_file_ids(content):
    pattern = r"!\[image\]\((http?://.*?(file-preview|image-preview))\)"
    matches = re.findall(pattern, content)
    image_upload_file_ids = []
    for match in matches:
        if match[1] == "file-preview":
            content_pattern = r"files/([^/]+)/file-preview"
        else:
            content_pattern = r"files/([^/]+)/image-preview"
        content_match = re.search(content_pattern, match[0])
        if content_match:
            image_upload_file_id = content_match.group(1)
            image_upload_file_ids.append(image_upload_file_id)
    return image_upload_file_ids