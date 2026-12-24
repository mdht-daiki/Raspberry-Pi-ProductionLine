#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""実機・GUI 共通の制御ループ。1回分を tick() に分離。"""
from time import sleep, monotonic
from hardware_controller import HardwareController
from pin import pins
from production_line import ProductionLine
from web.server import WebServer


class Application:
    def __init__(self, hardware_controller):
        self.hardware_controller = hardware_controller
        self.production_line = ProductionLine()
        self.completed_works = []
        self.count_passed = 0
        self.count_failed = 0

    def tick(self):
        hardware = self.hardware_controller
        line = self.production_line
        now = monotonic()
        hardware.update()
        switch_state = hardware.get_switch_state()
        if switch_state[0]:
            line.start(now)
        elif switch_state[1]:
            line.stop()
        elif switch_state[2]:
            line.error(now)
        elif switch_state[3]:
            line.recover()
        
        completed = line.update(now)

        if completed is not None:
            self.completed_works.append(completed)
            hardware.render_inspection_led(completed)
            if completed.inspection_result:
                self.count_passed += 1
            else:
                self.count_failed += 1
                

        states = line.get_changed_station_states()
        line_state = line.get_state()
        hardware.render_led(states)
        hardware.render_screen(
            line_state, states, self.count_passed, self.count_failed
        )
        hardware.render_line_led(line_state)

    def cleanup(self):
        self.hardware_controller.cleanup()


def main():
    app = Application(HardwareController(pins))
    web_server = WebServer()
    try:
        web_server.start()
        while True:
            app.tick()
            sleep(0.001)
    except KeyboardInterrupt:
        pass
    finally:
        try:
            if hasattr(web_server, "thread"):
                web_server.stop()
        finally:
            app.cleanup()


if __name__ == "__main__":
    main()
