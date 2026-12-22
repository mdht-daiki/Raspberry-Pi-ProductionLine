"""Raspberry Pi 用の実デバイス。デスクトップでは import しない。"""
class RealBackend:
    def __init__(self):
        import RPi.GPIO as GPIO
        from .my_switch.GPIO import MyGPIO
        from .oled import OLED
        from .buzzer import Buzzer

        GPIO.setmode(GPIO.BCM)
        self.output_gpio = GPIO
        self.input_gpio = MyGPIO()
        self.oled = OLED()
        self.buzzer = Buzzer()

    def cleanup(self):
        self.input_gpio.cleanup()
        self.output_gpio.cleanup()
