# -*- coding: utf-8 -*-
"""
    @project: ekb
    @Author：13560107927
    @file： data_set.py.py
    @date：2025/4/1 星期二 18:36 
    @desc:
"""
import base64
import hashlib
import hmac
import os
import re
import time
import json
import logging
import uuid
from enum import Enum
from json import JSONDecodeError
from typing import Any

from django.db import models
from django.db.models.signals import pre_delete
from django.dispatch import receiver

from configs import ekb_config
from core.db.db_util import select_one
from core.rag.models.rule_entities import Rule
from core.rag.retrieval.retrieval_methods import RetrievalMethod
from core.web.mixins.model_mixin import ModelMixin
from extensions.ext_storage import storage
from setting.models.model import Model
from users.models.user import User


class TaskType(Enum):
    # 向量
    EMBEDDING = 1
    # 生成问题
    GENERATE_PROBLEM = 2
    # 同步
    SYNC = 3


class State(Enum):
    # 等待
    PENDING = '0'
    # 执行中
    STARTED = '1'
    # 成功
    SUCCESS = '2'
    # 失败
    FAILURE = '3'
    # 取消任务
    REVOKE = '4'
    # 取消成功
    REVOKED = '5'
    # 忽略
    IGNORED = 'n'


class Status:
    type_cls = TaskType
    state_cls = State

    def __init__(self, status: str = None):
        self.task_status = {}
        status_list = list(status[::-1] if status is not None else '')
        for _type in self.type_cls:
            index = _type.value - 1
            _state = self.state_cls(status_list[index] if len(status_list) > index else 'n')
            self.task_status[_type] = _state

    @staticmethod
    def of(status: str):
        return Status(status)

    def __str__(self):
        result = []
        for _type in sorted(self.type_cls, key=lambda item: item.value, reverse=True):
            result.insert(len(self.type_cls) - _type.value, self.task_status[_type].value)
        return ''.join(result)

    def __setitem__(self, key, value):
        self.task_status[key] = value

    def __getitem__(self, item):
        return self.task_status[item]

    def update_status(self, task_type: TaskType, state: State):
        self.task_status[task_type] = state


class Type(models.TextChoices):
    base = 0, '通用类型'
    web = 1, 'web站点类型'
    lark = 2, '飞书类型'
    yuque = 3, '语雀类型'


class HitHandlingMethod(models.TextChoices):
    optimization = 'optimization', '模型优化'
    directly_return = 'directly_return', '直接返回'

class Modes(models.TextChoices):
    automatic = 'automatic', '自动'
    custom = 'custom', '用户自定义'
    hierarchical = 'hierarchical', '等级'

class DocumentDocForm(models.TextChoices):
    paragraph_index = 'text_model', '文本模式'
    qa_index = 'qa_model', '文档模式'
    parent_child_index = 'hierarchical_model', '层次模式'


def default_status_meta():
    return {"state_time": {}}


class Dataset(ModelMixin):
    """
    数据集表
    """
    id = models.UUIDField(primary_key=True, max_length=128, default=uuid.uuid1, editable=False, verbose_name="主键id")
    name = models.CharField(max_length=150, verbose_name="数据集名称")
    desc = models.CharField(max_length=256, verbose_name="数据库描述")
    user = models.ForeignKey(User, on_delete=models.DO_NOTHING, verbose_name="所属用户")
    type = models.CharField(verbose_name='类型', max_length=1, choices=Type.choices, default=Type.base)
    embedding_mode = models.ForeignKey(Model, on_delete=models.DO_NOTHING, verbose_name="向量模型")
    meta = models.JSONField(verbose_name="元数据", default=dict)

    index_struct = models.TextField(verbose_name="向量索引存储结构")
    retrieval_model = models.JSONField(verbose_name="检索JSON配置")

    class Meta:
        db_table = "dataset"

    @property
    def dataset_keyword_table(self):
        dataset_keyword_table = (
            DatasetKeywordTable.objects.filter(dataset_id=self.id).first()
        )
        if dataset_keyword_table:
            return dataset_keyword_table

        return None

    @property
    def doc_form(self):
        document = Document.objects.filter(dataset_id=self.id).first()
        if document:
            return document.doc_form
        return None

    @property
    def index_struct_dict(self):
        return json.loads(self.index_struct) if self.index_struct else None

    @staticmethod
    def gen_collection_name_by_id(dataset_id: str) -> str:
        normalized_dataset_id = dataset_id.replace("-", "_")
        return f"Vector_index_{normalized_dataset_id}_Node"

class DatasetKeywordTable(ModelMixin):
    id = models.UUIDField(primary_key=True, max_length=128, default=uuid.uuid1, editable=False, verbose_name="主键id")
    dataset = models.ForeignKey(Dataset, on_delete=models.DO_NOTHING)
    keyword_table = models.TextField(verbose_name="关键字表")
    data_source_type = models.CharField(max_length=255, default="database", verbose_name="数据源类型(database)")

    class Meta:
        db_table = "dataset_keyword"

    @property
    def keyword_table_dict(self):
        class SetDecoder(json.JSONDecoder):
            def __init__(self, *args, **kwargs):
                super().__init__(object_hook=self.object_hook, *args, **kwargs)

            def object_hook(self, dct):
                if isinstance(dct, dict):
                    for keyword, node_idxs in dct.items():
                        if isinstance(node_idxs, list):
                            dct[keyword] = set(node_idxs)
                return dct

        # get dataset
        dataset = Dataset.objects.filter(id=self.dataset_id).first()
        if not dataset:
            return None
        if self.data_source_type == "database":
            return json.loads(self.keyword_table, cls=SetDecoder) if self.keyword_table else None
        else:
            file_key = "keyword_files/" + str(dataset.user_id) + "/" + str(self.dataset_id) + ".txt"
            try:
                keyword_table_text = storage.load_once(file_key)
                if keyword_table_text:
                    return json.loads(keyword_table_text.decode("utf-8"), cls=SetDecoder)
                return None
            except Exception as e:
                logging.exception(f"Failed to load keyword table from file: {file_key}")
                return None

class DatasetProcessRule(ModelMixin):
    id = models.UUIDField(primary_key=True, max_length=128, default=uuid.uuid1, editable=False, verbose_name="主键id")
    dataset = models.ForeignKey(Dataset, on_delete=models.DO_NOTHING)
    mode = models.CharField(max_length=255, verbose_name="模式", choices=Modes.choices, default=Modes.automatic)
    rules = models.TextField(verbose_name="关键字表")

    class Meta:
        db_table = "dataset_process_rule"

    PRE_PROCESSING_RULES = ["remove_stopwords", "remove_extra_spaces", "remove_urls_emails"]
    AUTOMATIC_RULES: dict[str, Any] = {
        "pre_processing_rules": [
            {"id": "remove_extra_spaces", "enabled": True},
            {"id": "remove_urls_emails", "enabled": False},
        ],
        "segmentation": {"delimiter": "\n", "max_tokens": 10000, "chunk_overlap": 0},
    }

    def to_dict(self):
        return {
            "id": self.id,
            "dataset_id": self.dataset_id,
            "mode": self.mode,
            "rules": self.rules_dict,
        }

    @property
    def rules_dict(self):
        try:
            return json.loads(self.rules) if self.rules else None
        except JSONDecodeError:
            return None

class DatasetQuery(ModelMixin):
    id = models.UUIDField(primary_key=True, max_length=128, default=uuid.uuid1, editable=False, verbose_name="主键id")
    dataset = models.ForeignKey(Dataset, on_delete=models.DO_NOTHING)
    content = models.TextField(verbose_name="查询内容")
    source = models.CharField(max_length=255, verbose_name="查询源")
    source_app_id = models.UUIDField(max_length=128, verbose_name="查询源ID")
    user = models.ForeignKey(User, on_delete=models.DO_NOTHING, verbose_name="所属用户")
    user_from = models.CharField(max_length=255, verbose_name="来源")

    class Meta:
        db_table = "dataset_queries"

class Document(ModelMixin):
    """
    文档表
    """
    id = models.UUIDField(primary_key=True, max_length=128, default=uuid.uuid1, editable=False, verbose_name="主键id")
    dataset = models.ForeignKey(Dataset, on_delete=models.DO_NOTHING)
    dataset_process_rule = models.ForeignKey(DatasetProcessRule, on_delete=models.DO_NOTHING)
    user = models.ForeignKey(User, on_delete=models.DO_NOTHING, verbose_name="所属用户")
    name = models.CharField(max_length=150, verbose_name="文档名称")
    status = models.CharField(verbose_name='状态', max_length=20, default=Status('').__str__)
    status_meta = models.JSONField(verbose_name="状态统计数据", default=default_status_meta)
    is_active = models.BooleanField(default=True)
    type = models.CharField(verbose_name='类型', max_length=1, choices=Type.choices,
                            default=Type.base)
    data_source_info = models.TextField(verbose_name="数据源信息,记录存储数据来源信息")
    hit_handling_method = models.CharField(verbose_name='命中处理方式', max_length=20,
                                           choices=HitHandlingMethod.choices,
                                           default=HitHandlingMethod.optimization)
    directly_return_similarity = models.FloatField(verbose_name='直接回答相似度', default=0.9)

    meta = models.JSONField(verbose_name="元数据", default=dict)

    # start processing
    processing_started_at = models.DateTimeField(verbose_name="开始处理时间", null=True)

    # parsing
    char_length = models.IntegerField(verbose_name="文档字符数")
    parsing_completed_at = models.DateTimeField(verbose_name="转换完成时间", null=True)

    # cleaning
    cleaning_completed_at = models.DateTimeField(verbose_name="清理时间", null=True)

    # split
    splitting_completed_at = models.DateTimeField(verbose_name="拆分时间", null=True)

    # indexing
    tokens = models.IntegerField(verbose_name="token个数", null=True)
    indexing_latency = models.FloatField(verbose_name='索引时间长度', null=True)
    completed_at = models.DateTimeField(verbose_name="完成时间", null=True)

    # pause
    is_paused = models.BooleanField(verbose_name="暂停", default=False)
    paused_user = models.ForeignKey(User, on_delete=models.DO_NOTHING, verbose_name="暂停用户ID")
    paused_at = models.DateTimeField(verbose_name="暂停时间", null=True)

    # error
    error = models.TextField(verbose_name="错误信息")
    stopped_at = models.DateTimeField(verbose_name="停止时间", null=True)

    indexing_status = models.CharField(max_length=255, verbose_name="索引状态", default="waiting")
    doc_form = models.CharField(max_length=255, verbose_name="文档类型", choices=DocumentDocForm.choices, default=DocumentDocForm.paragraph_index)
    doc_language = models.CharField(max_length=255, verbose_name="文档语言", null=True)
    disabled_at = models.DateTimeField(verbose_name="禁用时间", null=True)
    disabled_user = models.ForeignKey(User, on_delete=models.DO_NOTHING, verbose_name="禁用用户", null=True)

    class Meta:
        db_table = "document"

    @property
    def display_status(self):
        status = None
        if self.indexing_status == "waiting":
            status = "queuing"
        elif self.indexing_status not in {"completed", "error", "waiting"} and self.is_paused:
            status = "paused"
        elif self.indexing_status in {"parsing", "cleaning", "splitting", "indexing"}:
            status = "indexing"
        elif self.indexing_status == "error":
            status = "error"
        elif self.indexing_status == "completed" and self.is_active:
            status = "available"
        elif self.indexing_status == "completed" and not self.is_active:
            status = "disabled"
        return status

    @property
    def dataset_process_rule_object(self):
        if self.dataset_process_rule_id:
            return DatasetProcessRule.objects.filter(id=self.dataset_process_rule_id).first()
        return None

    @property
    def process_rule_dict(self):
        if self.dataset_process_rule_id:
            return self.dataset_process_rule.to_dict()
        return None

    @property
    def data_source_info_dict(self):
        if self.data_source_info:
            try:
                data_source_info_dict = json.loads(self.data_source_info)
            except JSONDecodeError:
                data_source_info_dict = {}

            return data_source_info_dict
        return None

    @property
    def data_source_detail_dict(self):
        if self.data_source_info:
            if self.type == Type.base:
                data_source_info_dict = json.loads(self.data_source_info)
                file_detail = (
                    UploadFile.objects
                    .filter(id=data_source_info_dict["upload_file_id"])
                    .first()
                )
                if file_detail:
                    return {
                        "id": file_detail.id,
                        "user_id": str(file_detail.user_id),
                        "name": file_detail.file_name,
                        "key": file_detail.key,
                        "storage_type": file_detail.storage_type,
                        "extension": file_detail.extension,
                        "mime_type": file_detail.mime_type,
                    }
            # elif self.data_source_type in {"notion_import", "website_crawl"}:
            #     return json.loads(self.data_source_info)
        return None

class Paragraph(ModelMixin):
    """
    段落表
    """
    id = models.UUIDField(primary_key=True, max_length=128, default=uuid.uuid1, editable=False, verbose_name="主键id")
    document = models.ForeignKey(Document, on_delete=models.DO_NOTHING, db_constraint=False)
    dataset = models.ForeignKey(Dataset, on_delete=models.DO_NOTHING)
    position = models.IntegerField(verbose_name="位置", default=0)
    content = models.CharField(max_length=102400, verbose_name="段落内容")
    answer = models.TextField(verbose_name="答案")
    word_count = models.IntegerField(verbose_name="字符数", default=0)
    tokens = models.IntegerField(verbose_name="token个数", default=0)
    title = models.CharField(max_length=256, verbose_name="标题", default="")
    status = models.CharField(verbose_name='状态', max_length=20, default="waiting")
    status_meta = models.JSONField(verbose_name="状态数据", default=default_status_meta)
    hit_num = models.IntegerField(verbose_name="命中次数", default=0)
    is_active = models.BooleanField(default=True)

    # indexing fields
    keywords = models.JSONField(verbose_name="关键字")
    index_node_id = models.CharField(max_length=255, verbose_name="节点ID")
    index_node_hash = models.CharField(max_length=255, verbose_name="节点Hash")

    disabled_at = models.DateTimeField(verbose_name="禁用时间", null=True)
    disabled_user = models.ForeignKey(User, on_delete=models.DO_NOTHING, verbose_name="禁用用户", null=True)
    indexing_at = models.DateTimeField(verbose_name="索引时间", null=True)
    completed_at = models.DateTimeField(verbose_name="完成时间", null=True)
    error = models.TextField(verbose_name="错误信息")
    stopped_at = models.DateTimeField(verbose_name="停止时间", null=True)

    class Meta:
        db_table = "paragraph"

    def get_sign_content(self):
        signed_urls = []
        text = self.content

        # For data before v0.10.0
        pattern = r"/files/([a-f0-9\-]+)/image-preview"
        matches = re.finditer(pattern, text)
        for match in matches:
            upload_file_id = match.group(1)
            nonce = os.urandom(16).hex()
            timestamp = str(int(time.time()))
            data_to_sign = f"image-preview|{upload_file_id}|{timestamp}|{nonce}"
            secret_key = ekb_config.SECRET_KEY.encode() if ekb_config.SECRET_KEY else b""
            sign = hmac.new(secret_key, data_to_sign.encode(), hashlib.sha256).digest()
            encoded_sign = base64.urlsafe_b64encode(sign).decode()

            params = f"timestamp={timestamp}&nonce={nonce}&sign={encoded_sign}"
            signed_url = f"{match.group(0)}?{params}"
            signed_urls.append((match.start(), match.end(), signed_url))

        # For data after v0.10.0
        pattern = r"/files/([a-f0-9\-]+)/file-preview"
        matches = re.finditer(pattern, text)
        for match in matches:
            upload_file_id = match.group(1)
            nonce = os.urandom(16).hex()
            timestamp = str(int(time.time()))
            data_to_sign = f"file-preview|{upload_file_id}|{timestamp}|{nonce}"
            secret_key = ekb_config.SECRET_KEY.encode() if ekb_config.SECRET_KEY else b""
            sign = hmac.new(secret_key, data_to_sign.encode(), hashlib.sha256).digest()
            encoded_sign = base64.urlsafe_b64encode(sign).decode()

            params = f"timestamp={timestamp}&nonce={nonce}&sign={encoded_sign}"
            signed_url = f"{match.group(0)}?{params}"
            signed_urls.append((match.start(), match.end(), signed_url))

        # Reconstruct the text with signed URLs
        offset = 0
        for start, end, signed_url in signed_urls:
            text = text[: start + offset] + signed_url + text[end + offset :]
            offset += len(signed_url) - (end - start)

        return text

    @property
    def belong_dataset(self):
        return Dataset.objects.filter(id=self.dataset_id).first()

    @property
    def belong_document(self):
        return Document.objects.filter(id=self.document_id).first()

    def get_child_chunks(self):
        process_rule = self.belong_document.dataset_process_rule_object
        if process_rule.mode == "hierarchical":
            rules = Rule(**process_rule.rules_dict)
            if rules.parent_mode:
                child_chunks = (
                    ParagraphChild.objects
                    .filter(segment_id=self.id)
                    .order_by("position")
                    .all()
                )
                return child_chunks or []
            else:
                return []
        else:
            return []


class ParagraphChild(ModelMixin):
    id = models.UUIDField(primary_key=True, max_length=128, default=uuid.uuid1, editable=False, verbose_name="主键id")
    document = models.ForeignKey(Document, on_delete=models.DO_NOTHING, db_constraint=False)
    dataset = models.ForeignKey(Dataset, on_delete=models.DO_NOTHING)
    paragraph = models.ForeignKey(Paragraph, on_delete=models.DO_NOTHING, db_constraint=False)
    position = models.IntegerField(verbose_name="位置", default=0)
    content = models.CharField(max_length=102400, verbose_name="段落内容")
    word_count = models.IntegerField(verbose_name="字符数", default=0)
    # indexing fields
    index_node_id = models.CharField(max_length=255, verbose_name="节点ID")
    index_node_hash = models.CharField(max_length=255, verbose_name="节点Hash")
    type = models.CharField(max_length=255)
    indexing_at = models.DateTimeField(verbose_name="索引时间", null=True)
    completed_at = models.DateTimeField(verbose_name="完成时间", null=True)
    error = models.TextField(verbose_name="错误信息")

    class Meta:
        db_table = "paragraph_child"

class Problem(ModelMixin):
    """
    问题表
    """
    id = models.UUIDField(primary_key=True, max_length=128, default=uuid.uuid1, editable=False, verbose_name="主键id")
    dataset = models.ForeignKey(Dataset, on_delete=models.DO_NOTHING, db_constraint=False)
    content = models.CharField(max_length=256, verbose_name="问题内容")
    hit_num = models.IntegerField(verbose_name="命中次数", default=0)

    class Meta:
        db_table = "problem"


class ProblemParagraphMapping(ModelMixin):
    id = models.UUIDField(primary_key=True, max_length=128, default=uuid.uuid1, editable=False, verbose_name="主键id")
    dataset = models.ForeignKey(Dataset, on_delete=models.DO_NOTHING, db_constraint=False)
    document = models.ForeignKey(Document, on_delete=models.DO_NOTHING)
    problem = models.ForeignKey(Problem, on_delete=models.DO_NOTHING, db_constraint=False)
    paragraph = models.ForeignKey(Paragraph, on_delete=models.DO_NOTHING, db_constraint=False)

    class Meta:
        db_table = "problem_paragraph_mapping"


class Image(ModelMixin):
    id = models.UUIDField(primary_key=True, max_length=128, default=uuid.uuid1, editable=False, verbose_name="主键id")
    image = models.BinaryField(verbose_name="图片数据")
    image_name = models.CharField(max_length=256, verbose_name="图片名称", default="")

    class Meta:
        db_table = "image"


class UploadFile(ModelMixin):
    id = models.UUIDField(primary_key=True, max_length=128, default=uuid.uuid1, editable=False, verbose_name="主键id")
    user = models.ForeignKey(User, on_delete=models.DO_NOTHING, verbose_name="所属用户")
    file_name = models.CharField(max_length=256, verbose_name="文件名称", default="")
    loid = models.IntegerField(verbose_name="loid")
    key = models.CharField(max_length=255, verbose_name="文件路径")
    storage_type = models.CharField(max_length=255, verbose_name="存储类型")
    extension = models.CharField(max_length=255, verbose_name="文件扩展名")
    mime_type = models.CharField(max_length=255, verbose_name="媒体类型")
    meta = models.JSONField(verbose_name="文件关联数据", default=dict)

    class Meta:
        db_table = "file"


@receiver(pre_delete, sender=UploadFile)
def on_delete_file(sender, instance, **kwargs):
    select_one(f'SELECT lo_unlink({instance.loid})', [])