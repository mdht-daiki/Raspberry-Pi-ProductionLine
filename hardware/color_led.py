#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Created on Thu Dec 17 10:18:49 2026

@author: pi
"""

from .led import LED
from .blinker import Blinker

class ColorLED:
    def __init__(self, red, green, blue, gpio=None):
        self.red = LED(red, gpio)
        self.green = LED(green, gpio)
        self.blue = LED(blue, gpio)
        self.blinker = Blinker(self.turn_red, self.off)
    
    def turn_red(self):
        self.red.set_()
        self.green.clear()
        self.blue.clear()
    
    def turn_green(self):
        self.red.clear()
        self.green.set_()
        self.blue.clear()
    
    def turn_blue(self):
        self.red.clear()
        self.green.clear()
        self.blue.set_()
    
    def turn_yellow(self):
        self.red.set_()
        self.green.set_()
        self.blue.clear()
    
    def turn_color(self, color):
        if not color.startswith("#"):
            return
        c_r = int(color[1:3], 16)
        c_g = int(color[3:5], 16)
        c_b = int(color[5:7], 16)
        if c_r == 255:
            self.red.set_()
        elif c_r == 0:
            self.red.clear()
        else:
            duty = c_r / 255.0 * 100
            self.red.pwm_start(duty)
        
        if c_g == 255:
            self.green.set_()
        elif c_g == 0:
            self.green.clear()
        else:
            duty = c_g / 255.0 * 100
            self.green.pwm_start(duty)
        
        if c_b == 255:
            self.blue.set_()
        elif c_b == 0:
            self.blue.clear()
        else:
            duty = c_b / 255.0 * 100
            self.blue.pwm_start(duty)
            
    def off(self):
        self.red.clear()
        self.green.clear()
        self.blue.clear()
    
    def blink_start(self):
        self.blinker.activate()
    
    def blink_stop(self):
        self.blinker.deactivate()
    
    def update(self):
        self.blinker.update()