# -*- coding: utf-8 -*-
"""T9 Keyboard for Windows — системный предиктивный ввод (в стиле Tolk).

Ctrl+Alt+T — вкл/выкл, 1-9 — набор, Tab — вариант, Enter/Пробел — вставить,
Backspace — стереть, Esc — выключить, Ctrl+Alt+Q — выход."""
import queue
import threading
import tkinter as tk
from tkinter import messagebox
from types import SimpleNamespace

from hooks import hook_thread, type_word
from t9dict import t9_match, RU_GROUPS, EN_GROUPS, DICT_RU, DICT_EN

BG, PANEL, EDGE = "#12163a", "#1c2456", "#2c3670"
ACCENT, GREEN, MUTED, WHITE = "#ffd45e", "#7dffb0", "#8a90b8", "#eef1ff"
FLASH, OFF_DOT, RED = "#4d5ac0", "#5a628f", "#ff8a8a"


class Anim:
    """Простой планировщик плавных изменений для tkinter."""

    def __init__(self, root):
        self.root = root
        self.jobs = {}

    def start(self, name, fn, steps, delay):
        self.cancel(name)
        st = {"i": 0}

        def tick():
            i = st["i"]
            if i > steps:
                self.jobs.pop(name, None)
                return
            fn(i / float(steps))
            st["i"] += 1
            self.jobs[name] = self.root.after(delay, tick)

        tick()

    def cancel(self, name):
        job = self.jobs.pop(name, None)
        if job:
            self.root.after_cancel(job)


def lerp_color(a, b, t):
    pa = [int(a[i:i + 2], 16) for i in (1, 3, 5)]
    pb = [int(b[i:i + 2], 16) for i in (1, 3, 5)]
    return "#" + "".join("%02x" % int(x + (y - x) * t) for x, y in zip(pa, pb))
