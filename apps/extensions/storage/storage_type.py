# -*- coding: utf-8 -*-
"""
    @project: ekb
    @Author：13560107927
    @file： storage_type.py
    @date：2025/4/3 星期四 10:54 
    @desc:
"""
from enum import StrEnum


class StorageType(StrEnum):
    ALIYUN_OSS = "aliyun-oss"
    AZURE_BLOB = "azure-blob"
    BAIDU_OBS = "baidu-obs"
    GOOGLE_STORAGE = "google-storage"
    HUAWEI_OBS = "huawei-obs"
    LOCAL = "local"
    OCI_STORAGE = "oci-storage"
    OPENDAL = "opendal"
    S3 = "s3"
    TENCENT_COS = "tencent-cos"
    VOLCENGINE_TOS = "volcengine-tos"
    SUPBASE = "supabase"