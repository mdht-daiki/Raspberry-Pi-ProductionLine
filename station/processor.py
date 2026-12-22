#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Created on Mon Dec 21 11:42:36 2026

@author: pi
"""

from .station import Station

class Processor(Station):
    def __init(self, process_time=5):
        super().__init__(process_time)