#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Created on Fri Dec 25 14:48:24 2026

@author: pi
"""

import pytest
from station.station import Station, StationState
from work import Work


def test_initial_state():
    """ST-01-01: インスタンス生成時の初期状態"""
    station = Station(process_time=5)
    
    assert station.state == StationState.IDLE
    assert station.work is None
    assert station.can_accept() is True
    assert station.can_release() is False


def test_accept_work(clock):
    """ST-02-01: 最初のWorkを受け付けた状態"""
    station = Station(process_time=5)
    
    work = Work(
        work_id=1,
        created_at=clock.monotonic()
    )
    
    station.accept(work)
    
    assert station.state == StationState.PROCESSING
    assert station.work is work
    assert station.can_accept() is False


def test_accept_when_occupied(clock):
    """
    ST-02-02
    Work accept後にさらにWorkをacceptしようとすると
    エラーを返す
    """
    station = Station(process_time=5)
    
    station.accept(Work(1, clock.monotonic()))
    
    with pytest.raises(RuntimeError):
        station.accept(Work(2, clock.monotonic()))


@pytest.mark.parametrize(
    "elapsed, expected_state",
    [
        (0.000, StationState.PROCESSING),
        (4.999, StationState.PROCESSING),
        (5.000, StationState.COMPLETE),
        (5.001, StationState.COMPLETE),
    ]
)
def test_process_completion(clock, elapsed, expected_state):
    """
    ST-03-01: 4.999秒
    ST-03-02: 5.000秒
    """
    station = Station(process_time=5)
    
    work = Work(1, clock.monotonic())
    station.accept(work)
    
    clock.advance(elapsed)
    station.update(clock.monotonic())
    
    assert station.state == expected_state


def test_pause_and_resume(clock):
    """ST-04-01：非常停止後の処理再開"""
    station = Station(process_time=5)
    station.accept(Work(1, clock.monotonic()))
    
    # 2秒間処理を進める
    clock.advance(2)
    station.update(clock.monotonic())
    
    # 非常停止
    station.pause(clock.monotonic())
    
    assert station.state == StationState.ERROR
    assert station.accumulated_elapsed_time == 2
    
    # 停止状態で5秒経過
    clock.advance(5)
    
    # 復旧・再開
    station.recover()
    station.resume(clock.monotonic())
    
    assert station.state == StationState.PROCESSING
    
    # 残り時間のうち2秒経過
    clock.advance(2)
    station.update(clock.monotonic())
    
    assert station.state == StationState.PROCESSING
    
    # 最後の1秒経過
    clock.advance(1)
    station.update(clock.monotonic())
    
    assert station.state == StationState.COMPLETE

# -------------------------------------
# release
# -------------------------------------

def test_release_before_accept():
    """ST-05-01：インスタンス生成直後にrelease"""
    station = Station(process_time=5)
    
    assert station.can_release() == False
    with pytest.raises(RuntimeError) as e:
        station.release()
        
    assert str(e.value) == "Work is not ready"

def test_release_just_after_accept(clock):
    """ST-05-02：Work受け入れ直後にrelease"""
    station = Station(process_time=5)
    work = Work(1, clock.monotonic())
    station.accept(work)
    
    assert station.can_release() == False
    with pytest.raises(RuntimeError) as e:
        station.release()
        
    assert str(e.value) == "Work is not ready"

def test_release_after_5_seconds(clock):
    """ST-05-03：COMPLETE後にrelease"""
    station = Station(process_time=5)
    
    work = Work(1, clock.monotonic())
    station.accept(work)
    
    clock.advance(5)
    station.update(clock.monotonic())
    
    assert station.state == StationState.COMPLETE
    assert station.can_release()
    
    assert work == station.release()
    
    assert station.work is None
    assert station.started_at is None
    assert station.state == StationState.IDLE
    assert station.accumulated_elapsed_time == 0


def test_double_release(clock):
    """ST-05-04：2連続でrelease"""
    station = Station(process_time=5)
    
    work = Work(1, clock.monotonic())
    station.accept(work)
    
    clock.advance(5)
    station.update(clock.monotonic())
    
    assert station.can_release()
    assert work == station.release()
    
    assert not station.can_release()
    
    with pytest.raises(RuntimeError) as e:
        station.release()
    
    assert str(e.value) == "Work is not ready"

# -------------------------------------
# pause
# -------------------------------------

@pytest.mark.xfail(
    reason="0秒時点で停止させるとresumeできない",
    strict=True
)
def test_pause_just_after_accept_and_resume(clock):
    """ST-06-01：accept直後にpause"""
    station = Station(process_time=5)
    
    work = Work(1, clock.monotonic())
    station.accept(work)
    
    assert station.state == StationState.PROCESSING
    assert station.accumulated_elapsed_time == 0
    
    station.pause(clock.monotonic())
    
    assert station.state == StationState.ERROR
    assert station.accumulated_elapsed_time == 0
    
    station.recover()
    
    assert station.state == StationState.IDLE  # FIXME: PAUSED追加後はPAUSED
    assert station.accumulated_elapsed_time == 0
    
    station.resume(clock.monotonic())
    
    assert station.state == StationState.PROCESSING
    assert station.started_at == clock.monotonic()


def test_pause_on_processing(clock):
    """ST-06-02: 処理途中でpause"""
    station = Station(process_time=5)
    
    work = Work(1, clock.monotonic())
    station.accept(work)
    
    clock.advance(2.0)
    station.update(clock.monotonic())
    
    assert station.state == StationState.PROCESSING
    assert station.get_elapsed_time(clock.monotonic()) == 2.0
    
    station.pause(clock.monotonic())
    
    assert station.state == StationState.ERROR
    assert station.accumulated_elapsed_time == 2.0
    
    clock.advance(1.0)
    station.recover()
    
    assert station.state == StationState.IDLE  # FIXME: PAUSED追加後はPAUSED
    assert station.accumulated_elapsed_time == 2.0
    
    clock.advance(1.0)
    station.resume(clock.monotonic())
    
    assert station.state == StationState.PROCESSING
    assert station.accumulated_elapsed_time == 2.0
    assert station.get_elapsed_time(clock.monotonic()) == 2.0


def test_pause_on_idle(clock):
    """ST-06-03: 処理前のIDLEでpause"""
    station = Station(process_time=5)
    
    assert station.state == StationState.IDLE
    assert station.started_at is None
    assert station.accumulated_elapsed_time == 0
    
    station.pause(clock.monotonic())
    
    assert station.state == StationState.IDLE
    assert station.accumulated_elapsed_time == 0
    
    station.recover()
    
    assert station.state == StationState.IDLE
    assert station.accumulated_elapsed_time == 0
    
    station.resume(clock.monotonic())
    
    assert station.state == StationState.IDLE
    assert station.accumulated_elapsed_time == 0

@pytest.mark.xfail(
    reason="COMPLETE後に停止させると再度PROCESSINGになってしまう",
    strict=True
)
def test_pause_on_complete(clock, monkeypatch):
    """ST-06-04：処理開始後のCOMPLETEでpause"""
    station = Station(process_time=5)
    monkeypatch.setattr("station.on_process_complete", lambda: "dummy")
    
    work = Work(1, clock.monotonic())
    station.accept(work)
    
    clock.advance(5)
    station.update(clock.monotonic())
    aet = station.accumulated_elapsed_time
    
    assert station.state == StationState.COMPLETE
    
    station.pause(clock.monotonic())
    
    assert station.state == StationState.COMPLETE
    
    station.recover()
    
    assert station.state == StationState.COMPLETE
    
    station.resume(clock.monotonic())
    
    assert station.state == StationState.COMPLETE
    assert station.accumulated_elapsed_time == aet
    
    station.update(clock.monotonic())
    
    assert station.on_process_complete.call_count == 1


def test_double_pause_on_processing(clock):
    """ST-06-05: 処理途中で2回pause"""
    station = Station(process_time=5)
    
    work = Work(1, clock.monotonic())
    station.accept(work)
    
    clock.advance(2.0)
    station.update(clock.monotonic())
    
    assert station.state == StationState.PROCESSING
    assert station.get_elapsed_time(clock.monotonic()) == 2.0
    
    station.pause(clock.monotonic())
    
    assert station.state == StationState.ERROR
    assert station.accumulated_elapsed_time == 2.0
    
    clock.advance(1.0)
    station.pause(clock.monotonic())
    
    assert station.state == StationState.ERROR
    assert station.accumulated_elapsed_time == 2.0
    
    clock.advance(1.0)
    station.recover()
    
    assert station.state == StationState.IDLE  # FIXME: PAUSED追加後はPAUSED
    assert station.accumulated_elapsed_time == 2.0
    
    clock.advance(1.0)
    station.resume(clock.monotonic())
    
    assert station.state == StationState.PROCESSING
    assert station.accumulated_elapsed_time == 2.0
    assert station.get_elapsed_time(clock.monotonic()) == 2.0


def test_double_resume_on_processing(clock):
    """ST-06-06: 処理途中で2回resume"""
    station = Station(process_time=5)
    
    work = Work(1, clock.monotonic())
    station.accept(work)
    
    clock.advance(2.0)
    station.update(clock.monotonic())
    
    assert station.state == StationState.PROCESSING
    assert station.get_elapsed_time(clock.monotonic()) == 2.0
    
    station.pause(clock.monotonic())
    
    assert station.state == StationState.ERROR
    assert station.accumulated_elapsed_time == 2.0
    
    clock.advance(1.0)
    station.recover()
    
    assert station.state == StationState.IDLE  # FIXME: PAUSED追加後はPAUSED
    assert station.accumulated_elapsed_time == 2.0
    
    clock.advance(1.0)
    station.resume(clock.monotonic())
    started_at = clock.monotonic()
    
    assert station.state == StationState.PROCESSING
    assert station.accumulated_elapsed_time == 2.0
    assert station.started_at == started_at
    
    clock.advance(1.0)
    station.resume(clock.monotonic())
    
    assert station.state == StationState.PROCESSING
    assert station.accumulated_elapsed_time == 2.0
    assert station.started_at == started_at

def test_wait_10_seconds_while_paused(clock):
    """ST-06-07: 停止中に10秒待つ"""
    station = Station(process_time=5)
    
    work = Work(1, clock.monotonic())
    station.accept(work)
    
    clock.advance(2.0)
    station.update(clock.monotonic())
    
    assert station.state == StationState.PROCESSING
    assert station.get_elapsed_time(clock.monotonic()) == 2.0
    
    station.pause(clock.monotonic())
    
    assert station.state == StationState.ERROR
    assert station.accumulated_elapsed_time == 2.0
    
    clock.advance(10.0)
    station.recover()
    
    assert station.state == StationState.IDLE  # FIXME: PAUSED追加後はPAUSED
    assert station.accumulated_elapsed_time == 2.0
    
    clock.advance(1.0)
    station.resume(clock.monotonic())
    
    assert station.state == StationState.PROCESSING
    assert station.accumulated_elapsed_time == 2.0
    

def test_pause_and_resume_2_times(clock):
    """ST-06-08: 完了までに2回停止して2回再開する"""
    station = Station(process_time=5)
    
    work = Work(1, clock.monotonic())
    station.accept(work)
    
    clock.advance(1.0)
    station.update(clock.monotonic())    
    station.pause(clock.monotonic())
    
    assert station.state == StationState.ERROR
    assert station.accumulated_elapsed_time == 1.0
    
    clock.advance(1.0)
    station.update(clock.monotonic())
    station.recover()
    station.resume(clock.monotonic())
    
    assert station.state == StationState.PROCESSING
    assert station.accumulated_elapsed_time == 1.0
    
    clock.advance(1.0)
    station.update(clock.monotonic())
    station.pause(clock.monotonic())
    
    assert station.state == StationState.ERROR
    assert station.accumulated_elapsed_time == 2.0
    
    clock.advance(1.0)
    station.update(clock.monotonic())
    station.recover()
    station.resume(clock.monotonic())
    
    assert station.state == StationState.PROCESSING
    assert station.accumulated_elapsed_time == 2.0
    