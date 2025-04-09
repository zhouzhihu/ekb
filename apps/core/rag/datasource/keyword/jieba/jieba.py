# -*- coding: utf-8 -*-
"""
    @project: ekb
    @Author：13560107927
    @file： jieba.py
    @date：2025/4/9 星期三 9:12 
    @desc:
"""
import json
from collections import defaultdict
from typing import Any, Optional

from django.db.models import QuerySet

from configs import ekb_config
from core.rag.datasource.keyword.jieba.jieba_keyword_table_handler import JiebaKeywordTableHandler
from core.rag.datasource.keyword.keyword_base import BaseKeyword
from core.rag.models.document import Document
from dataset.models.data_set import Dataset, DatasetKeywordTable, Paragraph
# from extensions.ext_redis import redis_client
from extensions.ext_storage import storage


class Jieba(BaseKeyword):
    def __init__(self, dataset: Dataset):
        super().__init__(dataset)

    def create(self, texts: list[Document], **kwargs):
        # lock_name = "keyword_indexing_lock_{}".format(self.dataset.id)
        # with redis_client.lock(lock_name, timeout=600):
        keyword_table_handler = JiebaKeywordTableHandler()
        keyword_table = self._get_dataset_keyword_table()
        for text in texts:
            keywords = keyword_table_handler.extract_keywords(
                text.page_content, ekb_config.MAX_KEYWORDS_PER_CHUNK
            )
            if text.metadata is not None:
                self._update_segment_keywords(str(self.dataset.id), text.metadata["doc_id"], list(keywords))
                keyword_table = self._add_text_to_keyword_table(
                    keyword_table or {}, text.metadata["doc_id"], list(keywords)
                )

        self._save_dataset_keyword_table(keyword_table)

    def add_texts(self, texts: list[Document], **kwargs):
        # lock_name = "keyword_indexing_lock_{}".format(self.dataset.id)
        # with redis_client.lock(lock_name, timeout=600):
        keyword_table_handler = JiebaKeywordTableHandler()

        keyword_table = self._get_dataset_keyword_table()
        keywords_list = kwargs.get("keywords_list")
        for i in range(len(texts)):
            text = texts[i]
            if keywords_list:
                keywords = keywords_list[i]
                if not keywords:
                    keywords = keyword_table_handler.extract_keywords(
                        text.page_content, ekb_config.MAX_KEYWORDS_PER_CHUNK
                    )
            else:
                keywords = keyword_table_handler.extract_keywords(
                    text.page_content, ekb_config.MAX_KEYWORDS_PER_CHUNK
                )
            if text.metadata is not None:
                self._update_segment_keywords(str(self.dataset.id), text.metadata["doc_id"], list(keywords))
                keyword_table = self._add_text_to_keyword_table(
                    keyword_table or {}, text.metadata["doc_id"], list(keywords)
                )

        self._save_dataset_keyword_table(keyword_table)

    def text_exists(self, id: str) -> bool:
        keyword_table = self._get_dataset_keyword_table()
        if keyword_table is None:
            return False
        return id in set.union(*keyword_table.values())

    def delete_by_ids(self, ids: list[str]) -> None:
        # lock_name = "keyword_indexing_lock_{}".format(self.dataset.id)
        # with redis_client.lock(lock_name, timeout=600):
        keyword_table = self._get_dataset_keyword_table()
        if keyword_table is not None:
            keyword_table = self._delete_ids_from_keyword_table(keyword_table, ids)

        self._save_dataset_keyword_table(keyword_table)

    def delete(self) -> None:
        # lock_name = "keyword_indexing_lock_{}".format(self.dataset.id)
        # with redis_client.lock(lock_name, timeout=600):
        dataset_keyword_table = self.dataset.dataset_keyword_table
        if dataset_keyword_table:
            dataset_keyword_table.delete()
            if dataset_keyword_table.data_source_type != "database":
                file_key = "keyword_files/" + str(self.dataset.user_id) + "/" + str(self.dataset.id) + ".txt"
                storage.delete(file_key)

    def search(self, query: str, **kwargs: Any) -> list[Document]:
        keyword_table = self._get_dataset_keyword_table()

        k = kwargs.get("top_k", 4)
        document_ids_filter = kwargs.get("document_ids_filter")
        sorted_chunk_indices = self._retrieve_ids_by_query(keyword_table or {}, query, k)

        documents = []
        for chunk_index in sorted_chunk_indices:
            segment_query = QuerySet(Paragraph).filter(dataset_id=self.dataset.id).filter(index_node_id=chunk_index)
            if document_ids_filter:
                segment_query = segment_query.filter(document_id__in=document_ids_filter).first()
            segment = segment_query.first()
            if segment:
                documents.append(
                    Document(
                        page_content=segment.content,
                        metadata={
                            "doc_id": chunk_index,
                            "doc_hash": segment.index_node_hash,
                            "document_id": segment.document_id,
                            "dataset_id": segment.dataset_id,
                        },
                    )
                )

        return documents

    def _retrieve_ids_by_query(self, keyword_table: dict, query: str, k: int = 4):
        keyword_table_handler = JiebaKeywordTableHandler()
        keywords = keyword_table_handler.extract_keywords(query)

        # go through text chunks in order of most matching keywords
        chunk_indices_count: dict[str, int] = defaultdict(int)
        keywords_list = [keyword for keyword in keywords if keyword in set(keyword_table.keys())]
        for keyword in keywords_list:
            for node_id in keyword_table[keyword]:
                chunk_indices_count[node_id] += 1

        sorted_chunk_indices = sorted(
            chunk_indices_count.keys(),
            key=lambda x: chunk_indices_count[x],
            reverse=True,
        )

        return sorted_chunk_indices[:k]

    def _delete_ids_from_keyword_table(self, keyword_table: dict, ids: list[str]) -> dict:
        # get set of ids that correspond to node
        node_idxs_to_delete = set(ids)

        # delete node_idxs from keyword to node idxs mapping
        keywords_to_delete = set()
        for keyword, node_idxs in keyword_table.items():
            if node_idxs_to_delete.intersection(node_idxs):
                keyword_table[keyword] = node_idxs.difference(node_idxs_to_delete)
                if not keyword_table[keyword]:
                    keywords_to_delete.add(keyword)

        for keyword in keywords_to_delete:
            del keyword_table[keyword]

        return keyword_table

    def _save_dataset_keyword_table(self, keyword_table):
        keyword_table_dict = {
            "__type__": "keyword_table",
            "__data__": {"index_id": str(self.dataset.id), "summary": None, "table": keyword_table},
        }
        dataset_keyword_table = self.dataset.dataset_keyword_table
        keyword_data_source_type = dataset_keyword_table.data_source_type
        if keyword_data_source_type == "database":
            dataset_keyword_table.keyword_table = json.dumps(keyword_table_dict, cls=SetEncoder)
            dataset_keyword_table.save()
        else:
            file_key = "keyword_files/" + str(self.dataset.user_id) + "/" + str(self.dataset.id) + ".txt"
            if storage.exists(file_key):
                storage.delete(file_key)
            storage.save(file_key, json.dumps(keyword_table_dict, cls=SetEncoder).encode("utf-8"))

    def _add_text_to_keyword_table(self, keyword_table: dict, id: str, keywords: list[str]) -> dict:
        for keyword in keywords:
            if keyword not in keyword_table:
                keyword_table[keyword] = set()
            keyword_table[keyword].add(id)
        return keyword_table

    def _update_segment_keywords(self, dataset_id: str, node_id: str, keywords: list[str]):
        QuerySet(Paragraph).filter(dataset_id=dataset_id).filter(index_node_id=node_id).update(keywords=keywords)

    def _get_dataset_keyword_table(self) -> Optional[dict]:
        dataset_keyword_table = self.dataset.dataset_keyword_table
        if dataset_keyword_table:
            keyword_table_dict = dataset_keyword_table.keyword_table_dict
            if keyword_table_dict:
                return dict(keyword_table_dict["__data__"]["table"])
        else:
            keyword_data_source_type = ekb_config.KEYWORD_DATA_SOURCE_TYPE
            dataset_keyword_table = DatasetKeywordTable(
                dataset_id=self.dataset.id,
                keyword_table="",
                data_source_type=keyword_data_source_type,
            )
            if keyword_data_source_type == "database":
                dataset_keyword_table.keyword_table = json.dumps(
                    {
                        "__type__": "keyword_table",
                        "__data__": {"index_id": str(self.dataset.id), "summary": None, "table": {}},
                    },
                    cls=SetEncoder,
                )
            dataset_keyword_table.save()

        return {}

class SetEncoder(json.JSONEncoder):
    def default(self, obj):
        if isinstance(obj, set):
            return list(obj)
        return super().default(obj)

