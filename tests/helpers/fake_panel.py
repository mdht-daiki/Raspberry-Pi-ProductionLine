#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Created on Fri Dec 25 14:36:24 2026

@author: pi
"""

class FakePanel:
    def __init__(self):
        self.switches = [False] * 4
        self.red_leds = [False] * 4
        self.rgb_leds = [(0, 0, 0)] * 2
        self.screen = []
        self.buzzer = (0, 0)

    def read_switch(self, i):
        return self.switches[i]

    def set_red_led(self, i, on):
        self.red_leds[i] = on

    def set_rgb_led(self, i, r, g, b):
        self.rgb_leds[i] = (r, g, b)

    def oled_clear(self):
        self.screen.clear()

    def oled_text(self, text, x, y, font_size=10):
        self.screen.append(text)

    def set_buzzer(self, frequency, duty):
        self.buzzer = (frequency, duty)