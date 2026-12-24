#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Windows / macOS / Linux: python main_sim.py"""
from raspi_simulator import RaspberryPiSimulator
from hardware.sim_backend import SimBackend
from hardware_controller import HardwareController
from main import Application
from pin import pins
from web.server import WebServer


def main():
    panel = RaspberryPiSimulator(output_controls=False)
    panel.title("ProductionLine - Raspberry Pi I/O Simulator")
    app = Application(HardwareController(pins, backend=SimBackend(panel, pins)))
    web_server = WebServer(app.status_store)
    timer = None
    closed = False

    def close():
        nonlocal closed
        if closed:
            return
        closed = True
        if timer is not None:
            panel.after_cancel(timer)
        try:
            if hasattr(web_server, "thread"):
                web_server.stop()
            app.cleanup()
        finally:
            panel.destroy()

    def tick():
        nonlocal timer
        timer = None
        try:
            app.tick()
        except Exception:
            close()
            raise
        if not closed:
            timer = panel.after(5, tick)

    panel.protocol("WM_DELETE_WINDOW", close)
    try:
        web_server.start(host="172.16.54.130", port=8080)
        tick()
        panel.mainloop()
    finally:
        close()


if __name__ == "__main__":
    main()
