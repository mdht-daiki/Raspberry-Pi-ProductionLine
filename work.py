#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Created on Mon Dec 21 11:08:57 2026

@author: pi
"""

from dataclasses import dataclass, field
from typing import Optional

@dataclass
class Work:
    work_id: int
    created_at: float
    inspection_result: Optional[bool] = None
    history: list = field(default_factory=list)