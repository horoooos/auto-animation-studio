"""Generate and reserve three story pitches per editorial day."""

import argparse
import random
import sqlite3
from datetime import date

SUBJECTS = [
    "часы",
    "деньги",
    "ключи",
    "двери",
    "зеркала",
    "облака",
    "книги",
    "сны",
    "листы календаря",
    "светофоры",
    "окна",
    "фотографии",
    "песни",
    "улицы",
    "воспоминания",
    "почтовые ящики",
    "планеты",
    "ботинки",
    "листы бумаги",
    "реплики в кино",
    "домашние задания",
    "рисунки",
    "зонтики",
    "линии на карте",
    "снежинки",
    "билеты",
    "мосты",
    "поезда",
    "слова",
    "следы",
    "подарки",
    "вопросы",
]
RULES = [
    "начнут обижаться",
    "смогут читать мысли",
    "поменяются местами",
    "исчезнут",
    "начнут петь",
    "станут невидимыми",
    "окажутся съедобными",
    "получат право голоса",
    "научатся врать",
    "начнут спорить с людьми",
    "станут в сто раз больше",
    "вспомнят своё прошлое",
    "перестанут подчиняться времени",
    "обретут двойников",
    "начнут притягивать золото",
    "научатся предсказывать будущее",
    "смогут исполнять желания",
    "превратятся в деньги",
    "начнут стареть",
    "станут прозрачными",
    "объявят забастовку",
    "перейдут на платную подписку",
    "начнут расти на деревьях",
    "обретут собственную гравитацию",
]
PLACES = [
    "на вокзале",
    "в пустыне",
    "в школе",
    "на Луне",
    "в подводном городе",
    "в пекарне",
    "в музее",
    "на необитаемом острове",
    "в поезде",
    "в цирке",
    "на крыше",
    "в парке",
    "в метро",
    "на орбитальной станции",
    "в библиотеке",
    "в кинотеатре",
]
GOALS = [
    "вернуть друга домой",
    "успеть на последний поезд",
    "найти свой дом",
    "спасти семейную пекарню",
    "сдержать обещание",
    "раскрыть тайну записки",
    "доставить подарок",
    "сдать экзамен",
    "найти потерянный голос",
    "доказать, что он настоящий",
    "помириться с братом",
    "вернуть пропавшее лето",
    "найти автора карты",
    "разбудить город",
    "провести концерт",
    "починить старое радио",
]
TWISTS = [
    "цена растёт каждую минуту",
    "у каждого решения две версии",
    "помогает вчерашний соперник",
    "все вокруг знают финал",
    "разгадка была в первой фразе",
    "время идёт наоборот",
    "победить можно только вдвоём",
    "помощник скрывает свою цель",
    "у Макса осталось семь слов",
    "остальные видят всё иначе",
    "исчезает одно воспоминание",
    "последний шанс достаётся другу",
]


def plan(db, day):
    date.fromisoformat(day)
    db.execute(
        "CREATE TABLE IF NOT EXISTS ideas(day TEXT,slot TEXT,subject TEXT,rule TEXT,pitch TEXT, PRIMARY KEY(day,slot), UNIQUE(subject,rule))"
    )
    rng = random.Random(day)
    with db:
        db.execute("BEGIN IMMEDIATE")
        existing = db.execute(
            "SELECT slot,pitch FROM ideas WHERE day=? ORDER BY rowid", (day,)
        ).fetchall()
        if existing:
            return existing
        used = set(db.execute("SELECT subject,rule FROM ideas"))
        options = [
            (s, r)
            for s in SUBJECTS
            for r in RULES
            if (s, r) not in used and not (s == "деньги" and "деньги" in r)
        ]
        rng.shuffle(options)
        result = []
        for slot in ("short-1", "short-2", "long"):
            if not options:
                raise ValueError(
                    "Расширьте список тем. Свободных сочетаний недостаточно."
                )
            s, r = options.pop()
            options = [(a, b) for a, b in options if a != s and b != r]
            pitch = f"А что, если {s} {r}? Макс {rng.choice(PLACES)} пытается {rng.choice(GOALS)}, но {rng.choice(TWISTS)}."
            db.execute("INSERT INTO ideas VALUES(?,?,?,?,?)", (day, slot, s, r, pitch))
            result.append((slot, pitch))
        return result


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("day", nargs="?", default=date.today().isoformat())
    for slot, pitch in plan(sqlite3.connect("ideas.sqlite"), parser.parse_args().day):
        print(slot, pitch)
