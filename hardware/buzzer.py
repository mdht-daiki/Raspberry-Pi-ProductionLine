#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Created on Thu Dec 17 15:29:06 2026

@author: pi
"""

# -*- coding: utf-8 -*-

import pigpio

class Buzzer:
    pingpong = [987, 783]
    
    def __init__(self):
        self.pin = 18
        self.gpio = pigpio.pi()
        self.gpio.set_mode(self.pin, pigpio.OUTPUT)
    
    def sound(self, f):
        self.gpio.hardware_PWM(self.pin, f, 500)
    
    def stop(self):
        self.gpio.hardware_PWM(self.pin, 0, 0)
        self.gpio.stop()
        