# -*- coding: utf-8 -*-
"""T9 Keyboard for Windows - предиктивный ввод как на кнопочных телефонах.
Печатаете цифрами 1-9, программа угадывает слова. Набранный текст
копируется в буфер обмена одной кнопкой."""
import tkinter as tk
from tkinter import messagebox

RU_GROUPS = {2: "абвг", 3: "дежз", 4: "ийкл", 5: "мноп", 6: "рсту", 7: "фхцч", 8: "шщыь", 9: "эюя"}
EN_GROUPS = {2: "abc", 3: "def", 4: "ghi", 5: "jkl", 6: "mno", 7: "pqrs", 8: "tuv", 9: "wxyz"}

DICT_RU = """привет пока спасибо хорошо отлично да нет дом игра кино музыка книга школа класс
математика физика история город дорога машина телефон компьютер клавиатура экран время день
ночь утро вечер друг друзья семья мама папа брат сестра кот пёс вода хлеб молоко яблоко стол
стул окно дверь свет огонь спорт футбол хоккей шахматы тетрадь ручка карандаш урок домашка
контрольная тест вопрос ответ задача пример решение число цифра буква слово предложение текст
статья песня фильм сериал мультик персонаж уровень игрок победа поражение очки бонус магия меч
щит дракон герой враг карта мир счастье радость смех память надежда мечта цель план работа
отдых сон еда код программа скрипт питон виндовс гитхаб кликер словарь подсказка""".split()

DICT_EN = """hello world game play player score level power magic sword shield dragon hero enemy
map time day night morning evening friend family mother father brother sister cat dog water bread
milk apple table chair window door light dark fire sport football hockey chess book pen pencil
lesson homework test question answer example solution number digit letter word sentence text song
film movie cartoon character victory defeat bonus love happy sad joy memory hope dream goal plan
work rest sleep food code computer phone screen keyboard mouse internet network server client
program script python windows github clicker dictionary suggestion""".split()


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


class T9App:
    def __init__(self):
        self.root = tk.Tk()
        self.root.title("T9 Keyboard")
        self.root.geometry("420x560")
        self.root.configure(bg="#10142a")
        self.lang = "RU"
        self.digits = ""
        self.matches = []
        self.match_idx = 0
        self.buffer = ""
        self._build_ui()
        self._update()

    def _build_ui(self):
        r = self.root
        self.output = tk.Text(r, height=5, font=("Segoe UI", 13), bg="#1a1f45", fg="#ffffff",
                              insertbackground="#ffd45e", relief="flat", padx=10, pady=8)
        self.output.pack(fill="x", padx=12, pady=(12, 4))
        self.display = tk.Label(r, text="·", font=("Consolas", 22, "bold"), bg="#10142a", fg="#ffd45e")
        self.display.pack(pady=2)
        self.suggest = tk.Label(r, text="", font=("Segoe UI", 13), bg="#10142a", fg="#7dffb0")
        self.suggest.pack(pady=(0, 6))

        frame = tk.Frame(r, bg="#10142a")
        frame.pack(expand=True, fill="both", padx=12, pady=6)
        self.buttons = {}
        labels = {1: "1 ◔", 2: "2\nABC", 3: "3\nDEF", 4: "4\nGHI", 5: "5\nJKL",
                  6: "6\nMNO", 7: "7\nPQRS", 8: "8\nTUV", 9: "9\nWXYZ",
                  "*": "*", 0: "0 ␣", "#": "#"}
        grid = [(1, 0), (2, 0), (3, 0), (4, 1), (5, 1), (6, 1), (7, 2), (8, 2), (9, 2),
                ("*", 3), (0, 3), ("#", 3)]
        for ch, col in grid:
            b = tk.Button(frame, text=labels[ch], font=("Segoe UI", 12, "bold"), width=6, height=2,
                          bg="#232a5c", fg="#ffffff", activebackground="#33409a", bd=0,
                          command=lambda c=ch: self.on_key(c))
            b.grid(row=col // 3, column=col % 3, padx=4, pady=4, sticky="nsew")
            self.buttons[ch] = b
        for i in range(3):
            frame.columnconfigure(i, weight=1)
            frame.rowconfigure(i, weight=1)

        bar = tk.Frame(r, bg="#10142a")
        bar.pack(fill="x", padx=12, pady=(2, 10))
        for text, cmd in (("⌫", self.on_backspace), ("дальше ▸", self.on_next),
                          ("вставить ⏎", self.on_accept), ("RU/EN", self.on_lang),
                          ("копировать", self.on_copy), ("очистить", self.on_clear)):
            tk.Button(bar, text=text, font=("Segoe UI", 10), bg="#2b1a4a", fg="#ffd45e",
                      bd=0, padx=8, pady=6, command=cmd).pack(side="left", padx=3, expand=True, fill="x")

    def _words(self):
        return DICT_RU if self.lang == "RU" else DICT_EN
    def _groups(self):
        return RU_GROUPS if self.lang == "RU" else EN_GROUPS

    def _update(self):
        groups = self._groups()
        self.display.config(text=self.digits if self.digits else "·")
        if self.digits:
            self.matches = t9_match(self.digits, self._words(), groups)
            if self.matches:
                self.match_idx %= len(self.matches)
                self.suggest.config(text=" -> ".join(self.matches) + "  ({} из {})".format(self.match_idx + 1, len(self.matches)))
            else:
                self.suggest.config(text="нет слов для «%s»" % self.digits)
        else:
            self.matches, self.match_idx = [], 0
            self.suggest.config(text="")

    def on_key(self, ch):
        if ch in "0123456789" and ch != "0":
            self.digits += ch
        elif ch == "0":
            self.on_accept()
        elif ch == "*":
            self.on_backspace()
        elif ch == "#":
            self.on_lang()
        self._update()

    def on_next(self):
        if self.matches:
            self.match_idx = (self.match_idx + 1) % len(self.matches)
            self._update()

    def on_accept(self):
        if self.matches:
            self.buffer += self.matches[self.match_idx] + " "
            self.output.delete("1.0", "end")
            self.output.insert("1.0", self.buffer)
        self.digits = ""
        self._update()

    def on_backspace(self):
        if self.digits:
            self.digits = self.digits[:-1]
        elif self.buffer:
            self.buffer = self.buffer[:-2] if self.buffer.endswith(" ") else self.buffer[:-1]
            self.output.delete("1.0", "end")
            self.output.insert("1.0", self.buffer)
        self._update()

    def on_lang(self):
        self.lang = "EN" if self.lang == "RU" else "RU"
        self.digits = ""
        self._update()

    def on_copy(self):
        self.root.clipboard_clear()
        self.root.clipboard_append(self.buffer)
        messagebox.showinfo("T9", "Текст скопирован - вставьте Ctrl+V в любое приложение")

    def on_clear(self):
        self.buffer, self.digits = "", ""
        self.output.delete("1.0", "end")
        self._update()

    def run(self):
        self.root.mainloop()


if __name__ == "__main__":
    T9App().run()
