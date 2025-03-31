# -*- coding: utf-8 -*-
"""
    @project: ekb
    @Author：13560107927
    @file： gpt2_tokenzier.py
    @date：2025/3/30 星期日 22:24 
    @desc:
"""
class TokenizerManage:
    tokenizer = None

    @staticmethod
    def get_tokenizer():
        from transformers import GPT2TokenizerFast
        if TokenizerManage.tokenizer is None:
            TokenizerManage.tokenizer = GPT2TokenizerFast.from_pretrained(
                '/root/autodl-tmp/maxkb/models/gpt2',
                cache_dir="/root/autodl-tmp/maxkb/models",
                local_files_only=True,
                resume_download=False,
                force_download=False)
        return TokenizerManage.tokenizer