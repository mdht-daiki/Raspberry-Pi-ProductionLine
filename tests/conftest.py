#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Created on Fri Dec 25 14:40:12 2026

@author: pi
"""

import pytest

from tests.helpers.fake_clock import FakeClock
from tests.helpers.fake_panel import FakePanel

from hardware.sim_backend import SimBackend
from hardware_controller import HardwareController
from pin import pins


@pytest.fixture
def clock(monkeypatch):
    clock = FakeClock()
    
    modules = (
        "main",
        "production_line",
        "station.station",
        "hardware.blinker",
        "hardware.my_switch.Switch",
        "hardware.my_switch.Debouncer",
    )
    for module in modules:
        monkeypatch.setattr(module + ".monotonic", clock.monotonic)
    return clock


@pytest.fixture
def panel():
    return FakePanel()


@pytest.fixture
def backend(panel):
    return SimBackend(panel, pins)


@pytest.fixture
def hardware(backend, clock):
    controller = HardwareController(pins, backend)
    yield controller
    controller.cleanup()