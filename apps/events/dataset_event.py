# -*- coding: utf-8 -*-
"""
    @project: ekb
    @Author：13560107927
    @file： dataset_event.py
    @date：2025/4/15 星期二 9:34 
    @desc:
"""
from blinker import signal

# sender: dataset
dataset_was_deleted = signal("dataset-was-deleted")
