# -*- coding: utf-8 -*-
"""
    @project: ekb
    @Author：13560107927
    @file： test.py
    @date：2025/3/24 星期一 12:41 
    @desc:
"""
import logging

from app import celery


@celery.task(queue="ekb")
def execute():
    print("execute test")
    logging.info("execute test")