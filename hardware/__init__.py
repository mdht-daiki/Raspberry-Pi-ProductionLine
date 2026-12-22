# -*- coding: utf-8 -*-

from .led import LED
from .color_led import ColorLED
from .my_switch.Switch import Switch
from .my_switch.GPIO import MyGPIO

__all__ = [
    "LED",
    "Buzzer",
    "ColorLED",
    "OLED",
    "Switch",
    "MyGPIO"
]

# 実機ライブラリは必要になったときだけ読み込む (Python 3.7+)。
def __getattr__(name):
    if name == "Buzzer":
        from .buzzer import Buzzer
        return Buzzer
    if name == "OLED":
        from .oled import OLED
        return OLED
    raise AttributeError(name)
