# -*- coding: utf-8 -*-
"""
    @project: ekb
    @Author：13560107927
    @file： app.py
    @date：2025/3/22 星期六 16:06 
    @desc:
"""
import time
import logging
from configs import ekb_config
from ekb_app import EkbApp
from extensions.ext_celery import init_app

logger = logging.getLogger(__name__)

def create_app() -> EkbApp:
    start_time = time.perf_counter()
    ekb_app = EkbApp()
    end_time = time.perf_counter()
    if ekb_config.DEBUG:
        logger.info(f"Finished create_app ({round((end_time - start_time) * 1000, 2)} ms)")
    return ekb_app

app = create_app()
celery = init_app()

def initialize_extensions():
    from extensions import (
        ext_provider,
        ext_import_modules,
        ext_redis,
        ext_storage,
    )
    extensions = [
        ext_provider,
        ext_import_modules,
        ext_redis,
        ext_storage,
    ]

    for ext in extensions:
        short_name = ext.__name__.split(".")[-1]
        is_enabled = ext.is_enabled() if hasattr(ext, "is_enabled") else True
        if not is_enabled:
            if ekb_config.DEBUG:
                logger.info(f"Skipped {short_name}")
            continue
        start_time = time.perf_counter()
        ext.init_app()
        end_time = time.perf_counter()
        if ekb_config.DEBUG:
            logger.info(f"Loaded {short_name} ({round((end_time - start_time) * 1000, 2)} ms)")

initialize_extensions()