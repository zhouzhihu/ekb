# -*- coding: utf-8 -*-
"""
    @project: ekb
    @Author：13560107927
    @file： user_logout.py
    @date：2025/3/25 星期二 11:04 
    @desc:
"""
from app import celery

@celery.task(queue="ekb")
def logout(token: str):
    print(f"user logout = {token}")