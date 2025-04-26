# -*- coding: utf-8 -*-
"""
    @project: ekb
    @Author：13560107927
    @file： tools.py
    @date：2025/4/23 星期三 8:54 
    @desc:
"""
import threading
from concurrent.futures import Future
import concurrent
from typing import List

from django.http import StreamingHttpResponse


def to_stream_response_simple(stream_event):
    r = StreamingHttpResponse(
        streaming_content=stream_event,
        content_type='text/event-stream;charset=utf-8',
        charset='utf-8')

    r['Cache-Control'] = 'no-cache'
    return r

class WorkflowNodeFutureManager:
    def __init__(self):
        # 存储所有 Future 对象的线程安全列表
        self._future_list: List[Future] = []
        # 线程锁确保列表操作原子性
        self._lock = threading.Lock()

    def add(self, future: Future) -> None:
        """添加 Future 到管理列表"""
        with self._lock:
            self._future_list.append(future)

    def is_run(self, timeout: float = 0.5) -> bool:
        """检查是否有未完成的任务（包括新添加的任务）"""
        with self._lock:
            # 创建列表副本，避免后续操作中原始列表被修改
            current_futures = self._future_list.copy()
            current_len = len(current_futures)
        try:
            # 仅对当前副本中的任务进行状态检查
            done, not_done = concurrent.futures.wait(current_futures, timeout=timeout)
            if len(not_done) > 0:
                return True
            # 检查是否有新任务加入且未完成
            with self._lock:
                new_futures = self._future_list[current_len:]
            return any(not f.done() for f in new_futures)
        except (ValueError, concurrent.futures.TimeoutError) as e:
            # 处理已知异常（如空列表、超时）
            return True
        except Exception as e:
            # 记录未知异常并返回 False 或抛出，根据业务需求调整
            return False

    def __enter__(self):
        """支持上下文管理器"""
        return self

    def __exit__(self, exc_type, exc_val, exc_tb):
        """自动清理资源"""
        self.wait()

    def wait(self) -> None:
        """阻塞等待所有任务完成"""
        with self._lock:
            current_futures = list(self._future_list)
        # 等待每个任务完成
        for future in current_futures:
            future.result()