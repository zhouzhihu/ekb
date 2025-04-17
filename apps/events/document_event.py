# -*- coding: utf-8 -*-
"""
    @project: ekb
    @Author：13560107927
    @file： document_event.py
    @date：2025/4/15 星期二 17:54 
    @desc:
"""
from blinker import signal

# sender: document
document_was_deleted = signal("document-was-deleted")
