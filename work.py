#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Created on Mon Dec 21 11:08:57 2026

@author: pi
"""

from dataclasses import dataclass, field
from typing import Optional
from time import time

@dataclass
class Work:
    """
    製品を表すクラス。
    将来的にトレーサビリティ機能の実装を予定。
    
    Attributes:
        work_id (int):
            製品ID
        created_at (float):
            制御用の開始時間(monotonic)
        inspection_result (Optional[bool]):
            検査結果、良品ならTrue、不良品ならFalse
        history (list):
            トレーサビリティ用の予約項目
            現在未使用
        created_timestamp (float):
            ダッシュボード表示用の開始時刻(time.time)
        completed_timestamp (Optional[float]):
            ダッシュボード表示用の完了時刻(time.time)
    """
    work_id: int
    created_at: float  # 制御用(monotonic)
    inspection_result: Optional[bool] = None
    history: list = field(default_factory=list)
    created_timestamp: float = field(default_factory=time) # 表示用(time)
    completed_timestamp: Optional[float] = None # 表示用(time)