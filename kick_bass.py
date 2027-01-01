# -*- coding: utf-8 -*-
"""Kick/Bass frequency tracker + Ableton MIDI Clock feedback (Closed-Loop).
Dependencies: pip install numpy sounddevice mido python-rtmidi
"""
import json, threading, time, queue, tkinter as tk
from tkinter import ttk
from collections import deque
import numpy as np
import sounddevice as sd
import mido

MATRIX = json.loads(r'''[{"freq_hz":36.0,"bpm_1":67.5,"bpm_2":135.0,"bpm_3":270.0},{"freq_hz":36.5,"bpm_1":68.4375,"bpm_2":136.875,"bpm_3":273.75},{"freq_hz":37.0,"bpm_1":69.375,"bpm_2":138.75,"bpm_3":277.5},{"freq_hz":37.5,"bpm_1":70.3125,"bpm_2":140.625,"bpm_3":281.25},{"freq_hz":38.0,"bpm_1":71.25,"bpm_2":142.5,"bpm_3":285.0},{"freq_hz":38.5,"bpm_1":72.1875,"bpm_2":144.375,"bpm_3":288.75},{"freq_hz":39.0,"bpm_1":73.125,"bpm_2":146.25,"bpm_3":292.5},{"freq_hz":39.5,"bpm_1":74.0625,"bpm_2":148.125,"bpm_3":296.25},{"freq_hz":40.0,"bpm_1":75.0,"bpm_2":150.0,"bpm_3":300.0},{"freq_hz":40.5,"bpm_1":75.9375,"bpm_2":151.875,"bpm_3":303.75},{"freq_hz":41.0,"bpm_1":76.875,"bpm_2":153.75,"bpm_3":307.5},{"freq_hz":41.5,"bpm_1":77.8125,"bpm_2":155.625,"bpm_3":311.25},{"freq_hz":42.0,"bpm_1":78.75,"bpm_2":157.5,"bpm_3":315.0},{"freq_hz":42.5,"bpm_1":79.6875,"bpm_2":159.375,"bpm_3":318.75},{"freq_hz":43.0,"bpm_1":80.625,"bpm_2":161.25,"bpm_3":322.5},{"freq_hz":43.5,"bpm_1":81.5625,"bpm_2":163.125,"bpm_3":326.25},{"freq_hz":44.0,"bpm_1":82.5,"bpm_2":165.0,"bpm_3":330.0},{"freq_hz":44.5,"bpm_1":83.4375,"bpm_2":166.875,"bpm_3":333.75},{"freq_hz":45.0,"bpm_1":84.375,"bpm_2":168.75,"bpm_3":337.5},{"freq_hz":45.5,"bpm_1":85.3125,"bpm_2":170.625,"bpm_3":341.25},{"freq_hz":46.0,"bpm_1":86.25,"bpm_2":172.5,"bpm_3":345.0},{"freq_hz":46.5,"bpm_1":87.1875,"bpm_2":174.375,"bpm_3":348.75},{"freq_hz":47.0,"bpm_1":88.125,"bpm_2":176.25,"bpm_3":null},{"freq_hz":47.5,"bpm_1":89.0625,"bpm_2":178.125,"bpm_3":null},{"freq_hz":48.0,"bpm_1":90.0,"bpm_2":180.0,"bpm_3":null},{"freq_hz":48.5,"bpm_1":90.9375,"bpm_2":181.875,"bpm_3":null},{"freq_hz":49.0,"bpm_1":91.875,"bpm_2":183.75,"bpm_3":null},{"freq_hz":49.5,"bpm_1":92.8125,"bpm_2":185.625,"bpm_3":null},{"freq_hz":50.0,"bpm_1":93.75,"bpm_2":187.5,"bpm_3":null},{"freq_hz":50.5,"bpm_1":94.6875,"bpm_2":189.375,"bpm_3":null},{"freq_hz":51.0,"bpm_1":95.625,"bpm_2":191.25,"bpm_3":null},{"freq_hz":51.5,"bpm_1":96.5625,"bpm_2":193.125,"bpm_3":null},{"freq_hz":52.0,"bpm_1":97.5,"bpm_2":195.0,"bpm_3":null},{"freq_hz":52.5,"bpm_1":98.4375,"bpm_2":196.875,"bpm_3":null},{"freq_hz":53.0,"bpm_1":99.375,"bpm_2":198.75,"bpm_3":null},{"freq_hz":53.5,"bpm_1":100.3125,"bpm_2":200.625,"bpm_3":null},{"freq_hz":54.0,"bpm_1":101.25,"bpm_2":202.5,"bpm_3":null},{"freq_hz":54.5,"bpm_1":102.1875,"bpm_2":204.375,"bpm_3":null},{"freq_hz":55.0,"bpm_1":103.125,"bpm_2":206.25,"bpm_3":null},{"freq_hz":55.5,"bpm_1":104.0625,"bpm_2":208.125,"bpm_3":null},{"freq_hz":56.0,"bpm_1":105.0,"bpm_2":210.0,"bpm_3":null},{"freq_hz":56.5,"bpm_1":105.9375,"bpm_2":211.875,"bpm_3":null},{"freq_hz":57.0,"bpm_1":106.875,"bpm_2":213.75,"bpm_3":null},{"freq_hz":57.5,"bpm_1":107.8125,"bpm_2":215.625,"bpm_3":null},{"freq_hz":58.0,"bpm_1":108.75,"bpm_2":217.5,"bpm_3":null},{"freq_hz":58.5,"bpm_1":109.6875,"bpm_2":219.375,"bpm_3":null},{"freq_hz":59.0,"bpm_1":110.625,"bpm_2":221.25,"bpm_3":null},{"freq_hz":59.5,"bpm_1":111.5625,"bpm_2":223.125,"bpm_3":null},{"freq_hz":60.0,"bpm_1":112.5,"bpm_2":225.0,"bpm_3":null},{"freq_hz":60.5,"bpm_1":113.4375,"bpm_2":226.875,"bpm_3":null},{"freq_hz":61.0,"bpm_1":114.375,"bpm_2":228.75,"bpm_3":null},{"freq_hz":61.5,"bpm_1":115.3125,"bpm_2":230.625,"bpm_3":null},{"freq_hz":62.0,"bpm_1":116.25,"bpm_2":232.5,"bpm_3":null},{"freq_hz":62.5,"bpm_1":117.1875,"bpm_2":234.375,"bpm_3":null},{"freq_hz":63.0,"bpm_1":118.125,"bpm_2":236.25,"bpm_3":null},{"freq_hz":63.5,"bpm_1":119.0625,"bpm_2":238.125,"bpm_3":null},{"freq_hz":64.0,"bpm_1":60.0,"bpm_2":120.0,"bpm_3":240.0},{"freq_hz":64.5,"bpm_1":60.46875,"bpm_2":120.9375,"bpm_3":241.875},{"freq_hz":65.0,"bpm_1":60.9375,"bpm_2":121.875,"bpm_3":243.75},{"freq_hz":65.5,"bpm_1":61.40625,"bpm_2":122.8125,"bpm_3":245.625},{"freq_hz":66.0,"bpm_1":61.875,"bpm_2":123.75,"bpm_3":247.5},{"freq_hz":66.5,"bpm_1":62.34375,"bpm_2":124.6875,"bpm_3":249.375},{"freq_hz":67.0,"bpm_1":62.8125,"bpm_2":125.625,"bpm_3":251.25},{"freq_hz":67.5,"bpm_1":63.28125,"bpm_2":126.5625,"bpm_3":253.125},{"freq_hz":68.0,"bpm_1":63.75,"bpm_2":127.5,"bpm_3":255.0},{"freq_hz":68.5,"bpm_1":64.21875,"bpm_2":128.4375,"bpm_3":256.875},{"freq_hz":69.0,"bpm_1":64.6875,"bpm_2":129.375,"bpm_3":258.75},{"freq_hz":69.5,"bpm_1":65.15625,"bpm_2":130.3125,"bpm_3":260.625},{"freq_hz":70.0,"bpm_1":65.625,"bpm_2":131.25,"bpm_3":262.5},{"freq_hz":70.5,"bpm_1":66.09375,"bpm_2":132.1875,"bpm_3":264.375},{"freq_hz":71.0,"bpm_1":66.5625,"bpm_2":133.125,"bpm_3":266.25},{"freq_hz":71.5,"bpm_1":67.03125,"bpm_2":134.0625,"bpm_3":268.125},{"freq_hz":72.0,"bpm_1":67.5,"bpm_2":135.0,"bpm_3":270.0},{"freq_hz":72.5,"bpm_1":67.96875,"bpm_2":135.9375,"bpm_3":271.875},{"freq_hz":73.0,"bpm_1":68.4375,"bpm_2":136.875,"bpm_3":273.75},{"freq_hz":73.5,"bpm_1":68.90625,"bpm_2":137.8125,"bpm_3":275.625},{"freq_hz":74.0,"bpm_1":69.375,"bpm_2":138.75,"bpm_3":277.5},{"freq_hz":74.5,"bpm_1":69.84375,"bpm_2":139.6875,"bpm_3":279.375},{"freq_hz":75.0,"bpm_1":70.3125,"bpm_2":140.625,"bpm_3":281.25},{"freq_hz":75.5,"bpm_1":70.78125,"bpm_2":141.5625,"bpm_3":283.125},{"freq_hz":76.0,"bpm_1":71.25,"bpm_2":142.5,"bpm_3":285.0},{"freq_hz":76.5,"bpm_1":71.71875,"bpm_2":143.4375,"bpm_3":286.875},{"freq_hz":77.0,"bpm_1":72.1875,"bpm_2":144.375,"bpm_3":288.75},{"freq_hz":77.5,"bpm_1":72.65625,"bpm_2":145.3125,"bpm_3":290.625},{"freq_hz":78.0,"bpm_1":73.125,"bpm_2":146.25,"bpm_3":292.5},{"freq_hz":78.5,"bpm_1":73.59375,"bpm_2":147.1875,"bpm_3":294.375},{"freq_hz":79.0,"bpm_1":74.0625,"bpm_2":148.125,"bpm_3":296.25},{"freq_hz":79.5,"bpm_1":74.53125,"bpm_2":149.0625,"bpm_3":298.125},{"freq_hz":80.0,"bpm_1":75.0,"bpm_2":150.0,"bpm_3":300.0},{"freq_hz":80.5,"bpm_1":75.46875,"bpm_2":150.9375,"bpm_3":301.875},{"freq_hz":81.0,"bpm_1":75.9375,"bpm_2":151.875,"bpm_3":303.75},{"freq_hz":81.5,"bpm_1":76.40625,"bpm_2":152.8125,"bpm_3":305.625},{"freq_hz":82.0,"bpm_1":76.875,"bpm_2":153.75,"bpm_3":307.5},{"freq_hz":82.5,"bpm_1":77.34375,"bpm_2":154.6875,"bpm_3":309.375},{"freq_hz":83.0,"bpm_1":77.8125,"bpm_2":155.625,"bpm_3":311.25},{"freq_hz":83.5,"bpm_1":78.28125,"bpm_2":156.5625,"bpm_3":313.125},{"freq_hz":84.0,"bpm_1":78.75,"bpm_2":157.5,"bpm_3":315.0},{"freq_hz":84.5,"bpm_1":79.21875,"bpm_2":158.4375,"bpm_3":316.875},{"freq_hz":85.0,"bpm_1":79.6875,"bpm_2":159.375,"bpm_3":318.75},{"freq_hz":85.5,"bpm_1":80.15625,"bpm_2":160.3125,"bpm_3":320.625},{"freq_hz":86.0,"bpm_1":80.625,"bpm_2":161.25,"bpm_3":322.5},{"freq_hz":86.5,"bpm_1":81.09375,"bpm_2":162.1875,"bpm_3":324.375},{"freq_hz":87.0,"bpm_1":81.5625,"bpm_2":163.125,"bpm_3":326.25},{"freq_hz":87.5,"bpm_1":82.03125,"bpm_2":164.0625,"bpm_3":328.125},{"freq_hz":88.0,"bpm_1":82.5,"bpm_2":165.0,"bpm_3":330.0},{"freq_hz":88.5,"bpm_1":82.96875,"bpm_2":165.9375,"bpm_3":331.875},{"freq_hz":89.0,"bpm_1":83.4375,"bpm_2":166.875,"bpm_3":333.75},{"freq_hz":89.5,"bpm_1":83.90625,"bpm_2":167.8125,"bpm_3":335.625},{"freq_hz":90.0,"bpm_1":84.375,"bpm_2":168.75,"bpm_3":337.5},{"freq_hz":90.5,"bpm_1":84.84375,"bpm_2":169.6875,"bpm_3":339.375},{"freq_hz":91.0,"bpm_1":85.3125,"bpm_2":170.625,"bpm_3":341.25},{"freq_hz":91.5,"bpm_1":85.78125,"bpm_2":171.5625,"bpm_3":343.125},{"freq_hz":92.0,"bpm_1":86.25,"bpm_2":172.5,"bpm_3":345.0},{"freq_hz":92.5,"bpm_1":86.71875,"bpm_2":173.4375,"bpm_3":346.875},{"freq_hz":93.0,"bpm_1":87.1875,"bpm_2":174.375,"bpm_3":348.75},{"freq_hz":93.5,"bpm_1":87.65625,"bpm_2":175.3125,"bpm_3":null},{"freq_hz":94.0,"bpm_1":88.125,"bpm_2":176.25,"bpm_3":null},{"freq_hz":94.5,"bpm_1":88.59375,"bpm_2":177.1875,"bpm_3":null},{"freq_hz":95.0,"bpm_1":89.0625,"bpm_2":178.125,"bpm_3":null},{"freq_hz":95.5,"bpm_1":89.53125,"bpm_2":179.0625,"bpm_3":null},{"freq_hz":96.0,"bpm_1":90.0,"bpm_2":180.0,"bpm_3":null},{"freq_hz":96.5,"bpm_1":90.46875,"bpm_2":180.9375,"bpm_3":null},{"freq_hz":97.0,"bpm_1":90.9375,"bpm_2":181.875,"bpm_3":null},{"freq_hz":97.5,"bpm_1":91.40625,"bpm_2":182.8125,"bpm_3":null},{"freq_hz":98.0,"bpm_1":91.875,"bpm_2":183.75,"bpm_3":null},{"freq_hz":98.5,"bpm_1":92.34375,"bpm_2":184.6875,"bpm_3":null},{"freq_hz":99.0,"bpm_1":92.8125,"bpm_2":185.625,"bpm_3":null},{"freq_hz":99.5,"bpm_1":93.28125,"bpm_2":186.5625,"bpm_3":null},{"freq_hz":100.0,"bpm_1":93.75,"bpm_2":187.5,"bpm_3":null}]''')

# MIDI Channel 1 (индекс 0)
CC = {
    "bpm": 1,       # Absolute 0..127 -> 60..350 BPM
    "bpm_fine": 2,  # Relative (Signed Bit 2) -> дробная часть BPM
    "kick": 3,      # Absolute 0..127 внутри ограничения 33-90 (35..70 Гц)
    "bass": 5,      # Absolute 0..127 внутри ограничения 33-43 (35..70 Гц)
}
MIDI_CHANNEL = 0

VB_CABLE_NAME_PART = 'CABLE Output'
MIDI_CLOCK_PORT_PREFIX = 'Ableton_Clock_Out'
MIDI_CC_PORT_PREFIX = 'AI_Knob_In'

BPM_MIN, BPM_MAX = 60.0, 350.0
FREQ_MAP_MIN, FREQ_MAP_MAX = 35.0, 70.0  # Ограниченный диапазон 35..70 Гц -> CC 0..127

# Загрублённый допуск и мягкий шаг, чтобы ручки не перескакивали цель
FREQ_TOLERANCE_HZ = 1.0       # Коридор +-1.0 Гц: внутри него CC не дёргается
KP_CC_PER_HZ = 0.85           # Плавный коэффициент (не перелетает цель)
MAX_CC_STEP = 3.0             # Не более 3 единиц CC за один шаг коррекции
MIN_RMS_LEVEL = 0.0015        # Порог тишины

NOTE_NAMES = ['C', 'C#', 'D', 'D#', 'E', 'F', 'F#', 'G', 'G#', 'A', 'A#', 'B']


def hz_to_note_str(hz):
    """Переводит частоту в Гц в ближайшую ноту с отклонением в центах."""
    if hz is None or hz <= 0:
        return ''
    midi_num = 69.0 + 12.0 * np.log2(hz / 440.0)
    nearest = int(round(midi_num))
    cents = int(round((midi_num - nearest) * 100.0))
    name = NOTE_NAMES[nearest % 12]
    octave = (nearest // 12) - 1
    sign = '+' if cents >= 0 else ''
    return f'{name}{octave} ({sign}{cents}c)'


def find_vb_cable_input():
    for index, dev in enumerate(sd.query_devices()):
        if dev['max_input_channels'] >= 2 and VB_CABLE_NAME_PART in dev['name']:
            return index, dev['name']
    raise RuntimeError("Не найден стереовход VB-Audio: устройство 'CABLE Output'")


def find_loopmidi_port_names():
    inputs = [name for name in mido.get_input_names()
              if name.startswith(MIDI_CLOCK_PORT_PREFIX)]
    outputs = [name for name in mido.get_output_names()
               if name.startswith(MIDI_CC_PORT_PREFIX)]
    if not inputs:
        raise RuntimeError("Не найден MIDI-вход loopMIDI 'Ableton_Clock_Out'")
    if not outputs:
        raise RuntimeError("Не найден MIDI-выход loopMIDI 'AI_Knob_In'")
    return inputs[0], outputs[0]


class App:
    def __init__(self, root):
        self.root = root
        root.title('Kick / Bass Tracker — Closed-Loop Pitch & BPM')
        root.geometry('740x480')
        self.audio = None
        self.midi_in = None
        self.midi_out = None
        self.running = False
        self.audio_lock = threading.Lock()
        self.audio_chunks = deque(maxlen=200)
        self.sample_rate = 48000

        self.clock_lock = threading.Lock()
        self.tick_times = deque(maxlen=1024)
        self.last_clock_time = 0.0
        self.beat_count = 0
        self.last_analysis_beat = 0

        self.freq_history_kick = deque(maxlen=6)
        self.freq_history_bass = deque(maxlen=6)

        self.bpm = None
        self.kick_hz = None
        self.bass_hz = None
        self.target_bpm = None
        self.target_kick = None
        self.target_bass = None

        self.kick_cc_pos = None
        self.bass_cc_pos = None
        self.last_sent_kick_cc = None
        self.last_sent_bass_cc = None
        self.last_target_freq = None

        self.last_fine_tenth = 0
        self.msgq = queue.Queue()
        self.last_audio_analysis = 0.0

        # Чекбоксы отправки MIDI коррекции
        self.send_bpm_var = tk.BooleanVar(value=True)
        self.send_kick_var = tk.BooleanVar(value=True)
        self.send_bass_var = tk.BooleanVar(value=True)

        self.window_var = tk.IntVar(value=1)
        self.analysis_beats = 1
        self.status_var = tk.StringVar(value='Остановлено')
        self._build_ui()
        self.root.after(100, self.update_ui)
        self.root.after(250, self.start)

    def _build_ui(self):
        self.root.configure(padx=10, pady=8)

        # Блок чекбоксов отправки MIDI
        midi_ctrl = ttk.LabelFrame(self.root, text='Отправка MIDI коррекции')
        midi_ctrl.pack(fill='x', padx=4, pady=5)
        ttk.Checkbutton(
            midi_ctrl, text='BPM (CC 1 / CC 2)', variable=self.send_bpm_var
        ).pack(side='left', padx=14, pady=5)
        ttk.Checkbutton(
            midi_ctrl, text='Kick Pitch (CC 3)', variable=self.send_kick_var
        ).pack(side='left', padx=14, pady=5)
        ttk.Checkbutton(
            midi_ctrl, text='Bass Pitch (CC 5)', variable=self.send_bass_var
        ).pack(side='left', padx=14, pady=5)

        settings = ttk.LabelFrame(self.root, text='Сглаживание и частота коррекции')
        settings.pack(fill='x', padx=4, pady=5)
        ttk.Label(settings, text='Окно анализа (в битах):').pack(side='left', padx=8)
        self.window_scale = ttk.Scale(
            settings, from_=1, to=4, orient='horizontal', command=self.on_slider
        )
        self.window_scale.set(1)
        self.window_scale.pack(side='left', fill='x', expand=True, padx=8)
        self.window_label = ttk.Label(settings, text='1 бит')
        self.window_label.pack(side='left', padx=12)

        readings = ttk.LabelFrame(self.root, text='Анализ и автоподстройка (±1.0 Гц)')
        readings.pack(fill='both', expand=True, padx=4, pady=5)
        self.labels = {}
        items = [
            ('bpm', 'Ableton BPM по MIDI Clock'),
            ('target_bpm', 'Целевой BPM матрицы'),
            ('kick_hz', 'Kick — измеренная частота (L)'),
            ('target_kick', 'Kick — целевая частота / CC'),
            ('bass_hz', 'Bass — измеренная частота (R)'),
            ('target_bass', 'Bass — целевая частота / CC'),
        ]
        for i, (key, title) in enumerate(items):
            ttk.Label(readings, text=title + ':').grid(
                row=i, column=0, sticky='w', padx=12, pady=7
            )
            value_label = ttk.Label(readings, text='—', font=('Segoe UI', 11, 'bold'))
            value_label.grid(row=i, column=1, sticky='w', padx=12, pady=7)
            self.labels[key] = value_label

        bottom = ttk.Frame(self.root)
        bottom.pack(fill='x', padx=4, pady=6)
        self.start_btn = ttk.Button(bottom, text='Старт', command=self.start)
        self.start_btn.pack(side='left', padx=5)
        self.stop_btn = ttk.Button(
            bottom, text='Стоп', command=self.stop, state='disabled'
        )
        self.stop_btn.pack(side='left', padx=5)
        ttk.Label(bottom, textvariable=self.status_var).pack(side='right', padx=8)

    def on_slider(self, value):
        n = max(1, min(4, int(round(float(value)))))
        self.window_var.set(n)
        self.analysis_beats = n
        self.window_label.config(text=f'{n} бит' if n == 1 else f'{n} бита')

    def start(self):
        if self.running:
            return
        errors = []
        try:
            audio_id, audio_name = find_vb_cable_input()
            self.audio = sd.InputStream(
                device=audio_id,
                channels=2,
                samplerate=self.sample_rate,
                blocksize=2048,
                callback=self.on_audio
            )
            self.audio.start()
        except Exception as e:
            errors.append(f'Аудио: {e}')
            self.audio = None

        try:
            clock_name, output_name = find_loopmidi_port_names()
            self.midi_out = mido.open_output(output_name)
            self.midi_in = mido.open_input(clock_name, callback=self.on_midi)
        except Exception as e:
            errors.append(f'MIDI: {e}')
            for obj in (self.midi_in, self.midi_out):
                try:
                    if obj:
                        obj.close()
                except Exception:
                    pass
            self.midi_in = self.midi_out = None

        self.running = self.audio is not None or self.midi_in is not None
        if self.running:
            self.start_btn.config(state='disabled')
            self.stop_btn.config(state='normal')
            if errors:
                self.status_var.set(' | '.join(errors))
            else:
                self.status_var.set(f'Подключено: {audio_name} | {clock_name} → {output_name}')
        else:
            self.status_var.set('Ошибка подключения: ' + ' | '.join(errors))

    def stop(self):
        self.running = False
        for obj in (self.audio, self.midi_in, self.midi_out):
            try:
                if obj:
                    obj.close()
            except Exception:
                pass
        self.audio = self.midi_in = self.midi_out = None
        self.status_var.set('Остановлено')
        self.start_btn.config(state='normal')
        self.stop_btn.config(state='disabled')

    def on_audio(self, indata, frames, timing, status):
        with self.audio_lock:
            self.audio_chunks.append(indata.copy())

    def on_midi(self, msg):
        if msg.type != 'clock':
            return
        now = time.perf_counter()
        with self.clock_lock:
            self.tick_times.append(now)
            self.last_clock_time = now

            window = 3.0
            while self.tick_times and now - self.tick_times[0] > window:
                self.tick_times.popleft()

            if len(self.tick_times) >= 12:
                elapsed = self.tick_times[-1] - self.tick_times[0]
                if elapsed >= 0.20:
                    measured_bpm = 60.0 * (len(self.tick_times) - 1) / (24.0 * elapsed)
                    if 30.0 <= measured_bpm <= 400.0:
                        if self.bpm is None or abs(measured_bpm - self.bpm) >= 0.5:
                            self.bpm = measured_bpm

            self._tick_counter = getattr(self, '_tick_counter', 0) + 1
            if self._tick_counter % 24 == 0:
                self.beat_count += 1
                n = self.analysis_beats
                if self.beat_count - self.last_analysis_beat >= n:
                    self.last_analysis_beat = self.beat_count
                    self.msgq.put(('analyze', n))

    def estimate_peak(self, x, sr, low=30.0, high=120.0):
        if len(x) < 4096:
            return None
        x = np.asarray(x, dtype=np.float64)
        rms = float(np.sqrt(np.mean(x ** 2)))
        if rms < MIN_RMS_LEVEL:
            return None
        x = x - np.mean(x)
        x = x * np.hanning(len(x))
        n_fft = len(x) * 4
        spec = np.abs(np.fft.rfft(x, n=n_fft))
        freqs = np.fft.rfftfreq(n_fft, 1.0 / sr)
        mask = (freqs >= low) & (freqs <= high)
        if not np.any(mask):
            return None
        ids = np.where(mask)[0]
        k = ids[int(np.argmax(spec[mask]))]
        if 1 <= k < len(spec) - 1:
            a, b, c = np.log(spec[k - 1:k + 2] + 1e-12)
            den = a - 2 * b + c
            delta = 0.5 * (a - c) / den if abs(den) > 1e-12 else 0.0
        else:
            delta = 0.0
        return float((k + delta) * sr / n_fft)

    def analyze(self, n=1):
        with self.audio_lock:
            if not self.audio_chunks:
                return
            data = np.concatenate(list(self.audio_chunks), axis=0)

        take = min(len(data), int(self.sample_rate * 1.4))
        data = data[-take:]

        fk = self.estimate_peak(data[:, 0], self.sample_rate, low=32.0, high=110.0)
        fb = self.estimate_peak(data[:, 1], self.sample_rate, low=32.0, high=110.0)

        if fk is not None:
            self.freq_history_kick.append(fk)
        if fb is not None:
            self.freq_history_bass.append(fb)

        # Берём медиану последних (n + 1) замеров, чтобы отсечь выбросы от удара бочки
        win = max(2, min(6, int(n) + 1))
        if self.freq_history_kick:
            self.kick_hz = float(np.median(list(self.freq_history_kick)[-win:]))
        if self.freq_history_bass:
            self.bass_hz = float(np.median(list(self.freq_history_bass)[-win:]))

        self.match_matrix()
        self.send_cc()

    def match_matrix(self):
        if self.bpm is None:
            return
        candidates = []
        for row in MATRIX:
            freq_hz = float(row['freq_hz'])
            if not 36.0 <= freq_hz <= 64.0:
                continue
            for col in ('bpm_1', 'bpm_2', 'bpm_3'):
                val = row.get(col)
                if val is not None and np.isfinite(float(val)):
                    candidates.append((float(val), float(row['freq_hz'])))
        if not candidates:
            return
        bpm_val, freq = min(candidates, key=lambda x: abs(x[0] - self.bpm))
        self.target_bpm = round(bpm_val, 1)
        self.target_kick = freq
        self.target_bass = freq

    @staticmethod
    def clamp7(x):
        return max(0, min(127, int(round(x))))

    @staticmethod
    def freq_to_initial_cc(hz):
        ratio = (hz - FREQ_MAP_MIN) / (FREQ_MAP_MAX - FREQ_MAP_MIN)
        return float(max(0.0, min(127.0, ratio * 127.0)))

    def adjust_channel_cc(self, current_pos, measured_hz, target_hz):
        if current_pos is None:
            current_pos = self.freq_to_initial_cc(target_hz)

        if measured_hz is None:
            return current_pos

        error = target_hz - measured_hz
        # Загрубление +-1.0 Гц: если попали в коридор, ручку больше не трогаем
        if abs(error) <= FREQ_TOLERANCE_HZ:
            return current_pos

        step = np.clip(error * KP_CC_PER_HZ, -MAX_CC_STEP, MAX_CC_STEP)
        return float(max(0.0, min(127.0, current_pos + step)))

    def send_cc(self):
        if not self.midi_out or self.target_bpm is None:
            return

        # 1. BPM (CC 1 + CC 2)
        if self.send_bpm_var.get():
            whole = int(np.floor(self.target_bpm))
            fine_tenth = max(0, min(9, int(round((self.target_bpm - whole) * 10))))
            v1 = self.clamp7((whole - BPM_MIN) / (BPM_MAX - BPM_MIN) * 127.0)
            self.midi_out.send(mido.Message(
                'control_change', channel=MIDI_CHANNEL,
                control=CC['bpm'], value=v1
            ))

            delta = fine_tenth - self.last_fine_tenth
            if delta:
                direction = 1 if delta > 0 else -1
                remaining = abs(delta)
                while remaining:
                    step = min(63, remaining)
                    encoded = step if direction > 0 else (64 | step)
                    self.midi_out.send(mido.Message(
                        'control_change', channel=MIDI_CHANNEL,
                        control=CC['bpm_fine'], value=encoded
                    ))
                    remaining -= step
            self.last_fine_tenth = fine_tenth

        # Сброс истории при смене целевой частоты матрицы
        if self.target_kick != self.last_target_freq:
            self.last_target_freq = self.target_kick
            self.freq_history_kick.clear()
            self.freq_history_bass.clear()

        # 2. Kick (CC 3)
        if self.send_kick_var.get():
            if self.kick_cc_pos is None:
                self.kick_cc_pos = self.freq_to_initial_cc(self.target_kick)
            self.kick_cc_pos = self.adjust_channel_cc(
                self.kick_cc_pos, self.kick_hz, self.target_kick
            )
            k_val = self.clamp7(self.kick_cc_pos)
            # Отправляем только если значение CC реально изменилось
            if k_val != self.last_sent_kick_cc:
                self.midi_out.send(mido.Message(
                    'control_change', channel=MIDI_CHANNEL,
                    control=CC['kick'], value=k_val
                ))
                self.last_sent_kick_cc = k_val
        else:
            self.kick_cc_pos = None
            self.last_sent_kick_cc = None

        # 3. Bass (CC 5)
        if self.send_bass_var.get():
            if self.bass_cc_pos is None:
                self.bass_cc_pos = self.freq_to_initial_cc(self.target_bass)
            self.bass_cc_pos = self.adjust_channel_cc(
                self.bass_cc_pos, self.bass_hz, self.target_bass
            )
            b_val = self.clamp7(self.bass_cc_pos)
            if b_val != self.last_sent_bass_cc:
                self.midi_out.send(mido.Message(
                    'control_change', channel=MIDI_CHANNEL,
                    control=CC['bass'], value=b_val
                ))
                self.last_sent_bass_cc = b_val
        else:
            self.bass_cc_pos = None
            self.last_sent_bass_cc = None

    def update_ui(self):
        with self.clock_lock:
            if self.last_clock_time and time.perf_counter() - self.last_clock_time > 1.5:
                self.bpm = None
                self.tick_times.clear()
                self.last_clock_time = 0.0

        while not self.msgq.empty():
            try:
                self.msgq.get_nowait()
            except queue.Empty:
                break

        # Интервал 0.55 с даёт буферу аудио обновиться после сдвига ручки в DAW
        if self.running and (time.perf_counter() - self.last_audio_analysis) >= 0.55:
            self.last_audio_analysis = time.perf_counter()
            try:
                self.analyze(self.analysis_beats)
            except Exception as e:
                self.status_var.set(f'Ошибка анализа аудио: {e}')

        self.labels['bpm'].config(text='—' if self.bpm is None else f'{self.bpm:.2f}')
        self.labels['target_bpm'].config(text='—' if self.target_bpm is None else f'{self.target_bpm:.1f}')

        if self.kick_hz is None:
            self.labels['kick_hz'].config(text='—')
        else:
            self.labels['kick_hz'].config(text=f'{self.kick_hz:.1f} Гц  [{hz_to_note_str(self.kick_hz)}]')

        if self.target_kick is None:
            self.labels['target_kick'].config(text='—')
        else:
            cc_txt = f'CC {self.last_sent_kick_cc}' if self.send_kick_var.get() and self.last_sent_kick_cc is not None else 'выкл'
            self.labels['target_kick'].config(
                text=f'{self.target_kick:.1f} Гц  [{hz_to_note_str(self.target_kick)}]  ({cc_txt})'
            )

        if self.bass_hz is None:
            self.labels['bass_hz'].config(text='—')
        else:
            self.labels['bass_hz'].config(text=f'{self.bass_hz:.1f} Гц  [{hz_to_note_str(self.bass_hz)}]')

        if self.target_bass is None:
            self.labels['target_bass'].config(text='—')
        else:
            cc_txt = f'CC {self.last_sent_bass_cc}' if self.send_bass_var.get() and self.last_sent_bass_cc is not None else 'выкл'
            self.labels['target_bass'].config(
                text=f'{self.target_bass:.1f} Гц  [{hz_to_note_str(self.target_bass)}]  ({cc_txt})'
            )

        self.root.after(100, self.update_ui)

    def close(self):
        self.stop()
        self.root.destroy()


if __name__ == '__main__':
    root = tk.Tk()
    app = App(root)
    root.protocol('WM_DELETE_WINDOW', app.close)
    root.mainloop()
