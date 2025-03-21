# -*- coding: utf-8 -*-
"""
    @project: ekb
    @Author：13560107927
    @file： const.py
    @date：2025/3/15 星期六 15:04 
    @desc: 项目级常量定义，包括项目版本、运行目录和公共配置
"""
import os
from .conf import ConfigManager

__all__ = ['BASE_DIR', 'PROJECT_DIR', 'VERSION', 'CONFIG']

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PROJECT_DIR = os.path.dirname(BASE_DIR)
VERSION = '1.0.0'
CONFIG = ConfigManager.load_user_config(root_path=os.path.abspath('/opt/ekb/conf'))
