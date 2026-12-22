#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Created on Mon Dec 21 11:45:51 2026

@author: pi
"""

import random
from .station import Station

class Inspector(Station):
    def __init(self, process_time=2):
        super().__init__(process_time)
    
    def on_process_complete(self):
        self.work.inspection_result = (
            random.random() < 0.95
        )