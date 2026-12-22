#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Created on Wed Dec 16 11:42:40 2026

@author: pi
"""

from time import monotonic

class Debouncer:
    def __init__(self, init_state, time_=0.02):
        self.time_ = time_
        
        self.raw_state = init_state
        self.stable_state = self.raw_state
        self.last_change = monotonic()
    
    def update(self, input_):
        now = monotonic()
        if input_ != self.raw_state:
            self.raw_state = input_
            self.last_change = now
        
        elif now - self.last_change >= self.time_:
            if self.stable_state != self.raw_state:
                self.stable_state = self.raw_state
        return self.stable_state