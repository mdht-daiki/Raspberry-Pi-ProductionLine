#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Created on Thu Dec 24 11:48:08 2026

@author: pi
"""

from datetime import datetime

def station_snapshot(station, now):
    return {
        "state": station.state.name,
        "work_id": (
            f"W{station.work.work_id:03d}"
            if station.work is not None
            else None
        ),
        "progress": round(station.get_progress(now), 1)
    }


def format_timestamp(timestamp):
    if timestamp is None:
        return None
    return (datetime.fromtimestamp(timestamp)
            .astimezone()
            .isoformat(timespec="milliseconds"))


def work_logs(completed_works):
    logs = []
    for total, work in enumerate(completed_works, 1):
        result = (
            "PASS" if work.inspection_result is True
            else "FAIL" if work.inspection_result is False
            else "UNKNOWN"
        )
        logs.append({
            "time": format_timestamp(work.completed_timestamp),
            "work_id": f"W{work.work_id:03d}",
            "result": result,
            "total": total
        })
    return logs


def production_history(logs):
    return [{"time": log["time"], "total": log["total"]} for log in logs]


def create_snapshot(application, now):
    line = application.production_line
    logs = work_logs(application.completed_works)
    history = production_history(logs)
    
    return {
        "line_state": line.state.name,
        "total": (
            application.count_passed
            + application.count_failed
        ),
        "pass": application.count_passed,
        "fail": application.count_failed,
        "updated_at": datetime.now()
            .astimezone()
            .isoformat(timespec="seconds"),
        "stations": {
            "loader": station_snapshot(line.loader, now),
            "processor": station_snapshot(line.processor, now),
            "inspector": station_snapshot(line.inspector, now),
            "unloader": station_snapshot(line.unloader, now)
        },
        "history": history,
        "logs": logs
    }