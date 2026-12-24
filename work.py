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
    work_id: int
    created_at: float  # 制御用(monotonic)
    inspection_result: Optional[bool] = None
    history: list = field(default_factory=list)
    created_timestamp: float = field(default_factory=time) # 表示用(time)
    completed_timestamp: Optional[float] = None # 表示用(time)