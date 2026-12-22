#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Created on Tue Dec 15 13:22:29 2026

@author: pi
"""
from .Debouncer import Debouncer
from time import monotonic

class Switch:
    LONG_PRESS_TIME = 0.800
    
    def __init__(self, gpio, pin, debounce_time=0.02):
        self.pin = pin
        self.gpio = gpio
        self.gpio.setup(pin, gpio.IN)
        self.state = gpio.input(pin)
        self.debouncer = Debouncer(self.state, debounce_time)
        self.pressed_at = None
        self.prev_state = self.state
        self.long_pressed = False
        self.prev_long_pressed = False
    
    def update(self):
        self.prev_state = self.state
        current = self.gpio.input(self.pin)
        self.state = self.debouncer.update(current)
    
        if self.just_pressed():
            self.pressed_at = monotonic()
            
        self.prev_long_pressed = self.long_pressed
        self.long_pressed = (
            self.is_pressed()
            and self.pressed_at is not None
            and monotonic() - self.pressed_at >= Switch.LONG_PRESS_TIME
        )
        
        return "PRESSED" if self.is_pressed() else "RELEASED"
    
    def is_pressed(self):
        return self.state == self.gpio.LOW
    
    def get_pressed_at(self):
        return self.pressed_at
    
    def just_pressed(self):
        return (
            self.prev_state != self.gpio.LOW
            and self.state == self.gpio.LOW
        )
    
    def is_long_pressed(self):
        return self.long_pressed
    
    def just_long_pressed(self):
        return (
            self.long_pressed
            and not self.prev_long_pressed
        )

    
if __name__ == "__main__":
    from MyGPIO.GPIO import MyGPIO
    
    gpio = MyGPIO()
    
    sw1 = Switch(gpio, 4)
    
    timestamps = []
    raw_data = []
    stable_data = []
    
    start = monotonic()
    
    try:
        while monotonic() - start < 5:
            sw1.update()
    
            timestamps.append(
                (monotonic() - start) * 1000
            )
            raw_data.append(sw1.debouncer.raw_state)
            stable_data.append(sw1.debouncer.stable_state)
    
    finally:
        sw1.cleanup()
    
    def count_edges(data):
        return sum(
            a != b
            for a, b in zip(data, data[1:])
        )
    
    print("Raw:", count_edges(raw_data))
    print("Debounced:", count_edges(stable_data))