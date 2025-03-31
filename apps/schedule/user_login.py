# -*- coding: utf-8 -*-
"""
    @project: ekb
    @Author：13560107927
    @file： user_login.py
    @date：2025/3/25 星期二 11:00 
    @desc:
"""
from app import celery

@celery.task(queue="ekb")
def login(token: str):
    print(f"user login = {token}")