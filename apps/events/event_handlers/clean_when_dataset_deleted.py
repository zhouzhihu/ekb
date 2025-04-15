# -*- coding: utf-8 -*-
"""
    @project: ekb
    @Author：13560107927
    @file： clean_when_dataset_deleted.py
    @date：2025/4/15 星期二 9:37 
    @desc:
"""
from events.dataset_event import dataset_was_deleted
from tasks.clean_dataset_task import clean_dataset_task


@dataset_was_deleted.connect
def handle(sender, **kwargs):
    dataset = sender
    clean_dataset_task.delay(
        dataset.id,
        dataset.user_id,
        dataset.index_struct,
        dataset.doc_form,
    )