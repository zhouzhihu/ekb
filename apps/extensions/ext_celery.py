# -*- coding: utf-8 -*-
"""
    @project: ekb
    @Author：13560107927
    @file： ext_celery.py
    @date：2025/3/24 星期一 11:27 
    @desc:
"""
import os
import pytz
from celery import Celery
from celery.schedules import crontab

from configs import ekb_config


def init_app() -> Celery:

    celery_app = Celery(
        ekb_config.APPLICATION_NAME,
        broker=ekb_config.CELERY_BROKER_URL,
        task_ignore_result=True,
    )

    celery_app.conf.update(
        result_backend=ekb_config.CELERY_RESULT_BACKEND,
        task_serializer=ekb_config.CELERY_TASK_SERIALIZER,
        result_serializer=ekb_config.CELERY_RESULT_SERIALIZER,
        accept_content=ekb_config.CELERY_ACCEPT_CONTENT,
        broker_connection_retry_on_startup=True,
        worker_log_format=ekb_config.LOG_FORMAT,
        worker_task_log_format=ekb_config.LOG_FORMAT,
        worker_hijack_root_logger=False,
        task_eager_propagates=ekb_config.CELERY_TASK_EAGER_PROPAGATES,
        timezone=pytz.timezone(ekb_config.TIME_ZONE or "UTC"),
    )

    if ekb_config.LOG_DIR:
        log_file = os.path.join(ekb_config.LOG_DIR, "celery.log")
        celery_app.conf.update(
            worker_logfile=log_file,
        )

    celery_app.set_default()

    imports = [
        "schedule.test",
        "schedule.user_login",
        "schedule.user_logout",
    ]
    # day = ekb_config.CELERY_BEAT_SCHEDULER_TIME
    beat_schedule = {
        "test": {
            "task": "schedule.test.execute",
            "schedule": crontab(minute="*/1"),
        },
    }
    celery_app.conf.update(beat_schedule=beat_schedule, imports=imports)

    return celery_app