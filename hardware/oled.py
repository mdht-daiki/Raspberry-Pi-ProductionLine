#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Created on Thu Dec 17 10:19:15 2026

@author: pi
"""

import Adafruit_GPIO.SPI as SPI
import Adafruit_SSD1306

from PIL import Image
from PIL import ImageDraw
from PIL import ImageFont

class OLED:
    def __init__(self):
        self.width = 128
        self.height = 64
        
        self.rst = 24
        self.dc = 23
        self.spi_port = 0
        self.spi_device = 0
        
        self.font_path = '/usr/share/fonts/truetype/noto/NotoMono-Regular.ttf'
        self.font_size = 14
        
    def setup(self):
        
        spi = SPI.SpiDev(
            self.spi_port, 
            self.spi_device,
            max_speed_hz=8000000
        )
        
        self.disp = Adafruit_SSD1306.SSD1306_128_64(
            rst=self.rst, 
            dc=self.dc, 
            spi=spi
        )
        
        self.disp.begin()
        self.disp.clear()
        self.disp.display()
        
        self.image = Image.new(
            '1', 
            (self.width, self.height),
            0
        )
        
        self.draw = ImageDraw.Draw(self.image)
        
        self.font = ImageFont.truetype(
            self.font_path, 
            self.font_size, 
            encoding='unic'
        )
    
    def draw_text(self, x, y, text, font_size = 14):
        font = ImageFont.truetype(
            self.font_path,
            font_size
        )
        self.draw.text(
            (x, y),
            text,
            font=font,
            fill=1
        )
    
    def show(self):
        self.disp.image(self.image)
        self.disp.display()
    
    def clear(self):
        self.draw.rectangle(
            (0, 0, self.width-1, self.height-1),
            fill=0
        )
        
        self.disp.clear()
        self.disp.display()
    
    def clear_image(self):
        self.draw.rectangle(
            (0, 0, self.width-1, self.height-1),
            fill=0
        )
    
    def draw_text_wrap(self, x, y, text, font_size=14, line_spacing=2):
        font = ImageFont.truetype(
            self.font_path,
            font_size
        )
    
        line = ""
        line_height = font_size + line_spacing
        current_y = y
    
        for char in text:
    
            # 明示的な改行
            if char == "\n":
                self.draw.text(
                    (x, current_y),
                    line,
                    font=font,
                    fill=1
                )
                line = ""
                current_y += line_height
    
                if current_y + font_size > self.height:
                    return
                continue
    
            # 文字を追加した場合の幅を測定
            test_line = line + char
    
            text_width, text_height = font.getsize(test_line)
    
            # OLEDの右端を超える場合
            if x + text_width > self.width and line:
                self.draw.text(
                    (x, current_y),
                    line,
                    font=font,
                    fill=1
                )
    
                line = char
                current_y += line_height
    
                # OLEDの下端を超えたら終了
                if current_y + font_size > self.height:
                    return
            else:
                line = test_line
    
        # 最後の行を描画
        if line and current_y + font_size <= self.height:
            self.draw.text(
                (x, current_y),
                line,
                font=font,
                fill=1
            )