#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Created on Mon Dec 21 09:45:49 2026

@author: pi
"""

from hardware.led import LED
from hardware.blinker import Blinker
from hardware.color_led import ColorLED
from hardware.my_switch.Switch import Switch
from station.station import StationState
from production_line import ProductionLineState
from typing import List

class HardwareController:
    """
    Raspberry Pi基板とGUIシミュレータで入出力を共通化するための
    ハードウェア抽象化レイヤー(HAL)
    
    Attributes:
        backend:
            backend = RealBackendなら基板
            backend = SimBackendならGUI
        gpio:
            I/O出力(LED, OLED)用の共通GPIO
        led1:
        led2:
        led3:
        led4:
            赤色単色LED。
            左から順にLoader、Processor、Inspector、Unloaderの状態を表す
        led5:
            カラーLED
            ProductionLineStateを表す
        led6:
            カラーLED
            Inspection結果を表す
        oled:
            ステータス表示用のOLED
        buzzer:
            ブザー。現在未使用
        sw1:
            スイッチ。開始ボタン
        sw2:
            スイッチ。停止ボタン
        sw3:
            スイッチ。緊急停止ボタン
        sw4:
            スイッチ。アラート解除ボタン
        blinker_list (dict):
            led点滅モジュールの辞書
        last_screen (dict):
            OLED画面表示用の過去データ履歴
    """
    def __init__(self, pins, backend=None):
        if backend is None:
            from hardware.real_backend import RealBackend
            backend = RealBackend()
        self.backend = backend
        self.gpio = backend.input_gpio
        output_gpio = backend.output_gpio
        self.led1 = LED(pins["LED1"], gpio=output_gpio)
        self.led2 = LED(pins["LED2"], gpio=output_gpio)
        self.led3 = LED(pins["LED3"], gpio=output_gpio)
        self.led4 = LED(pins["LED4"], gpio=output_gpio)
        self.led_list = [None, self.led1, self.led2, self.led3, self.led4]
        
        self.led5 = ColorLED(*pins["LED5"], gpio=output_gpio)
        self.led6 = ColorLED(*pins["LED6"], gpio=output_gpio)
        
        self.oled = backend.oled
        self.oled.setup()
        
        self.buzzer = backend.buzzer
        
        self.sw1 = Switch(self.gpio, pins["SW1"])
        self.sw2 = Switch(self.gpio, pins["SW2"])
        self.sw3 = Switch(self.gpio, pins["SW3"])
        self.sw4 = Switch(self.gpio, pins["SW4"])
        
        # TODO: 名前と実態を揃える
        self.blinker_list = {1: None, 2: None, 3: None, 4: None}
        
        
        self.last_screen = {
            "production_line_state": None,
            "states": {
                "loader": StationState.IDLE,
                "processor": StationState.IDLE,
                "inspector": StationState.IDLE,
                "unloader": StationState.IDLE
            },
            "pass": 0,
            "fail": 0
        }
        
    def update(self) -> None:
        """点滅するLEDと各種スイッチの状態を更新"""
        for blinker in self.blinker_list.values():
            if blinker is not None:
                blinker.update()
        self.sw1.update()
        self.sw2.update()
        self.sw3.update()
        self.sw4.update()
        
    
    def get_switch_state(self) -> List[bool]:
        """現時点で押されていればTrue、押されていなければFalse
        just_pressedだとデバッグが難しいためis_pressedに変えている
        """
        return [sw.is_pressed() 
                for sw in [self.sw1, self.sw2, self.sw3, self.sw4]]
    
    def add_blinker(self, led_num, freq) -> None:
        interval = 1.0 / (2 * freq)
        blinker = Blinker(
            self.led_list[led_num].set_,
            self.led_list[led_num].clear,
            interval
        )
        blinker.activate(start_on=False)
        self.blinker_list[led_num] = blinker
    
    def clear_blinker(self, led_num) -> None:
        self.blinker_list[led_num] = None
    
    def render_led(self, states) -> None:
        """LED4つに対してstatesを反映させる"""
        self.render_station_led(self.led1, 1, states["loader"])
        self.render_station_led(self.led2, 2, states["processor"])
        self.render_station_led(self.led3, 3, states["inspector"])
        self.render_station_led(self.led4, 4, states["unloader"])
    
    def render_station_led(self, led, led_num, state) -> None:
        """個別のLEDにStationStateを反映させる"""
        if state == StationState.IDLE:
            self.clear_blinker(led_num)
            led.clear()
        elif state == StationState.PROCESSING:
            self.clear_blinker(led_num)
            led.set_()
        elif state == StationState.COMPLETE:
            self.add_blinker(led_num, 1)
        elif state == StationState.ERROR:
            self.add_blinker(led_num, 4)
    
    def render_line_led(self, production_line_state) -> None:
        if production_line_state == ProductionLineState.STOPPED:
            self.led5.turn_blue()
        elif production_line_state == ProductionLineState.RUNNING:
            self.led5.turn_green()
        elif production_line_state == ProductionLineState.STOPPING:
            self.led5.turn_yellow()
    
    def render_inspection_led(self, work) -> None:
        if work.inspection_result:
            self.led6.turn_green()
        else:
            self.led6.turn_red()
    
    def render_screen(self, 
                      production_line_state, 
                      states, 
                      count_pass, 
                      count_fail) -> None:
        """
        OLED画面に情報を表示する。
        Args:
            production_line_state: ProductionLineの状態
            states: 各Stationの状態のリスト
            count_pass: 完了したWorkのうち検査結果が合格のものの数
            count_fail: 完了したWorkのうち検査結果が不合格のものの数
        """
        # 前回と変わってなければ引数はNoneなので、last_screenを参照する
        l = (states["loader"] 
             if states["loader"] is not None 
             else self.last_screen["states"]["loader"])
        p = (states["processor"] 
             if states["processor"] is not None 
             else self.last_screen["states"]["processor"])
        i = (states["inspector"] 
             if states["inspector"] is not None 
             else self.last_screen["states"]["inspector"])
        u = (states["unloader"] 
             if states["unloader"] is not None 
             else self.last_screen["states"]["unloader"])
        
        # 過去の表示パラメータと完全に重複していればスキップ
        if (production_line_state == self.last_screen["production_line_state"]
            and l == self.last_screen["states"]["loader"]
            and p == self.last_screen["states"]["processor"]
            and i == self.last_screen["states"]["inspector"]
            and u == self.last_screen["states"]["unloader"]
            and count_pass == self.last_screen["pass"]
            and count_fail == self.last_screen["fail"]):
            return
        
        def get_state_text(state):
            if state == StationState.IDLE:
                return "IDLE "
            elif state == StationState.PROCESSING:
                return "RUN  "
            elif state == StationState.COMPLETE:
                return "WAIT "
            elif state == StationState.ERROR:
                return "ERR  "

        self.oled.clear_image()
        self.oled.draw_text(0,  0, f"LINE: {production_line_state.name}", font_size=10)
        self.oled.draw_text(0, 10, "LD   PR   IN   UL   ", font_size=10)
        text = "".join([get_state_text(state) for state in [l, p, i, u]])
        self.oled.draw_text(0, 20, text, font_size=10)
        self.oled.draw_text(0, 30, f"TOTAL: {count_pass + count_fail: 05d}", font_size=10)
        self.oled.draw_text(0, 40, f"PASS : {count_pass: 05d}", font_size=10)
        self.oled.draw_text(0, 50, f"FAIL : {count_fail: 05d}", font_size=10)
        self.oled.show()
        
        # 次回更新時に参照できるようにlast_screenを更新
        self.last_screen["production_line_state"] = production_line_state
        self.last_screen["states"]["loader"] = l
        self.last_screen["states"]["processor"] = p
        self.last_screen["states"]["inspector"] = i
        self.last_screen["states"]["unloader"] = u
        self.last_screen["pass"] = count_pass
        self.last_screen["fail"] = count_fail

    def cleanup(self):
        self.led1.clear()
        self.led2.clear()
        self.led3.clear()
        self.led4.clear()
        
        self.led5.off()
        self.led6.off()
        
        self.oled.clear()
        
        self.buzzer.stop()
        
        self.backend.cleanup()