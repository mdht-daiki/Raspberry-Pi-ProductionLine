#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Created on Mon Dec 21 11:01:51 2026

@author: pi
"""

from enum import Enum, auto
from time import monotonic

class StationState(Enum):
    IDLE = auto()
    PROCESSING = auto()
    COMPLETE = auto()
    ERROR = auto()

class Station:
    """
    搬入・加工・検査・搬出などの各工程を表す基底クラス
    
    Attributes:
        process_time (int):
            その処理にかかる時間
        state (StationState):
            現在の工程の状態
        work (Work):
            処理している製品
        started_at (float):
            工程の開始時間
        accumulated_elapsed_time (float):
            緊急停止までに処理していた時間
            緊急停止時に記録される
    
    """
    def __init__(self, process_time):
        self.process_time = process_time
        self.state = StationState.IDLE
        self.work = None
        self.started_at = None
        self.accumulated_elapsed_time = 0
    
    def can_accept(self):
        return (
            self.state == StationState.IDLE
            and self.work is None
        )
    
    def accept(self, work):
        if not self.can_accept():
            raise RuntimeError("Station is occupied")
        self.work = work
        self.started_at = monotonic()
        self.state = StationState.PROCESSING
    
    def update(self, now):
        """メインループ"""
        if self.state == StationState.PROCESSING:
            elapsed = self.accumulated_elapsed_time + now - self.started_at
            if elapsed >= self.process_time:
                self.on_process_complete()
                self.state = StationState.COMPLETE
    
    def can_release(self):
        return (
            self.state == StationState.COMPLETE
            and self.work is not None
        )
        
    def release(self):
        if not self.can_release():
            raise RuntimeError("Work is not ready")
        work = self.work
        self.work = None
        self.started_at = None
        self.state = StationState.IDLE
        self.accumulated_elapsed_time = 0
        return work
    
    def on_process_complete(self):
        pass
    
    def pause(self, now):
        if self.state != StationState.IDLE and self.state != StationState.ERROR:
            self.state = StationState.ERROR
            self.accumulated_elapsed_time += now - self.started_at
    
    def recover(self):
        if self.state == StationState.ERROR:
            self.state = StationState.IDLE
    
    def resume(self, now):
        if (self.state == StationState.IDLE
            and self.accumulated_elapsed_time != 0):
            self.started_at = now
            self.state = StationState.PROCESSING
    
    def get_elapsed_time(self, now):
        if self.work is None:
            return 0.0
        
        if self.state == StationState.COMPLETE:
            return self.process_time
        
        elapsed = self.accumulated_elapsed_time
        
        if self.state == StationState.PROCESSING:
            elapsed += now - self.started_at
        
        return max(0.0, min(elapsed, self.process_time))
    
    def get_progress(self, now):
        if self.process_time <= 0:
            return 0.0
        return self.get_elapsed_time(now) / self.process_time * 100