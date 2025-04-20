# -*- coding: utf-8 -*-
"""
    @project: ekb
    @Author：13560107927
    @file： indexing_runner.py
    @date：2025/4/7 星期一 10:09 
    @desc:
"""
import concurrent.futures
import datetime
import logging
import threading
import time
from typing import cast, Optional

from django.db.models import QuerySet
from sqlalchemy.orm.exc import ObjectDeletedError

from core.errors.error import ProviderTokenNotInitError
from core.model_manager import ModelManager
from core.models_provider.entities.model_entities import ModelType
from core.rag.datasource.keyword.keyword_factory import Keyword
from core.rag.docstore.dataset_docstore import DatasetDocumentStore
from core.rag.extractor.entity.extract_setting import ExtractSetting
from core.rag.index_processor.constant.index_type import IndexType
from core.rag.index_processor.index_processor_base import BaseIndexProcessor
from core.rag.index_processor.index_processor_factory import IndexProcessorFactory
from core.rag.models.document import Document, ChildDocument
from core.utils.text_util import generate_text_hash
from dataset.models.data_set import Document as DatasetDocument, Type, Dataset, DatasetProcessRule, Paragraph, \
    ParagraphChild
from extensions.ext_storage import storage
from setting.models.model import Model


class IndexingRunner:
    def __init__(self):
        self.storage = storage
        self.model_manager = ModelManager()

    def run(self, dataset_documents: list[DatasetDocument]):
        """Run the indexing process."""
        for dataset_document in dataset_documents:
            try:
                # get dataset
                dataset = Dataset.objects.filter(id=dataset_document.dataset_id).first()
                if not dataset:
                    raise ValueError("no dataset found")
                print(f"1------dataset: {dataset}")

                # get the process rule
                processing_rule = (
                    DatasetProcessRule.objects.filter(id=dataset_document.dataset_process_rule_id).first()
                )
                if not processing_rule:
                    raise ValueError("no process rule found")
                print(f"2------processing_rule: {processing_rule.to_dict()}")
                index_processor = IndexProcessorFactory(dataset_document.doc_form).init_index_processor()
                print(f"3------index_processor: {index_processor}")
                # extract
                text_docs = self._extract(index_processor, dataset_document, processing_rule.to_dict()["mode"])

                # transform
                documents = self._transform(index_processor, dataset, text_docs, dataset_document.doc_language, processing_rule.to_dict())

                # save segment
                self._load_segments(dataset, dataset_document, documents)

                # load
                self._load(
                    index_processor=index_processor,
                    dataset=dataset,
                    dataset_document=dataset_document,
                    documents=documents,
                )
            except DocumentIsPausedError:
                raise DocumentIsPausedError("Document paused, document id: {}".format(dataset_document.id))
            except ProviderTokenNotInitError as e:
                dataset_document.indexing_status = "error"
                dataset_document.error = str(e.description)
                dataset_document.stopped_at = datetime.datetime.now(datetime.UTC).replace(tzinfo=None)
                dataset_document.save()
            except ObjectDeletedError:
                logging.warning("Document deleted, document id: {}".format(dataset_document.id))
            except Exception as e:
                logging.exception("consume document failed")
                dataset_document.indexing_status = "error"
                dataset_document.error = str(e)
                dataset_document.stopped_at = datetime.datetime.now(datetime.UTC).replace(tzinfo=None)
                dataset_document.save()

    def run_in_splitting_status(self, dataset_document: DatasetDocument):
        """Run the indexing process when the index_status is splitting."""
        try:
            # get dataset
            dataset = Dataset.objects.filter(id=dataset_document.dataset_id).first()

            if not dataset:
                raise ValueError("no dataset found")

            # get exist document_segment list and delete
            document_segments = Paragraph.objects.filter(
                dataset_id=dataset.id, document_id=dataset_document.id
            ).all()

            for document_segment in document_segments:
                document_segment.delete()
                if dataset_document.doc_form == IndexType.PARENT_CHILD_INDEX:
                    # delete child chunks
                    ParagraphChild.objects.filter(segment_id=document_segment.id).delete()
            # get the process rule
            processing_rule = (
                DatasetProcessRule.objects
                .filter(id=dataset_document.dataset_process_rule_id)
                .first()
            )
            if not processing_rule:
                raise ValueError("no process rule found")

            index_type = dataset_document.doc_form
            index_processor = IndexProcessorFactory(index_type).init_index_processor()
            # extract
            text_docs = self._extract(index_processor, dataset_document, processing_rule.to_dict()["mode"])

            # transform
            documents = self._transform(index_processor, dataset, text_docs, dataset_document.doc_language, processing_rule.to_dict())
            # save segment
            self._load_segments(dataset, dataset_document, documents)

            # load
            self._load(
                index_processor=index_processor,
                dataset=dataset,
                dataset_document=dataset_document,
                documents=documents,
            )
        except DocumentIsPausedError:
            raise DocumentIsPausedError("Document paused, document id: {}".format(dataset_document.id))
        except ProviderTokenNotInitError as e:
            dataset_document.indexing_status = "error"
            dataset_document.error = str(e.description)
            dataset_document.stopped_at = datetime.datetime.now(datetime.UTC).replace(tzinfo=None)
            dataset_document.save()
        except Exception as e:
            logging.exception("consume document failed")
            dataset_document.indexing_status = "error"
            dataset_document.error = str(e)
            dataset_document.stopped_at = datetime.datetime.now(datetime.UTC).replace(tzinfo=None)
            dataset_document.save()

    def run_in_indexing_status(self, dataset_document: DatasetDocument):
        """Run the indexing process when the index_status is indexing."""
        try:
            # get dataset
            dataset = Dataset.objects.filter(id=dataset_document.dataset_id).first()

            if not dataset:
                raise ValueError("no dataset found")

            # get exist document_segment list and delete
            document_segments = Paragraph.objects.filter(
                dataset_id=dataset.id, document_id=dataset_document.id
            ).all()

            documents = []
            if document_segments:
                for document_segment in document_segments:
                    # transform segment to node
                    if document_segment.status != "completed":
                        document = Document(
                            page_content=document_segment.content,
                            metadata={
                                "doc_id": document_segment.index_node_id,
                                "doc_hash": document_segment.index_node_hash,
                                "document_id": document_segment.document_id,
                                "dataset_id": document_segment.dataset_id,
                            },
                        )
                        if dataset_document.doc_form == IndexType.PARENT_CHILD_INDEX:
                            child_chunks = document_segment.get_child_chunks()
                            if child_chunks:
                                child_documents = []
                                for child_chunk in child_chunks:
                                    child_document = ChildDocument(
                                        page_content=child_chunk.content,
                                        metadata={
                                            "doc_id": child_chunk.index_node_id,
                                            "doc_hash": child_chunk.index_node_hash,
                                            "document_id": document_segment.document_id,
                                            "dataset_id": document_segment.dataset_id,
                                        },
                                    )
                                    child_documents.append(child_document)
                                document.children = child_documents
                        documents.append(document)

            # build index
            # get the process rule
            # processing_rule = (
            #     db.session.query(DatasetProcessRule)
            #     .filter(DatasetProcessRule.id == dataset_document.dataset_process_rule_id)
            #     .first()
            # )

            index_type = dataset_document.doc_form
            index_processor = IndexProcessorFactory(index_type).init_index_processor()
            self._load(
                index_processor=index_processor, dataset=dataset, dataset_document=dataset_document, documents=documents
            )
        except DocumentIsPausedError:
            raise DocumentIsPausedError("Document paused, document id: {}".format(dataset_document.id))
        except ProviderTokenNotInitError as e:
            dataset_document.indexing_status = "error"
            dataset_document.error = str(e.description)
            dataset_document.stopped_at = datetime.datetime.now(datetime.UTC).replace(tzinfo=None)
            dataset_document.save()
        except Exception as e:
            logging.exception("consume document failed")
            dataset_document.indexing_status = "error"
            dataset_document.error = str(e)
            dataset_document.stopped_at = datetime.datetime.now(datetime.UTC).replace(tzinfo=None)
            dataset_document.save()


    def _extract(
        self, index_processor: BaseIndexProcessor, dataset_document: DatasetDocument, process_rule_mode: str
    ) -> list[Document]:
        print(f"4------process_rule_mode: {process_rule_mode}")
        # load file
        if dataset_document.type not in {Type.base, Type.web, Type.lark, Type.yuque}:
            return []

        data_source_info = dataset_document.data_source_info_dict
        print(f"5------data_source_info: {data_source_info}")
        text_docs = []
        if dataset_document.type == Type.base:
            if not data_source_info or "upload_file_id" not in data_source_info:
                raise ValueError("no upload file found")

            file_detail = dataset_document.data_source_detail_dict
            print(f"6------file_detail: {file_detail}")
            if file_detail:
                extract_setting = ExtractSetting(
                    datasource_type="upload_file", document_model=dataset_document.doc_form,
                    upload_file_key=file_detail['key'], upload_file_user_id=file_detail['user_id']
                )
                print(f"7------extract_setting: {extract_setting}")
                text_docs = index_processor.extract(extract_setting, process_rule_mode=process_rule_mode)
        elif dataset_document.type == Type.web:
            # TODO
            pass
        elif dataset_document.type == Type.lark:
            # TODO
            pass
        elif dataset_document.type == Type.yuque:
            # TODO
            pass
        # update document status to splitting
        self._update_document_index_status(
            document_id=str(dataset_document.id),
            after_indexing_status="splitting",
            extra_update_params={
                "char_length": sum(len(text_doc.page_content) for text_doc in text_docs),
                "parsing_completed_at": datetime.datetime.now(datetime.UTC).replace(tzinfo=None),
            },
        )
        # replace doc id to document model id
        text_docs = cast(list[Document], text_docs)
        for text_doc in text_docs:
            if text_doc.metadata is not None:
                text_doc.metadata["document_id"] = str(dataset_document.id)
                text_doc.metadata["dataset_id"] = str(dataset_document.dataset_id)
        return text_docs

    def _transform(
        self,
        index_processor: BaseIndexProcessor,
        dataset: Dataset,
        text_docs: list[Document],
        doc_language: str,
        process_rule: dict,
    ) -> list[Document]:
        # get embedding model instance
        embedding_model_instance = None
        if dataset.embedding_mode_id:
            model = Model.objects.filter(id=dataset.embedding_mode_id).first()
            if model:
                embedding_model_instance = self.model_manager.get_model_instance(
                    user_id=str(dataset.user_id),
                    provider=model.provider,
                    model_type=ModelType.EMBEDDING.name,
                    model_name=model.model_name,
                )
        if not embedding_model_instance:
            embedding_model_instance = self.model_manager.get_model_instance(
                user_id=str(dataset.user_id),
                model_type=ModelType.EMBEDDING.name,
            )

        documents = index_processor.transform(
            text_docs,
            embedding_model_instance=embedding_model_instance,
            process_rule=process_rule,
            user_id=dataset.user_id,
            doc_language=doc_language,
        )

        return documents

    def _load_segments(self, dataset, dataset_document, documents):
        # save node to document segment
        doc_store = DatasetDocumentStore(
            dataset=dataset, user_id=dataset_document.user_id, document_id=dataset_document.id
        )

        # add document segments
        doc_store.add_documents(docs=documents, save_child=dataset_document.doc_form == IndexType.PARENT_CHILD_INDEX)

        # update document status to indexing
        cur_time = datetime.datetime.now(datetime.UTC).replace(tzinfo=None)
        self._update_document_index_status(
            document_id=dataset_document.id,
            after_indexing_status="indexing",
            extra_update_params={
                "cleaning_completed_at": cur_time,
                "splitting_completed_at": cur_time,
            },
        )

        # update segment status to indexing
        self._update_segments_by_document(
            dataset_document_id=dataset_document.id,
            update_params={
                "status": "indexing",
                "indexing_at": datetime.datetime.now(datetime.UTC).replace(tzinfo=None),
            },
        )

    def _load(
        self,
        index_processor: BaseIndexProcessor,
        dataset: Dataset,
        dataset_document: DatasetDocument,
        documents: list[Document],
    ) -> None:
        """
        insert index and update document/segment status to completed
        """
        # get embedding model instance
        embedding_model_instance = None
        if dataset.embedding_mode_id:
            model = Model.objects.filter(id=dataset.embedding_mode_id).first()
            if model:
                embedding_model_instance = self.model_manager.get_model_instance(
                    user_id=str(dataset.user_id),
                    provider=model.provider,
                    model_type=ModelType.EMBEDDING.name,
                    model_name=model.model_name,
                )
        if not embedding_model_instance:
            embedding_model_instance = self.model_manager.get_model_instance(
                user_id=str(dataset.user_id),
                model_type=ModelType.EMBEDDING.name,
            )

        # chunk nodes by chunk size
        indexing_start_at = time.perf_counter()
        tokens = 0
        if dataset_document.doc_form != IndexType.PARENT_CHILD_INDEX:
            # create keyword index
            create_keyword_thread = threading.Thread(
                target=self._process_keyword_index,
                args=(dataset.id, dataset_document.id, documents),  # type: ignore
            )
            create_keyword_thread.start()

        max_workers = 10
        with concurrent.futures.ThreadPoolExecutor(max_workers=max_workers) as executor:
            futures = []
            # Distribute documents into multiple groups based on the hash values of page_content
            # This is done to prevent multiple threads from processing the same document,
            # Thereby avoiding potential database insertion deadlocks
            document_groups: list[list[Document]] = [[] for _ in range(max_workers)]
            for document in documents:
                hash = generate_text_hash(document.page_content)
                group_index = int(hash, 16) % max_workers
                document_groups[group_index].append(document)
            for chunk_documents in document_groups:
                if len(chunk_documents) == 0:
                    continue
                futures.append(
                    executor.submit(
                        self._process_chunk,
                        index_processor,
                        chunk_documents,
                        dataset,
                        dataset_document,
                        embedding_model_instance,
                    )
                )

            for future in futures:
                tokens += future.result()
        if dataset_document.doc_form != IndexType.PARENT_CHILD_INDEX:
            create_keyword_thread.join()
        indexing_end_at = time.perf_counter()

        # update document status to completed
        self._update_document_index_status(
            document_id=str(dataset_document.id),
            after_indexing_status="completed",
            extra_update_params={
                "tokens": tokens,
                "completed_at": datetime.datetime.now(datetime.UTC).replace(tzinfo=None),
                "indexing_latency": indexing_end_at - indexing_start_at,
                "error": None,
            },
        )

    @staticmethod
    def _process_keyword_index(dataset_id, document_id, documents):
        dataset = QuerySet(Dataset).filter(id=dataset_id).first()
        if not dataset:
            raise ValueError("no dataset found")
        keyword = Keyword(dataset)
        keyword.create(documents)
        document_ids = [document.metadata["doc_id"] for document in documents]
        QuerySet(Paragraph).filter(
            document_id=document_id
        ).filter(
            dataset_id=dataset_id
        ).filter(
            index_node_id__in=document_ids
        ).filter(
            status="indexing"
        ).update(
            status="completed",
            is_active=True,
            completed_at=datetime.datetime.now(datetime.UTC).replace(tzinfo=None),
        )

    def _process_chunk(
            self, index_processor, chunk_documents, dataset, dataset_document, embedding_model_instance
    ):
        # TODO check document is paused
        # self._check_document_paused_status(dataset_document.id)

        tokens = 0
        if embedding_model_instance:
            page_content_list = [document.page_content for document in chunk_documents]
            tokens += sum(embedding_model_instance.get_text_embedding_num_tokens(page_content_list))

        # load index
        index_processor.load(dataset, chunk_documents, with_keywords=False)

        document_ids = [document.metadata["doc_id"] for document in chunk_documents]

        QuerySet(Paragraph).filter(
            document_id=dataset_document.id
        ).filter(
            dataset_id=dataset.id
        ).filter(
            index_node_id__in=document_ids
        ).filter(
            status="indexing"
        ).update(
            status="completed",
            is_active=True,
            completed_at=datetime.datetime.now(datetime.UTC).replace(tzinfo=None),
        )

        return tokens

    @staticmethod
    def _update_document_index_status(
            document_id: str, after_indexing_status: str, extra_update_params: Optional[dict] = None
    ) -> None:
        """
        Update the document indexing status.
        """
        count = QuerySet(DatasetDocument).filter(id=document_id, is_paused=True).count()
        if count > 0:
            raise DocumentIsPausedError()
        document = QuerySet(DatasetDocument).filter(id=document_id).first()
        if not document:
            raise DocumentIsDeletedPausedError()
        update_params = {"indexing_status": after_indexing_status}
        if extra_update_params:
            update_params.update(extra_update_params)
        print(f"update_params: {update_params}")
        QuerySet(DatasetDocument).filter(id=document_id).update(**update_params)

    @staticmethod
    def _update_segments_by_document(dataset_document_id: str, update_params: dict) -> None:
        """
        Update the document segment by document id.
        """
        QuerySet(Paragraph).filter(document_id=dataset_document_id).update(**update_params)

class DocumentIsPausedError(Exception):
    pass


class DocumentIsDeletedPausedError(Exception):
    pass