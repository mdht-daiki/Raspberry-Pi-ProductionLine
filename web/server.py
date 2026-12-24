#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Created on Thu Dec 24 10:14:01 2026

@author: pi
"""

from bottle import Bottle, template, static_file
from bottle import response
from pathlib import Path
from threading import Thread
from wsgiref.simple_server import make_server


BASE_DIR = Path(__file__).resolve().parent


class WebServer:
    def __init__(self, status_store):
        self.status_store = status_store
        self.app = Bottle()
        
        self.app.get("/")(self.dashboard)
        
        self.app.get("/api/status")(
            self.get_status
        )
        
        self.app.get("/static/<filename:path>")(
            self.get_static
        )
    
    def dashboard(self):
        return template(
            "dashboard",
            template_lookup=[
                str(BASE_DIR / "views")
            ]
        )
    
    def get_status(self):
        response.set_header(
            "Cache-Control", "no-store"
        )
        return self.status_store.get_status()
    
    def get_static(self, filename):
        return static_file(
            filename,
            root=str(BASE_DIR / "static")
        )
    
    def start(self, host="127.0.0.1", port=8080):
        self.server = make_server(
            host, port, self.app
        )
        
        self.thread = Thread(
            target=self.server.serve_forever,
            daemon=True
        )
        
        self.thread.start()
    
    def stop(self):
        self.server.shutdown()
        self.thread.join()
        self.server.server_close()