#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Created on Thu Dec 17 10:16:39 2026

@author: pi
"""

from time import monotonic

class Blinker:
    def __init__(self, callback_on, callback_off, interval=0.5):
        self.callback_on = callback_on
        self.callback_off = callback_off
        self.interval = interval
        self.is_on = False
        self.is_active = False
        self.deadline = 0
    
    def activate(self, start_on=True):
        self.is_on = start_on
        if self.is_on:
            self.callback_on()
        else:
            self.callback_off()
        self.deadline = monotonic() + self.interval
        self.is_active = True
    
    def deactivate(self):
        self.deadline = 0
        self.is_active = False
    
    def update(self):
        now = monotonic()
        if self.is_active and now >= self.deadline:
            if self.is_on:
                self.callback_off()
                self.is_on = False
            else:
                self.callback_on()
                self.is_on = True
            self.deadline = now + self.interval