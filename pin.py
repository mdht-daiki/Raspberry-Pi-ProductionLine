#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Created on Mon Dec 21 09:36:58 2026

@author: pi
"""

LED1 = 14
LED2 = 15
LED3 = 12
LED4 = 16

LED5_R = 20
LED5_G = 22
LED5_B = 27

LED6_R = 26
LED6_G = 19
LED6_B = 13

SW1 = 4
SW2 = 17
SW3 = 5
SW4 = 6

pins = {
    "LED1": LED1,
    "LED2": LED2,
    "LED3": LED3,
    "LED4": LED4,
    "LED5": [LED5_R, LED5_G, LED5_B],
    "LED6": [LED6_R, LED6_G, LED6_B],
    "SW1": SW1,
    "SW2": SW2,
    "SW3": SW3,
    "SW4": SW4
}