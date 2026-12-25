# -*- coding: utf-8 -*-
"""T9 Keyboard for Windows — системный предиктивный ввод (в стиле Tolk).

Ctrl+Alt+T — включить/выключить режим T9.
В режиме T9 цифры 1-9 перехватываются на уровне системы и не попадают
в приложение: вместо них в него печатается выбранное слово.
Enter / Пробел — вставить слово, Tab — следующий вариант,
Backspace — стереть цифру, Esc — выключить режим, Ctrl+Alt+Q — выход."""
import ctypes
import ctypes.wintypes as wt
import queue
import threading
import tkinter as tk
from tkinter import messagebox
from types import SimpleNamespace

user32 = ctypes.windll.user32
kernel32 = ctypes.windll.kernel32

WH_KEYBOARD_LL = 13
WM_KEYDOWN = 0x0100
WM_HOTKEY = 0x0312
MOD_ALT = 0x0001
MOD_CONTROL = 0x0002
VK_BACK, VK_TAB, VK_RETURN, VK_ESCAPE, VK_SPACE = 8, 9, 13, 27, 32
KEYEVENTF_UNICODE = 0x0004
KEYEVENTF_KEYUP = 0x0002


class KBDLLHOOKSTRUCT(ctypes.Structure):
    _fields_ = [("vkCode", wt.DWORD), ("scanCode", wt.DWORD), ("flags", wt.DWORD),
                ("time", wt.DWORD), ("dwExtraInfo", ctypes.c_size_t)]


HOOKPROC = ctypes.WINFUNCTYPE(ctypes.c_longlong, ctypes.c_int, wt.WPARAM,
                              ctypes.POINTER(KBDLLHOOKSTRUCT))

RU_GROUPS = {2: "абвг", 3: "дежз", 4: "ийкл", 5: "мноп", 6: "рсту", 7: "фхцч", 8: "шщыь", 9: "эюя"}
EN_GROUPS = {2: "abc", 3: "def", 4: "ghi", 5: "jkl", 6: "mno", 7: "pqrs", 8: "tuv", 9: "wxyz"}

DICT_RU = """привет пока спасибо хорошо отлично да нет дом игра кино музыка книга школа класс
математика физика история город дорога машина телефон компьютер клавиатура экран время день
ночь утро вечер друг друзья семья мама папа брат сестра кот пёс вода хлеб молоко яблоко стол
стул окно дверь свет огонь спорт футбол хоккей шахматы тетрадь ручка карандаш урок домашка
контрольная тест вопрос ответ задача пример решение число цифра буква слово предложение текст
статья песня фильм сериал мультик персонаж уровень игрок победа поражение очки бонус магия меч
щит дракон герой враг карта мир счастье радость смех память надежда мечта цель план работа
отдых сон еда код программа скрипт питон виндовс гитхаб кликер словарь подсказка
сегодня завтра послезавтра неделя месяц год время свободно занят встреча звонок сообщение
письмо почта интернет сайт страница ссылка фото видео музыка канал новость правда может""".split()

DICT_EN = """hello world game play player score level power magic sword shield dragon hero enemy
map time day night morning evening friend family mother father brother sister cat dog water bread
milk apple table chair window door light dark fire sport football hockey chess book pen pencil
lesson homework test question answer example solution number digit letter word sentence text song
film movie cartoon character victory defeat bonus love happy sad joy memory hope dream goal plan
work rest sleep food code computer phone screen keyboard mouse internet network server client
program script python windows github clicker dictionary suggestion today tomorrow week month
year free busy meeting call message email website page link photo video music channel news""".split()


def t9_match(digits, words, groups):
    """Возвращает слова, буквы которых соответствуют набранным цифрам."""
    out = []
    for w in words:
        if len(w) != len(digits):
            continue
        ok = True
        for ch, d in zip(w, digits):
            if ch not in groups.get(int(d), ""):
                ok = False
                break
        if ok:
            out.append(w)
    return out


def type_word(word):
    """Печатает слово посимвольно в то приложение, где сейчас фокус."""
    for ch in word:
        user32.keybd_event(0, ord(ch), KEYEVENTF_UNICODE, 0)
        user32.keybd_event(0, ord(ch), KEYEVENTF_UNICODE | KEYEVENTF_KEYUP, 0)
    user32.keybd_event(0, ord(" "), KEYEVENTF_UNICODE, 0)
    user32.keybd_event(0, ord(" "), KEYEVENTF_UNICODE | KEYEVENTF_KEYUP, 0)


def hook_thread(app):
    state, events = app.state, app.events
    state.thread_id = kernel32.GetCurrentThreadId()

    def proc(nCode, wParam, lParam):
        if nCode >= 0 and wParam == WM_KEYDOWN:
            vk = lParam.contents.vkCode
            if state.active:
                if 0x31 <= vk <= 0x39:          # цифры 1-9 — набор T9
                    events.put(("digit", chr(vk)))
                    return 1
                if vk in (VK_RETURN, VK_SPACE) and state.digits:
                    events.put(("commit", None))
                    return 1
                if vk == VK_TAB and state.digits:
                    events.put(("next", None))
                    return 1
                if vk == VK_BACK and state.digits:
                    events.put(("back", None))
                    return 1
                if vk == VK_ESCAPE:
                    state.active = False
                    events.put(("toggle", False))
                    return 1
        return user32.CallNextHookEx(None, nCode, wParam, lParam)

    proc_ref = HOOKPROC(proc)
    hook = user32.SetWindowsHookExW(WH_KEYBOARD_LL, proc_ref, kernel32.GetModuleHandleW(None), 0)
    if not hook:
        events.put(("error", "Не удалось установить клавиатурный хук. Закройте программу и запустите снова."))
        return
    if not user32.RegisterHotKey(None, 1, MOD_CONTROL | MOD_ALT, ord("T")):
        events.put(("error", "Горячая клавиша Ctrl+Alt+T занята другой программой."))
    user32.RegisterHotKey(None, 2, MOD_CONTROL | MOD_ALT, ord("Q"))
    msg = wt.MSG()
    while user32.GetMessageW(ctypes.byref(msg), None, 0, 0) > 0:
        if msg.message == WM_HOTKEY:
            if msg.wParam == 1:
                state.active = not state.active
                events.put(("toggle", state.active))
            else:
                events.put(("quit", None))
                user32.PostQuitMessage(0)
    user32.UnhookWindowsHookEx(hook)

class T9App:
    def __init__(self):
        self.events = queue.Queue()
        self.state = SimpleNamespace(active=False, digits="", thread_id=0)
        self.lang = "RU"
        self.digits = ""
        self.matches = []
        self.idx = 0

        self.root = tk.Tk()
        self.root.title("T9 Keyboard")
        self.root.overrideredirect(True)
        self.root.attributes("-topmost", True)
        self.root.attributes("-disabled", True)  # окно не забирает фокус ввода
        self._build_ui()
        self._position()
        self.root.after(80, self._poll)

        threading.Thread(target=hook_thread, args=(self,), daemon=True).start()
        self.root.mainloop()

    def _build_ui(self):
        r = self.root
        self.frame = tk.Frame(r, bg="#1a1f45", bd=2, relief="solid")
        self.frame.pack(fill="both", expand=True)
        self.status = tk.Label(self.frame, text="T9: выключен — Ctrl+Alt+T, чтобы включить",
                               font=("Segoe UI", 11, "bold"), bg="#1a1f45", fg="#8a90b8")
        self.status.pack(pady=(6, 2))
        self.display = tk.Label(self.frame, text="", font=("Consolas", 20, "bold"),
                                bg="#1a1f45", fg="#ffd45e")
        self.display.pack()
        self.suggest = tk.Label(self.frame, text="", font=("Segoe UI", 12),
                                bg="#1a1f45", fg="#7dffb0")
        self.suggest.pack(pady=(2, 8))

    def _position(self):
        w, h = 380, 130
        sw = self.root.winfo_screenwidth()
        sh = self.root.winfo_screenheight()
        self.root.geometry("{}x{}+{}+{}".format(w, h, (sw - w) // 2, sh - h - 90))

    def _poll(self):
        try:
            while True:
                kind, val = self.events.get_nowait()
                if kind == "toggle":
                    self._set_active(val)
                elif kind == "digit":
                    self._digit(val)
                elif kind == "commit":
                    self._commit()
                elif kind == "next":
                    self._next()
                elif kind == "back":
                    self._back()
                elif kind == "error":
                    messagebox.showerror("T9 Keyboard", val)
                elif kind == "quit":
                    self.root.destroy()
                    return
        except queue.Empty:
            pass
        self.root.after(60, self._poll)

    def _set_active(self, on):
        if on:
            self.status.config(text="T9: активен — [{}] Tab=вариант Enter=вставить Esc=выкл".format(self.lang),
                               fg="#7dffb0")
        else:
            self.status.config(text="T9: выключен — Ctrl+Alt+T, чтобы включить", fg="#8a90b8")
            self.digits, self.matches, self.idx = "", [], 0
        self._update()

    def _digit(self, d):
        if not self.state.active or len(self.digits) >= 12:
            return
        self.digits += d
        self.matches = t9_match(self.digits, self._words(), self._groups())
        self.idx = 0
        self._update()

    def _commit(self):
        if self.matches:
            type_word(self.matches[self.idx])
        self.digits = ""
        self.matches, self.idx = [], 0
        self._update()

    def _next(self):
        if self.matches:
            self.idx = (self.idx + 1) % len(self.matches)
            self._update()

    def _back(self):
        if self.digits:
            self.digits = self.digits[:-1]
            self.matches = t9_match(self.digits, self._words(), self._groups()) if self.digits else []
            self.idx = 0
            self._update()

    def _words(self):
        return DICT_RU if self.lang == "RU" else DICT_EN

    def _groups(self):
        return RU_GROUPS if self.lang == "RU" else EN_GROUPS

    def _update(self):
        self.state.digits = self.digits
        self.display.config(text=self.digits if self.digits else "·")
        if self.digits:
            if self.matches:
                self.idx %= len(self.matches)
                self.suggest.config(text=" -> ".join(self.matches) + "  ({} из {})".format(self.idx + 1, len(self.matches)))
            else:
                self.suggest.config(text="нет слов для «{}»".format(self.digits))
        else:
            self.suggest.config(text="")


if __name__ == "__main__":
    
    T9App()
