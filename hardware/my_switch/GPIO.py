# -*- coding: utf-8 -*-

import mmap
import os
import struct

GPFSEL = [0x00, 0x04, 0x08, 0x0C, 0x10, 0x14]
GPSET  = [0x1C, 0x20]
GPCLR  = [0x28, 0x2C]
GPLEV  = [0x34, 0x38]



class MyGPIO:
    IN   = 0b000
    OUT  = 0b001
    HIGH = 1
    LOW  = 0
    def __init__(self):
        self.fd = os.open("/dev/gpiomem", os.O_RDWR | os.O_SYNC)
        
        self.gpio = mmap.mmap(
            self.fd,
            4096,
            mmap.MAP_SHARED,
            mmap.PROT_READ | mmap.PROT_WRITE
        )
        self.is_cleaned_up = False
    
    def read_reg(self, offset):
        return struct.unpack_from("<I", self.gpio, offset)[0]
    
    def write_reg(self, offset, value):
        struct.pack_into("<I", self.gpio, offset, value)
    
    def setup(self, pin, mode, initial=None):
        if mode == MyGPIO.IN and initial is not None:
            raise ValueError("INPUTモードでinitial引数は使えません。")
        page = pin // 10
        shift = 3 * (pin % 10)
        value = self.read_reg(GPFSEL[page])
        value &= ~(0b111 << shift)
        value |=  (mode << shift)
        self.write_reg(GPFSEL[page], value)
        if initial is not None:
            self.output(pin, initial)
    
    def input(self, pin):
        value = self.read_reg(GPLEV[pin // 32])
        return 0 if value & (1 << pin % 32) == 0 else 1
    
    def output(self, pin, value):
        if value == MyGPIO.HIGH:
            self.write_reg(GPSET[pin // 32], 1 << pin % 32)
        else:
            self.write_reg(GPCLR[pin // 32], 1 << pin % 32)
    
    def cleanup(self):
        if self.is_cleaned_up:
            return
        self.gpio.close()
        os.close(self.fd)
        self.is_cleaned_up = True