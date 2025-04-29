# -*- coding: utf-8 -*-
"""
    @project: ekb
    @Author：13560107927
    @file： exc.py
    @date：2025/4/29 星期二 16:45 
    @desc:
"""
class DocumentExtractorError(ValueError):
    """Base exception for errors related to the DocumentExtractorNode."""


class FileDownloadError(DocumentExtractorError):
    """Exception raised when there's an error downloading a file."""


class UnsupportedFileTypeError(DocumentExtractorError):
    """Exception raised when trying to extract text from an unsupported file type."""


class TextExtractionError(DocumentExtractorError):
    """Exception raised when there's an error during text extraction from a file."""
