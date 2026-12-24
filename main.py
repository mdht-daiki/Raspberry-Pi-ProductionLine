#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""実機・GUI 共通の制御ループ。1回分を tick() に分離。"""
from time import sleep, monotonic, time
from hardware_controller import HardwareController
from pin import pins
from production_line import ProductionLine
from web.server import WebServer
from web.status_store import StatusStore
from web.snapshot import create_snapshot


class Application:
    def __init__(self, hardware_controller):
        self.hardware_controller = hardware_controller
        self.production_line = ProductionLine()
        self.completed_works = []
        self.count_passed = 0
        self.count_failed = 0
        self.status_store = StatusStore()
        self.last_publish_at = None
        self.publish_interval = 0.1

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
            completed.completed_timestamp = time()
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
        
        snapshot_now = monotonic()
        
        if (
            self.last_publish_at is None
            or snapshot_now - self.last_publish_at >= self.publish_interval
        ):
            snapshot = create_snapshot(self, snapshot_now)
            self.status_store.publish(snapshot)
            self.last_publish_at = snapshot_now

    def cleanup(self):
        self.hardware_controller.cleanup()


def main():
    app = Application(HardwareController(pins))
    web_server = WebServer(app.status_store)
    try:
        web_server.start(host="172.16.54.130", port=8080)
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
