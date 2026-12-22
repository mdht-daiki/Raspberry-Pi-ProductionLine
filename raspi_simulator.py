import tkinter as tk
from tkinter import ttk, font

class RaspberryPiSimulator(tk.Tk):
    """GPIOなしで動く入出力パネル。実機用コードから各メソッドを呼び出せます。"""
    def __init__(self, output_controls=True):
        super().__init__()
        self.output_controls = output_controls
        self.key_releases = {}
        self.mouse_pressed = set()
        self.keyboard_pressed = set()
        self.oled_font_family = font.nametofont("TkFixedFont").actual("family")
        self.title('Raspberry Pi 仮想I/Oパネル')
        self.geometry('900x700')
        self.configure(bg='#eef2f7')
        self.switches = [False] * 4
        self.red_leds = [False] * 4
        self.rgb_leds = [(0, 0, 0)] * 2
        self.frequency = 0
        self.duty = 0
        self.on_switch = None
        self._build()

    def _build(self):
        root = ttk.Frame(self, padding=16)
        root.pack(fill='both', expand=True)
        root.columnconfigure(0, weight=1)
        root.columnconfigure(1, weight=1)
        leds = ttk.LabelFrame(root, text='赤LED × 4', padding=12)
        leds.grid(row=0, column=0, sticky='nsew', padx=5, pady=5)
        self.red_canvas = tk.Canvas(leds, width=340, height=100, bg='#182334', highlightthickness=0)
        self.red_canvas.pack(fill='x')
        self.red_items = []
        for i in range(4):
            x = 45 + i * 83
            self.red_items.append(self.red_canvas.create_oval(x-20, 15, x+20, 55, fill='#501d26', outline='#ff6978', width=2))
            self.red_canvas.create_text(x, 75, text=f'LED{i+1}', fill='white')

        rgb = ttk.LabelFrame(root, text='カラーLED × 2 (RGB 0～255)', padding=12)
        rgb.grid(row=0, column=1, sticky='nsew', padx=5, pady=5)
        self.rgb_canvas = tk.Canvas(rgb, width=340, height=85, bg='#182334', highlightthickness=0)
        self.rgb_canvas.pack(fill='x')
        self.rgb_items = []
        for i in range(2):
            x = 85 + i * 170
            self.rgb_items.append(self.rgb_canvas.create_oval(x-22, 8, x+22, 52, fill='#000000', outline='#b5c4d8', width=2))
            self.rgb_canvas.create_text(x, 68, text=f'RGB{i+1}', fill='white')
        controls = ttk.Frame(rgb)
        if self.output_controls:
            controls.pack(fill='x')
        self.rgb_vars = []
        for i in range(2):
            row = ttk.Frame(controls)
            row.pack(fill='x', pady=3)
            ttk.Label(row, text=f'RGB{i+1}', width=6).pack(side='left')
            vals = []
            for channel in 'RGB':
                ttk.Label(row, text=channel).pack(side='left')
                var = tk.IntVar(value=0)
                sp = tk.Spinbox(row, from_=0, to=255, width=4, textvariable=var,
                                command=lambda n=i: self._rgb_from_controls(n))
                sp.pack(side='left', padx=(2, 8))
                sp.bind('<Return>', lambda e, n=i: self._rgb_from_controls(n))
                sp.bind('<FocusOut>', lambda e, n=i: self._rgb_from_controls(n))
                vals.append(var)
            self.rgb_vars.append(vals)

        switches = ttk.LabelFrame(root, text='スイッチ × 4 (押している間 ON、同時押し可)', padding=12)
        switches.grid(row=1, column=0, sticky='nsew', padx=5, pady=5)
        self.switch_buttons = []
        for i in range(4):
            b = tk.Button(switches, text=f'SW{i+1}\nOFF', width=8, height=3, bg='#dbe4f0', relief='raised')
            b.grid(row=0, column=i, padx=3, pady=8, sticky='ew')
            switches.columnconfigure(i, weight=1)
            b.bind('<ButtonPress-1>', lambda e, n=i: self._mouse_switch(n, True))
            b.bind('<ButtonRelease-1>', lambda e, n=i: self._mouse_switch(n, False))
            b.bind('<Leave>', lambda e, n=i: self._mouse_switch(n, False))
            self.switch_buttons.append(b)
        ttk.Label(switches, text='キーボード: 1～4 キーを押す / 離す').grid(row=1, column=0, columnspan=4)
        self.bind_all('<KeyPress>', self._key_press)
        self.bind_all('<KeyRelease>', self._key_release)
        self.bind('<FocusOut>', lambda _: self.after_idle(self._release_on_focus_loss))

        buzzer = ttk.LabelFrame(root, text='ブザー (表示シミュレーション)', padding=12)
        buzzer.grid(row=1, column=1, sticky='nsew', padx=5, pady=5)
        self.freq_var = tk.DoubleVar(value=1000)
        self.duty_var = tk.DoubleVar(value=0)
        ttk.Label(buzzer, text='周波数 (Hz)').pack(anchor='w')
        freq_scale = ttk.Scale(buzzer, from_=20, to=5000, variable=self.freq_var,
                  command=lambda _: self._buzzer_from_controls())
        freq_scale.pack(fill='x')
        if not self.output_controls:
            freq_scale.state(['disabled'])
        ttk.Label(buzzer, text='Duty比 (%)').pack(anchor='w')
        duty_scale = ttk.Scale(buzzer, from_=0, to=100, variable=self.duty_var,
                  command=lambda _: self._buzzer_from_controls())
        duty_scale.pack(fill='x')
        if not self.output_controls:
            duty_scale.state(['disabled'])
        self.buzzer_status = ttk.Label(buzzer, text='OFF')
        self.buzzer_status.pack(anchor='w', pady=5)
        ttk.Label(buzzer, text='※音声出力なし。Duty比は音量そのものではありません。', wraplength=330).pack(anchor='w')

        oled_frame = ttk.LabelFrame(root, text='OLED 128 × 64 (1ピクセルを4倍表示)', padding=12)
        oled_frame.grid(row=2, column=0, columnspan=2, sticky='nsew', padx=5, pady=5)
        self.oled = tk.Canvas(oled_frame, width=512, height=256, bg='black', highlightthickness=1,
                              highlightbackground='#7b8ba0')
        self.oled.pack(pady=5)
        self.oled_pixels = set()
        self.oled_text('Raspberry Pi Simulator', 2, 2)
        self.oled_text('OLED 128x64', 2, 18)
        footer_text = (
            'SW1: START  /  SW2: STOP（仕掛品を排出）  /  SW3・SW4: 未割当'
            if not self.output_controls else
            'API: set_red_led / set_rgb_led / set_switch / read_switch / oled_pixel / oled_text / oled_clear / set_buzzer'
        )
        footer = ttk.Label(root, text=footer_text, wraplength=820)
        footer.grid(row=3, column=0, columnspan=2, pady=5)

    def _check_index(self, index, count):
        if not isinstance(index, int) or not 0 <= index < count:
            raise ValueError(f'index は 0～{count-1} の整数')

    def set_red_led(self, index, on):
        self._check_index(index, 4)
        self.red_leds[index] = bool(on)
        self.red_canvas.itemconfigure(self.red_items[index], fill='#ff304d' if on else '#501d26')

    def set_rgb_led(self, index, r, g, b):
        self._check_index(index, 2)
        rgb = tuple(max(0, min(255, int(v))) for v in (r, g, b))
        self.rgb_leds[index] = rgb
        self.rgb_canvas.itemconfigure(self.rgb_items[index], fill='#%02x%02x%02x' % rgb)
        for var, value in zip(self.rgb_vars[index], rgb):
            var.set(value)

    def _rgb_from_controls(self, index):
        try:
            self.set_rgb_led(index, *(v.get() for v in self.rgb_vars[index]))
        except (ValueError, tk.TclError):
            pass

    def set_switch(self, index, pressed):
        self._check_index(index, 4)
        pressed = bool(pressed)
        if self.switches[index] == pressed:
            return
        self.switches[index] = pressed
        self.switch_buttons[index].configure(text=f'SW{index+1}\n' + ('ON' if pressed else 'OFF'),
            bg='#a5e8b3' if pressed else '#dbe4f0', relief='sunken' if pressed else 'raised')
        if self.on_switch:
            self.on_switch(index, pressed)

    def read_switch(self, index):
        self._check_index(index, 4)
        return self.switches[index]

    def _refresh_switch(self, index):
        self.set_switch(index, index in self.mouse_pressed or index in self.keyboard_pressed)

    def _mouse_switch(self, index, pressed):
        if pressed:
            self.mouse_pressed.add(index)
        else:
            self.mouse_pressed.discard(index)
        self._refresh_switch(index)

    def _key_press(self, event):
        if event.keysym in ('1', '2', '3', '4'):
            index = int(event.keysym) - 1
            pending = self.key_releases.pop(index, None)
            if pending is not None:
                self.after_cancel(pending)
            self.keyboard_pressed.add(index)
            self._refresh_switch(index)

    def _key_release(self, event):
        if event.keysym in ('1', '2', '3', '4'):
            index = int(event.keysym) - 1
            pending = self.key_releases.pop(index, None)
            if pending is not None:
                self.after_cancel(pending)
            # X11 のキーリピートによる Release/Press のペアを吸収。
            self.key_releases[index] = self.after(5, self._finish_key_release, index)

    def _finish_key_release(self, index):
        self.key_releases.pop(index, None)
        self.keyboard_pressed.discard(index)
        self._refresh_switch(index)

    def _release_on_focus_loss(self):
        if self.focus_get() is not None:
            return
        for pending in self.key_releases.values():
            self.after_cancel(pending)
        self.key_releases.clear()
        self.keyboard_pressed.clear()
        self.mouse_pressed.clear()
        for index in range(4):
            self._refresh_switch(index)

    def oled_clear(self):
        self.oled.delete('all')
        self.oled_pixels.clear()

    def oled_pixel(self, x, y, on=True):
        x, y = int(x), int(y)
        if not (0 <= x < 128 and 0 <= y < 64):
            return
        tag = f'p{x}_{y}'
        self.oled.delete(tag)
        if on:
            self.oled.create_rectangle(x*4, y*4, x*4+4, y*4+4, fill='#b5f9ff', outline='', tags=tag)
            self.oled_pixels.add((x, y))
        else:
            self.oled_pixels.discard((x, y))

    def oled_text(self, text, x=0, y=0, font_size=10):
        # Tk Canvas font is a visual approximation, not a hardware font bitmap.
        self.oled.create_text(int(x)*4, int(y)*4, text=str(text), fill='#b5f9ff',
                              anchor='nw', font=(self.oled_font_family, -int(font_size * 4)))

    def set_buzzer(self, frequency, duty):
        self.frequency = max(0.0, float(frequency))
        self.duty = max(0.0, min(100.0, float(duty)))
        self.freq_var.set(min(5000, max(20, self.frequency)))
        self.duty_var.set(self.duty)
        self.buzzer_status.configure(text=f'{self.frequency:.0f} Hz / Duty {self.duty:.2f}% '
                                    + ('ON' if self.frequency > 0 and 0 < self.duty < 100 else 'OFF'))

    def _buzzer_from_controls(self):
        self.set_buzzer(self.freq_var.get(), self.duty_var.get())

if __name__ == '__main__':
    app = RaspberryPiSimulator()
    # デモ: スイッチに対応して赤LEDが点灯
    app.on_switch = lambda index, pressed: app.set_red_led(index, pressed)
    app.mainloop()
