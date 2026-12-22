#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Created on Wed Dec 16 10:03:20 2026

@author: pi
"""

class SwitchGroup:
    def __init__(self, *switches):
        if len(switches) < 2:
            raise ValueError("At least two switches required")
            
        self.switches = switches
        self.state = False
        self.prev_state = False
        self.simultaneous = False
    
    def update(self):
        self.prev_state = self.state
        
        self.state = all(sw.is_pressed() for sw in self.switches)
        if self.state:
            times = [sw.get_pressed_at() for sw in self.switches]
            time_diff = max(times) - min(times)
            self.simultaneous = time_diff <= 0.050
        else:
            self.simultaneous = False
            
    def is_pressed(self):
        return self.state
    
    def just_pressed(self):
        return self.state and not self.prev_state
    
    def just_released(self):
        return not self.state and self.prev_state
    
    def simultaneously_pressed(self):
        return self.simultaneous


if __name__ == "__main__":
    import RPi.GPIO as RPi_GPIO
    import time
    from MyGPIO.Switch import Switch
    from MyGPIO.GPIO import MyGPIO
    
    RPi_GPIO.setmode(RPi_GPIO.BCM)
    
    gpio = MyGPIO()
    
    SW1 = Switch(gpio, 4)
    SW2 = Switch(gpio, 17)
    SW3 = Switch(gpio, 5)
    swg1 = SwitchGroup(SW1, SW2)
    
    DEBOUNCE = 0.03
    COMBO_TIME = 0.1
    POLL_INTERVAL = 0.005
    
    LED1 = 14
    RPi_GPIO.setup(LED1, RPi_GPIO.OUT, initial=RPi_GPIO.LOW)
    led1 = RPi_GPIO.PWM(LED1, 100)
    
    
    try:
        while True:
            SW1.update()
            SW2.update()
            SW3.update()
            swg1.update()
            
            if swg1.simultaneously_pressed():
                led1.start(100)
            elif SW1.is_pressed():
                led1.start(5)
            elif SW2.is_pressed():
                led1.start(20)
            elif SW3.is_pressed():
                led1.start(50)
            else:
                led1.start(0)

            time.sleep(POLL_INTERVAL)
    
    except KeyboardInterrupt:
        print("終了")
    
    finally:
        led1.stop()
        SW1.cleanup()
        SW2.cleanup()
        SW3.cleanup()
        RPi_GPIO.cleanup()