"""仮想I/O。Tkinter のウィジェット操作はメインスレッドで行う。"""


class SimPWM:
    def __init__(self, gpio, pin, frequency):
        self.gpio = gpio
        self.pin = pin
        self.frequency = frequency

    def start(self, duty):
        if not 0 <= duty <= 100:
            raise ValueError("Duty must be 0..100")
        self.gpio.set_level(self.pin, round(255 * duty / 100))

    def stop(self):
        self.gpio.set_level(self.pin, 0)


class SimGPIO:
    """ProductionLine が使用する GPIO API の最小サブセット。BCM 番号。"""
    IN = 0
    OUT = 1
    HIGH = 1
    LOW = 0

    def __init__(self, panel, pins):
        self.panel = panel
        self.red_pins = [pins[f"LED{i}"] for i in range(1, 5)]
        self.rgb_pins = [pins["LED5"], pins["LED6"]]
        self.switch_pins = [pins[f"SW{i}"] for i in range(1, 5)]
        self.modes = {}
        self.levels = {}

    def setup(self, pin, mode, initial=None):
        if mode == self.IN:
            if pin not in self.switch_pins or initial is not None:
                raise ValueError(f"Invalid input configuration: {pin}")
        elif mode == self.OUT:
            if pin not in self.red_pins and not any(pin in p for p in self.rgb_pins):
                raise ValueError(f"Unknown output: {pin}")
        else:
            raise ValueError(f"Unknown mode: {mode}")
        self.modes[pin] = mode
        if mode == self.OUT:
            self.output(pin, self.LOW if initial is None else initial)

    def input(self, pin):
        if self.modes.get(pin) != self.IN:
            raise ValueError(f"GPIO {pin} not configured as input")
        # 実機と同じ Active Low: 押す=0、離す=1
        pressed = self.panel.read_switch(self.switch_pins.index(pin))
        return self.LOW if pressed else self.HIGH

    def output(self, pin, value):
        self.set_level(pin, 255 if value else 0)

    def set_level(self, pin, level):
        if self.modes.get(pin) != self.OUT:
            raise ValueError(f"GPIO {pin} not configured as output")
        if self.levels.get(pin) == level:
            return
        self.levels[pin] = level
        if pin in self.red_pins:
            self.panel.set_red_led(self.red_pins.index(pin), level > 0)
        else:
            for i, channels in enumerate(self.rgb_pins):
                if pin in channels:
                    self.panel.set_rgb_led(
                        i, *(self.levels.get(p, 0) for p in channels)
                    )
                    break

    def PWM(self, pin, frequency):
        return SimPWM(self, pin, frequency)

    def cleanup(self):
        for pin, mode in self.modes.items():
            if mode == self.OUT:
                self.output(pin, self.LOW)
        self.modes.clear()


class SimOLED:
    """draw_text はバッファへ、show で描画する実機同様のインターフェース。"""
    def __init__(self, panel):
        self.panel = panel
        self.buffer = []

    def setup(self):
        self.clear()

    def clear_image(self):
        self.buffer.clear()

    def draw_text(self, x, y, text, font_size=14):
        self.buffer.append((x, y, text, font_size))

    def show(self):
        self.panel.oled_clear()
        for x, y, text, size in self.buffer:
            self.panel.oled_text(text, x, y, font_size=size)

    def clear(self):
        self.clear_image()
        self.panel.oled_clear()


class SimBuzzer:
    def __init__(self, panel):
        self.panel = panel

    def sound(self, f):
        # pigpio.hardware_PWM の duty=500 / 1,000,000
        self.panel.set_buzzer(f, 0.05)

    def stop(self):
        self.panel.set_buzzer(0, 0)


class SimBackend:
    def __init__(self, panel, pins):
        gpio = SimGPIO(panel, pins)
        self.input_gpio = gpio
        self.output_gpio = gpio
        self.oled = SimOLED(panel)
        self.buzzer = SimBuzzer(panel)

    def cleanup(self):
        self.output_gpio.cleanup()
