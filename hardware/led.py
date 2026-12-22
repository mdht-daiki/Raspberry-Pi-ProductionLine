#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Created on Thu Dec 17 10:16:22 2026

@author: pi
"""

class LED:
    def __init__(self, pin, gpio=None):
        if gpio is None:
            import RPi.GPIO as gpio
        self.gpio = gpio
        self.pin = pin
        gpio.setup(self.pin, gpio.OUT, initial=gpio.LOW)
        self.pwm = gpio.PWM(self.pin, 100)
    
    def set_(self):
        self.gpio.output(self.pin, self.gpio.HIGH)
    
    def clear(self):
        self.pwm.stop()
        self.gpio.output(self.pin, self.gpio.LOW)
    
    def pwm_start(self, duty):
        self.pwm.start(duty)
    
        