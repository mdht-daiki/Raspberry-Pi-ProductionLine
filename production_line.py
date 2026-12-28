#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Created on Mon Dec 21 11:49:21 2026

@author: pi
"""
from enum import Enum, auto
from time import monotonic
from station.loader import Loader
from station.processor import Processor
from station.inspector import Inspector
from station.unloader import Unloader
from station.station import StationState
from work import Work

class ProductionLineState(Enum):
    STOPPED = auto()
    RUNNING = auto()
    STOPPING = auto()
    EMERGENCY = auto()
    FAULT = auto()
    RECOVERED = auto()
    RESUME = auto()

class ProductionLine:
    """
    工場の生産ラインをシミュレートしたクラス
    搬入・加工・検査・搬出それぞれのStationクラスの上位
    """
    def __init__(self):
        self.loader = Loader(1)
        self.processor = Processor(5)
        self.inspector = Inspector(2)
        self.unloader = Unloader(1)
        self.stations = [self.loader, 
                         self.processor, 
                         self.inspector, 
                         self.unloader]
        self.state = ProductionLineState.STOPPED
        
        self.work_counter = 1
        self.last_station_states = {
            "loader": None,
            "processor": None,
            "inspector": None,
            "unloader": None
        }
        self.start_flag = False
    
    def transfer(self, upstream, downstream):
        """内部で次の工程Stationに渡す処理"""
        if upstream.can_release() and downstream.can_accept():
            work = upstream.release()
            downstream.accept(work)
    
    def start_new_work(self):
        """新しい製品Workを流し込む"""
        if self.loader.can_accept():
            work = Work(work_id=self.work_counter, created_at=monotonic())
            self.work_counter += 1
            self.loader.accept(work)
    
    def unload(self):
        """処理完了したWorkを取り出す"""
        if self.unloader.can_release():
            work = self.unloader.release()
            return work
        return None
    
    def update(self, now):
        """
        メインループ
        NOTE: station statesの変更は必ずこの中に集約し、他でやらないこと
        """
        self.last_station_states = {
            "loader": self.loader.state,
            "processor": self.processor.state,
            "inspector": self.inspector.state,
            "unloader": self.unloader.state
        }
        completed = None
        
        if self.state == ProductionLineState.EMERGENCY:
            for station in self.stations:
                station.pause(now)
        elif self.state == ProductionLineState.RECOVERED:
            for station in self.stations:
                station.recover()
        elif self.state == ProductionLineState.RESUME:
            self.state = ProductionLineState.RUNNING
            for station in self.stations:
                station.resume(now)
        elif (self.state == ProductionLineState.RUNNING
            or self.state == ProductionLineState.STOPPING):
            for station in self.stations:
                station.update(now)
            
            completed = self.unload()
            
            # 下流工程から順に搬送判定することで、
            # 同一tick内で空いたStationを上流工程が利用できる。
            self.transfer(self.inspector, self.unloader)
            self.transfer(self.processor, self.inspector)
            self.transfer(self.loader, self.processor)
            
            if self.state == ProductionLineState.RUNNING:
                self.start_new_work()
            if (self.state == ProductionLineState.STOPPING
                and self.loader.state == StationState.IDLE
                and self.processor.state == StationState.IDLE
                and self.inspector.state == StationState.IDLE
                and self.unloader.state == StationState.IDLE):
                self.state = ProductionLineState.STOPPED
        if completed is not None:
            return completed
        else:
            return None
    
    def get_changed_station_states(self):
        """今回のupdateでstationStateが変わったものだけ返す"""
        return {
            "loader": (self.loader.state
                       if self.loader.state != self.last_station_states["loader"]
                       else None),
            "processor": (self.processor.state
                          if self.processor.state != self.last_station_states["processor"]
                          else None),
            "inspector": (self.inspector.state
                          if self.inspector.state != self.last_station_states["inspector"]
                          else None),
            "unloader": (self.unloader.state
                         if self.unloader.state != self.last_station_states["unloader"]
                         else None)
        }
    
    def get_state(self):
        return self.state
    
    def start(self, now):
        if self.state == ProductionLineState.STOPPED:
            self.state = ProductionLineState.RUNNING
        elif self.state == ProductionLineState.RECOVERED:
            self.state = ProductionLineState.RESUME
    
    def stop(self):
        if self.state == ProductionLineState.RUNNING:
            self.state = ProductionLineState.STOPPING
    
    def error(self, now):
        self.state = ProductionLineState.EMERGENCY
    
    def recover(self):
        if self.state == ProductionLineState.EMERGENCY:
            self.state = ProductionLineState.RECOVERED
        