"""Build the public GitHub Pages editorial calendar. Never copy secrets or logs."""

import json
import os
import re
import urllib.request
import xml.etree.ElementTree as ET
from datetime import UTC, date, datetime, timedelta, timezone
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


PREMIERE = [
    (
        "А что, если часы видны только в темноте?",
        [
            "На вокзале сменили расписание. Макс должен успеть на последний поезд, но все циферблаты пусты.",
            "В тени проходящего поезда на секунду вспыхивают цифры. Макс накрывает часы курткой и видит время.",
            "На посадку осталась минута. У кассы спорят пассажиры, которые тоже не видят часы.",
            "Макс надевает на часы картонную коробку с прорезью. Теперь видят все. В вагон он прыгает последним.",
        ],
    ),
    (
        "А что, если за дверью отеля уже завтра?",
        [
            "Макс слышит из номера собственный голос. Через щель он видит себя за завтраком в пятницу. Сегодня четверг.",
            "Он просовывает под дверь чистый лист. С той стороны лист возвращается с пятном от варенья и запиской о цене лишней ночи.",
            "Если переступить порог, он пропустит сегодняшний концерт. Макс оставляет чемодан у администратора и идёт прямо в зал.",
            "Утром он заселяется. Под дверью шуршит листок. Макс ставит на него банку варенья и пишет вчерашнему себе, сколько стоит лишняя ночь.",
        ],
    ),
    (
        "А что, если семейные фото стираются при каждом взгляде?",
        [
            "К юбилею бабушки Макс хочет восстановить семейную фотографию. При каждом взгляде на снимок с неё исчезает один человек.",
            "На соседнем снимке он проверяет правило. Камера в закрытом альбоме ничего не меняет. Стоит Максу заглянуть, фигура исчезает.",
            "В темноте он кладёт мини-камеру между страницами и включает съёмку по таймеру со вспышкой. На копии остались только те, кого он ещё не успел стереть.",
            "Вместо того чтобы снова открыть альбом, Макс просит бабушку вспомнить, кто где стоял. За каждым пустым местом оказывается история.",
            "По подсказкам бабушки Макс находит тех, кто живёт рядом, и приглашает их на юбилей. В финале семья заново собирается на той же лестнице, а старый альбом остаётся закрытым.",
        ],
    ),
]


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
            {
                "video": video,
                "views":int(row.find(".//{*}statistics").get("views")) if row.find(".//{*}statistics") is not None and (row.find(".//{*}statistics").get("views") or "").isdigit() else None,
                "title": row.findtext("{*}title"),
                "date": stamp.isoformat(),
            }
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


def observations(posts,now,path=Path("editions/audience.json")):
    """One public observation per video after its first day, with actual sampling time."""
    archive=json.loads(path.read_text(encoding="utf8")) if path.exists() else {}
    for post in posts:
        elapsed=(now-datetime.fromisoformat(post["date"])).total_seconds()/3600
        if 24<=elapsed<=48 and post.get("views") is not None:
            archive.setdefault(post["video"],dict(post,hours=round(elapsed,3)))
    archive={key:r for key,r in archive.items() if now-datetime.fromisoformat(r["date"])<timedelta(days=28)}
    path.parent.mkdir(exist_ok=True,parents=True)
    path.write_text(json.dumps(archive,indent=2,ensure_ascii=False),encoding="utf8")
    return list(archive.values())


def render_slots(edition):
    """Public input readiness, not a render result, a QA approval, or an upload."""
    from cloud import script
    from editor import EDITORIAL_MODE, LONG, TIMES

    day = edition["day"]
    # cloud.run only accepts editions from the seven-slot production calendar.
    if day < "2026-12-15":
        return []
    rows = edition["items"]
    slots = []
    for i, time in enumerate(TIMES):
        key = f"{day}-{i}"
        row = rows[i] if i < len(rows) else None
        if row is None:
            state = "empty"
        elif not isinstance(row, dict) or row.get("id") != key:
            # Render selects by array position, then verifies this exact ID.
            state = "invalid"
        elif row.get("pending") and not row.get("title") and not row.get("script"):
            state = "empty"
        elif (isinstance(row.get("source"),dict) and row["source"].get("mode")==EDITORIAL_MODE
              and row.get("editorialStatus")=="awaiting_review" and not row.get("script")):
            state = "awaiting_editor"
        else:
            try:
                script(row, i)
            except ValueError as exc:
                if str(exc) in ("Unreviewed", "Archive input required"):
                    if not row.get("script"):
                        state = "no_script"
                    elif not isinstance(row.get("source"), dict) or not row["source"].get("analysis"):
                        state = "no_source"
                    else:
                        state = "archive_only" if str(exc) == "Archive input required" else "unreviewed"
                else:
                    state = {"Format": "format", "Storyboard": "storyboard",
                             "Script length": "length"}.get(str(exc), "invalid")
            except (AttributeError, KeyError, TypeError):
                state = "invalid"
            else:
                state = "ready"
        slots.append({"id": key, "time": time,
                      "format": "7–10 мин" if i in LONG else "Shorts", "state": state})
    return slots


def build(now):
    from editor import issue_history, metadata
    from identity import brand, cover

    today = now.astimezone(MSK).date()
    premiere = []
    for i, (title, beats) in enumerate(PREMIERE):
        premiere.append(
            metadata(
                {
                    "id": f"{START}-{i}",
                    "title": title,
                    "beats": beats,
                    "time": ["11:00", "16:00", "19:00"][i],
                    "format": "Shorts" if i < 2 else "7–10 мин",
                    "topic": ["время", "время", "тайна"][i],
                    "location": WORLDS[i][1],
                    "hook": ["ЧАСЫ ПРОПАЛИ", "ТАМ ЗАВТРА", "КТО ИСЧЕЗ?"][i],
                    "method": "Редакция",
                }
            )
        )
    posts,ok=feed()
    samples=observations(posts,now)
    # Normalize archived counts to the exposure expected by editor.feedback,
    # leaving observed public counts intact in the archive and on the page.
    normalized=[dict(r,views=r["views"]*(now-datetime.fromisoformat(r["date"])).total_seconds()/3600/r["hours"]) for r in samples]
    days = issue_history(today, [{"day": str(START), "items": premiere}],posts=normalized)
    root = Path("web")
    for d in days:
        d["renderSlots"] = render_slots(d)  # Keep empty slots visible before filtering idea cards.
        d["items"]=[r for r in d["items"] if not r.get("pending")]
        for row in d["items"]:
            row.pop("draft",None)
            from editor import series
            row["series"]=series(row)
            cover(row, root)
            if row["format"]!="Shorts" and row.get("reviewed") and row.get("scene") in ("city","spin","studio"):
                row["variants"]=[row["cover"]]
                for n in (1,2):
                    name=row["cover"].replace(".png",f"-{n}.png")
                    cover(dict(row,variant=n,cover=name),root)
                    row["variants"].append(name)
    brand(root / "brand")

    return {
        "days": days,
        "channel": CHANNEL,
        "updated": now.isoformat(),
        "run": os.getenv("GITHUB_RUN_ID", ""),
        "today": str(today),
        "samples":samples,
        "posts": posts,
        "feedOK": ok,
    }


if __name__ == "__main__":
    Path("web/status.json").write_text(
        json.dumps(build(datetime.now(UTC)), ensure_ascii=False), encoding="utf8"
    )
