#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Created on Thu Dec 24 11:05:05 2026

@author: pi
"""

from threading import Lock
from copy import deepcopy


class StatusStore:
    def __init__(self):
        self._lock = Lock()
        self._status = {}
        
    def publish(self, status):
        with self._lock:
            self._status = status
    
    def get_status(self):
        with self._lock:
            status = self._status
        
        return deepcopy(status)