"""ディスプレイ・GPIO なしで共通制御ロジックを検証する。"""
import unittest
from contextlib import ExitStack
from unittest.mock import patch

from hardware.sim_backend import SimBackend
from hardware_controller import HardwareController
from main import Application
from pin import pins
from production_line import ProductionLineState
from station.station import StationState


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


class SimulationTests(unittest.TestCase):
    def setUp(self):
        self.now = 100.0
        self.patches = ExitStack()
        self.addCleanup(self.patches.close)
        for module in (
            "main", "production_line", "station.station",
            "hardware.blinker", "hardware.my_switch.Switch",
            "hardware.my_switch.Debouncer",
        ):
            self.patches.enter_context(
                patch(module + ".monotonic", side_effect=lambda: self.now)
            )
        self.panel = FakePanel()
        self.backend = SimBackend(self.panel, pins)
        self.hardware = HardwareController(pins, self.backend)
        self.app = Application(self.hardware)
        self.addCleanup(self.app.cleanup)

    def advance(self, seconds):
        for _ in range(round(seconds / .01)):
            self.now += .01
            self.app.tick()

    def press(self, i):
        self.panel.switches[i] = True
        self.advance(.06)
        self.panel.switches[i] = False
        self.advance(.06)

    def test_start_stop_drain(self):
        self.advance(.01)
        self.assertEqual(self.panel.rgb_leds[0], (0, 0, 255))
        self.assertIn("LINE: STOPPED", self.panel.screen)
        self.press(0)
        self.assertEqual(self.app.production_line.state, ProductionLineState.RUNNING)
        self.assertTrue(self.panel.red_leds[0])
        self.assertEqual(self.panel.rgb_leds[0], (0, 255, 0))
        with patch("station.inspector.random.random", side_effect=[0.1, 0.99, 0.1, 0.1, 0.1]):
            self.advance(11)
            self.assertGreaterEqual(self.app.count_passed, 1)
            self.press(1)
            self.assertEqual(self.app.production_line.state, ProductionLineState.STOPPING)
            self.assertEqual(self.panel.rgb_leds[0], (255, 255, 0))
            next_id = self.app.production_line.work_counter
            self.advance(30)
        self.assertEqual(self.app.production_line.state, ProductionLineState.STOPPED)
        self.assertEqual(self.app.production_line.work_counter, next_id)
        self.assertEqual(len(self.app.completed_works), next_id - 1)
        self.assertEqual(self.app.count_failed, 1)
        self.assertEqual(self.app.count_passed + self.app.count_failed, next_id - 1)
        self.assertEqual(self.panel.red_leds, [False] * 4)
        self.assertIn("LINE: STOPPED", self.panel.screen)
        self.assertEqual(self.panel.rgb_leds[0], (0, 0, 255))

    def test_active_low_debounce_and_unused_switches(self):
        self.assertEqual(self.backend.input_gpio.input(pins["SW1"]), 1)
        self.panel.switches[0] = True
        self.assertEqual(self.backend.input_gpio.input(pins["SW1"]), 0)
        self.advance(.01)
        self.panel.switches[0] = False
        self.advance(.06)
        self.assertEqual(self.app.production_line.state, ProductionLineState.STOPPED)
        self.press(2)
        self.press(3)
        self.assertEqual(self.app.production_line.state, ProductionLineState.RECOVERED)

    def test_blinker_transition(self):
        self.hardware.render_station_led(self.hardware.led1, 1, StationState.COMPLETE)
        self.assertFalse(self.panel.red_leds[0])
        self.now += .6
        self.hardware.update()
        self.assertTrue(self.panel.red_leds[0])
        self.hardware.render_station_led(self.hardware.led1, 1, StationState.PROCESSING)
        self.now += .6
        self.hardware.update()
        self.assertIsNone(self.hardware.blinker_list[1])
        self.assertTrue(self.panel.red_leds[0])

    def test_rgb_pwm_and_buzzer(self):
        self.hardware.led5.turn_color("#FF8000")
        self.assertEqual(self.panel.rgb_leds[0], (255, 128, 0))
        self.hardware.buzzer.sound(987)
        self.assertEqual(self.panel.buzzer, (987, .05))
        self.hardware.buzzer.stop()
        self.assertEqual(self.panel.buzzer, (0, 0))

    def test_oled_buffer(self):
        self.hardware.oled.clear_image()
        self.hardware.oled.draw_text(0, 0, "TEST")
        self.assertNotIn("TEST", self.panel.screen)
        self.hardware.oled.show()
        self.assertEqual(self.panel.screen, ["TEST"])


if __name__ == "__main__":
    unittest.main()
