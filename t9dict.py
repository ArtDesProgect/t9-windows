# -*- coding: utf-8 -*-
"""Словари и сопоставление цифр для T9 Keyboard."""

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
