#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Created on Wed Dec 16 12:37:40 2026

@author: pi
"""

from time import monotonic

class InputManager:
    
    def __init__(self, switches, groups, combo_time=0.050):
        self.switches = switches
        self.groups = groups
        self.combo_time = combo_time
        self.pending = {}
    
    def update(self):
        events = []
        
        # 1. 各スイッチの更新
        for sw in self.switches:
            sw.update()
            if sw.just_pressed():
                self.pending[sw] = sw.get_pressed_at()
        
        now = monotonic()
        
        # 2. 同時押しグループの更新
        for group in self.groups:
            group.update()
        
        # 3. 同時押し優先判定
        for group in self.groups:
            if not group.just_pressed():
                continue
            members = group.switches
            if not all(sw in self.pending for sw in members):
                continue
            times = [self.pending[sw] for sw in members]
            if max(times) - min(times) <= self.combo_time:
                events.append(("COMBO", group))
                for sw in members:
                    self.pending.pop(sw, None)
        
        # 4. 保留期限が終了した単押しを確定
        for sw, pressed_at in list(self.pending.items()):
            if now - pressed_at >= self.combo_time:
                events.append(("SINGLE", sw))
                del self.pending[sw]
        
        return events

if __name__ == "__main__":
    from MyGPIO.GPIO import MyGPIO
    from MyGPIO.Switch import Switch
    from MyGPIO.SwitchGroup import SwitchGroup
    
    gpio = MyGPIO()
    
    sw1 = Switch(gpio, 4)
    sw2 = Switch(gpio, 17)
    sw3 = Switch(gpio, 5)
    sw4 = Switch(gpio, 6)
    
    group1 = SwitchGroup(sw1, sw2)
    group2 = SwitchGroup(sw3, sw4)
    
    manager = InputManager(
        switches=[sw1, sw2, sw3, sw4],
        groups=[group1, group2],
        combo_time=0.050
    )
    
    try:
        while True:
            for event_type, target in manager.update():
                if event_type == "SINGLE":
                    if target is sw1:
                        print("SW1")
                    elif target is sw2:
                        print("SW2")
                    elif target is sw3:
                        print("SW3")
                    elif target is sw4:
                        print("SW4")
                elif event_type == "COMBO":
                    if target is group1:
                        print("SW1+SW2")
                    elif target is group2:
                        print("SW3+SW4")
    except KeyboardInterrupt:
        pass
    finally:
        gpio.cleanup()
                    