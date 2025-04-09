# -*- coding: utf-8 -*-
"""
    @project: ekb
    @Author：13560107927
    @file： text_util.py
    @date：2025/4/7 星期一 9:23 
    @desc:
"""

import re
from hashlib import sha256

def generate_text_hash(text: str) -> str:
    hash_text = str(text) + "None"
    return sha256(hash_text.encode()).hexdigest()

def remove_leading_symbols(text: str) -> str:
    """
    Remove leading punctuation or symbols from the given text.

    Args:
        text (str): The input text to process.

    Returns:
        str: The text with leading punctuation or symbols removed.
    """
    # Match Unicode ranges for punctuation and symbols
    # FIXME this pattern is confused quick fix for #11868 maybe refactor it later
    pattern = r"^[\u2000-\u206F\u2E00-\u2E7F\u3000-\u303F!\"#$%&'()*+,./:;<=>?@^_`~]+"
    return re.sub(pattern, "", text)