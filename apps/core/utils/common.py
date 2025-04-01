# -*- coding: utf-8 -*-
"""
    @project: ekb
    @Author：13560107927
    @file： common.py
    @date：2025/4/1 星期二 8:49 
    @desc:
"""
from functools import reduce
from typing import Dict


def query_params_to_single_dict(query_params: Dict):
    return reduce(lambda x, y: {**x, **y}, list(
        filter(lambda item: item is not None, [({key: value} if value is not None and len(value) > 0 else None) for
                                               key, value in
                                               query_params.items()])), {})