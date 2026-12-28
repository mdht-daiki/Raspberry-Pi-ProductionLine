#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Created on Fri Dec 25 14:37:09 2026

@author: pi
"""

class FakeClock:
    def __init__(self, initial_time=100.0):
        self.now = initial_time
    
    def monotonic(self):
        return self.now
    
    def advance(self, seconds):
        self.now += seconds
        return self.now