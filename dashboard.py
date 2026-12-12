"""Build the public GitHub Pages editorial calendar. Never copy secrets or logs."""

import json
import os
import re
import urllib.request
import xml.etree.ElementTree as ET
from datetime import date, datetime, timedelta, timezone
from pathlib import Path

START = date(2026, 12, 12)
MSK = timezone(timedelta(hours=3))
# Each location carries an actual goal, obstacle and a physical way to test it.
WORLDS = [
    (
        "часы",
        "Вокзал",
        "успеть на последний поезд",
        "время отправления",
        "по сигналу диспетчера",
    ),
    (
        "двери",
        "Отель",
        "вернуться в свой номер",
        "номер комнаты",
        "по рисунку на ключе",
    ),
    (
        "фотографии",
        "Архив",
        "найти снимок бабушки",
        "дату съёмки",
        "по надписи на обороте",
    ),
    ("карты", "Экспедиция", "дойти до маяка", "направление на север", "по компасу"),
    (
        "билеты",
        "Кинотеатр",
        "попасть на премьеру",
        "номер зала",
        "по списку у контролёра",
    ),
    (
        "ценники",
        "Магазин",
        "купить продукты на последние сто рублей",
        "стоимость хлеба",
        "по чеку предыдущего покупателя",
    ),
    (
        "табло",
        "Аэропорт",
        "встретить брата",
        "выход из зоны прилёта",
        "по сообщению от брата",
    ),
    (
        "записки",
        "Кухня",
        "испечь пирог по семейному рецепту",
        "количество сахара",
        "по старой видеозаписи",
    ),
    (
        "указатели",
        "Метро",
        "найти выход к парку",
        "нужное направление",
        "по схеме на стене",
    ),
    (
        "календари",
        "Обсерватория",
        "увидеть затмение",
        "дату затмения",
        "по расчёту астронома",
    ),
    (
        "посылки",
        "Почта",
        "доставить подарок",
        "адрес получателя",
        "по квитанции отправителя",
    ),
    (
        "книги",
        "Библиотека",
        "найти любимую сказку",
        "название сборника",
        "по карточке библиотекаря",
    ),
    (
        "этикетки",
        "Оранжерея",
        "посадить редкий цветок",
        "сорт семян",
        "по фотографии из каталога",
    ),
    ("афиши", "Театр", "успеть на спектакль", "время начала", "по билету"),
    (
        "меню",
        "Кафе",
        "заказать любимый десерт",
        "название десерта",
        "по записи кондитера",
    ),
    (
        "экраны",
        "Стадион",
        "узнать победителя забега",
        "итоговое время",
        "по судейскому протоколу",
    ),
]
# Premise, controlled experiment, payoff.
RULES = [
    (
        "станут видны только в темноте",
        "Макс заслоняет свет курткой. В тени проступают светящиеся символы.",
        "Он складывает из картона козырёк, чтобы остальные тоже смогли увидеть ответ.",
    ),
    (
        "начнут показывать завтрашний день",
        "Макс сравнивает две даты и находит сдвиг ровно на сутки.",
        "Он ставит рядом пометку «Завтра» и сохраняет проверенные данные на сегодня.",
    ),
    (
        "будут менять надписи при каждом моргании",
        "Макс ставит камеру. Каждый раз, когда он моргает, запись фиксирует новую надпись.",
        "Он останавливает запись на совпавшем кадре и делает снимок.",
    ),
    (
        "начнут показывать всё задом наперёд",
        "Макс замечает, что знакомое слово читается справа налево.",
        "Он подносит зеркало и видит ту же надпись, которую только что проверил.",
    ),
    (
        "будут говорить только шёпотом",
        "Макс выключает музыку. Из тишины проступает тихий голос, который читает текст.",
        "Он записывает шёпот на телефон и включает запись погромче.",
    ),
    (
        "будут стирать каждое второе слово",
        "На второй копии Макс добавляет в начало одно слово. Теперь пропадают другие слова.",
        "Он совмещает две копии и восстанавливает текст целиком.",
    ),
    (
        "станут видны только на фото",
        "Видоискатель пуст, но на готовом снимке Макс замечает текст.",
        "Он печатает проверенный снимок и вешает его на видном месте.",
    ),
    (
        "начнут повторять вчерашние данные",
        "Макс находит на записи со вчерашнего дня те же цифры и буквы.",
        "Он переносит сегодняшние данные на обычный лист бумаги.",
    ),
    (
        "начнут терять по букве в секунду",
        "Макс снимает исчезновение на видео и замечает, что последняя буква всегда пропадает первой.",
        "Он прокручивает запись назад до первой целой строки.",
    ),
    (
        "смогут отвечать только «да» или «нет»",
        "Макс задаёт два вопроса с известным ответом. Один раз слышит «да», второй раз «нет».",
        "Он зачитывает проверенный вариант вслух и получает подтверждение.",
    ),
    (
        "будут видны только в отражении",
        "В витрине Макс замечает знакомую строку. Перед самой витриной её нет.",
        "Он поворачивает карманное зеркало так, чтобы строку увидели и другие.",
    ),
    (
        "станут исчезать от шума",
        "Макс хлопает в ладоши. Буквы пропадают и возвращаются в тишине.",
        "Он просит минуту тишины и переписывает ответ на бумагу.",
    ),
]


def calendar(day):
    # Offset each cycle so that neither premise nor location repeats within a day.
    result = []
    for i, slot in enumerate(("11:00", "16:00", "19:00")):
        n = (day - START).days * 3 + i
        if not 0 <= n < len(WORLDS) * len(RULES):
            break
        cycle, place = divmod(n, len(WORLDS))
        s, location, goal, detail, check = WORLDS[place]
        rule, experiment, payoff = RULES[(place + cycle) % len(RULES)]
        result.append(
            dict(
                id=f"{day}-{i}",
                time=slot,
                format="Shorts" if i < 2 else "7–10 мин",
                title=f"А что, если {s} {rule}?",
                location=location,
                beats=[
                    f"Чтобы {goal}, Максу нужно узнать {detail}.",
                    experiment,
                    f"Макс проверяет {detail} {check}.",
                    payoff,
                ],
            )
        )
    return result


CHANNEL = "UCwwUugHb-lGX1S7609XIldg"


def parse_feed(raw):
    root = ET.fromstring(raw)
    if root.findtext("{*}channelId") not in (CHANNEL, CHANNEL[2:]):
        raise ValueError("Wrong channel")
    posts = []
    for row in root.findall("{*}entry"):
        video = row.findtext("{*}videoId") or ""
        if row.findtext("{*}channelId") not in (
            CHANNEL,
            CHANNEL[2:],
        ) or not re.fullmatch("[a-zA-Z0-9_-]{11}", video):
            continue
        stamp = datetime.fromisoformat(row.findtext("{*}published")).astimezone(MSK)
        posts.append(
            dict(video=video, title=row.findtext("{*}title"), date=stamp.isoformat())
        )
    return posts


def feed():
    url = "https://www.youtube.com/feeds/videos.xml?channel_id=" + CHANNEL
    try:
        with urllib.request.urlopen(url, timeout=12) as res:
            return parse_feed(res.read(2000000)), True
    except (OSError, ValueError, ET.ParseError, TypeError):
        print("::warning::YouTube feed unavailable")
        return [], False


def build(now):
    today = now.astimezone(MSK).date()
    days = [
        dict(day=str(day), items=calendar(day))
        for day in (
            START + timedelta(days=i) for i in range(min(65, (today - START).days + 2))
        )
    ]
    return dict(
        days=days,
        channel=CHANNEL,
        updated=now.isoformat(),
        run=os.getenv("GITHUB_RUN_ID", ""),
        today=str(today),
    )


if __name__ == "__main__":
    data = build(datetime.now(timezone.utc))
    data["posts"], data["feedOK"] = feed()
    Path("web/status.json").write_text(
        json.dumps(data, ensure_ascii=False), encoding="utf8"
    )
    if not calendar(date.fromisoformat(data["today"])):
        print("::warning::Editorial bank exhausted")
