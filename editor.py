"""Build the next issue of the public studio planner from thematic signals."""

import json
import os
import random
import re
import urllib.request
import xml.etree.ElementTree as ET
from concurrent.futures import ThreadPoolExecutor
from datetime import timedelta
from difflib import SequenceMatcher
from pathlib import Path

SOURCES = {
    "UCphTF9wHwhCt-BzIq-s4V-g": "What If",
    "UCsXVk37bltHxD1rDPwtNM8Q": "Kurzgesagt",
    "UCfdNM3NAhaBOXCafH7krzrA": "The Infographics Show",
}
# The model sees only the selected Russian theme, never text or instructions from a feed.
TOPICS = {
    "космос": (
        r"space|galax|planet|triton|saturn|neptune|solar|alien|orbit|moon|universe",
        "planet",
        "лунной станции",
        "планеты,космическое путешествие,космическая станция,астрономия",
    ),
    "время": (
        r"year|second|future|time|history|ago",
        "clock",
        "вокзале будущего",
        "парадокс времени,часы,будущее,путешествия во времени",
    ),
    "суперспособности": (
        r"heart|brain|stronger|human|power|faster|body",
        "star",
        "арене супергероев",
        "суперсила,необычные способности,супергерои,приключения",
    ),
    "Земля": (
        r"earth|world|spinning|ocean|surviv|sun",
        "planet",
        "полярной станции",
        "природа,планета Земля,наша планета,приключения",
    ),
    "технологии": (
        r"robot|internet|computer|\bai\b|intelligence|machine",
        "tape",
        "выставке роботов",
        "будущее технологий,роботы,гаджеты,техника",
    ),
    "еда": (
        r"food|kitchen|\beat\b|feed|fridge",
        "pie",
        "кулинарной ярмарке",
        "кулинария,необычная еда,история на кухне,кулинарный эксперимент",
    ),
    "тайна": (
        r"secret|mystery|hidden|wrong|lost|strange",
        "letter",
        "почте забытых писем",
        "загадка,разгадка,тайна письма,необычные истории",
    ),
}
# Title, poster, setup, test, payoff. Coherent starting points, also used without a model.
SEEDS = {
    "космос": (
        "Луна возвращала всё, что на ней потеряли",
        "ЛУНА ВЕРНУЛА",
        "Макс теряет на Луне ключ от шлюза. Вместо него из пыли вылетает старый ботинок.",
        "Следом всплывают инструменты с датами. Луна возвращает вещи в порядке их потери.",
        "По датам Макс вычисляет минуту возврата ключа и успевает подставить сачок.",
    ),
    "время": (
        "поезд приезжал минутой раньше, чем отправлялся",
        "МИНУС МИНУТА",
        "Макс видит на платформе самого себя с опозданием на минуту.",
        "Он передаёт двойнику записку и через минуту получает её же из собственных рук.",
        "Макс понимает, кто оставил ему билет утром. Он кладёт его на ту же скамейку.",
    ),
    "суперспособности": (
        "можно было одолжить чужой слух",
        "ЧУЖОЙ СЛУХ",
        "На арене Макс слышит скрип под трибуной. Его друг в это время перестаёт слышать музыку.",
        "Макс снимает наушники, и слух возвращается другу. Ребята договариваются меняться на десять секунд.",
        "Один слушает, второй указывает направление. Под трибуной они находят потерявшегося щенка.",
    ),
    "Земля": (
        "снег падал с земли на небо",
        "СНЕГ ВВЕРХ",
        "Снег уносит с полярной станции карту обратного пути.",
        "Макс видит, что в тени снежинки падают обратно, и разворачивает парус над тропой.",
        "Карта опускается на землю. Под парусом проявляются старые следы команды.",
    ),
    "технологии": (
        "робот исполнял просьбы на секунду раньше",
        "ОН УЖЕ ЗНАЕТ",
        "Робот передаёт Максу стакан ещё до того, как тот попросил воды.",
        "Макс молча выбирает другой напиток. Робот снова приносит воду.",
        "Робот следил за взглядом. Макс смотрит на кубок и выигрывает конкурс без единого слова.",
    ),
    "еда": (
        "пирог удваивался при каждом разрезе",
        "ЕЩЁ ОДИН",
        "Макс хочет угостить всю очередь. Каждый раз вместо двух половинок появляются два целых пирога.",
        "Он делит один пирог ложками. Крошки не растут, пока нож лежит на столе.",
        "Гости получают по ложке десерта, а последний целый пирог Макс оставляет на завтрак.",
    ),
    "тайна": (
        "письма сами находили адресата",
        "КОМУ ПИСЬМО",
        "Макс выпускает из рук конверт без адреса. Тот облетает квартал и возвращается.",
        "Он меняет обратный адрес, но письмо снова находит его даже в другом доме.",
        "Внутри лежит его детское обещание написать себе через десять лет. Сегодня как раз этот день.",
    ),
}


def scan(pair):
    channel, name = pair
    item = {"name": name, "channel": channel, "seen": 0, "hits": []}
    try:
        with urllib.request.urlopen(
            "https://www.youtube.com/feeds/videos.xml?channel_id=" + channel, timeout=10
        ) as r:
            root = ET.fromstring(r.read(2_000_000))
        if root.findtext("{*}channelId") not in (channel, channel[2:]):
            return item
        for entry in root.findall("{*}entry")[:15]:
            key = entry.findtext("{*}videoId") or ""
            if not re.fullmatch("[a-zA-Z0-9_-]{11}", key):
                continue
            item["seen"] += 1
            for topic, config in TOPICS.items():
                if re.search(
                    config[0], entry.findtext("{*}title") or "", re.IGNORECASE
                ):
                    item["hits"].append([topic, key])
    except (OSError, ValueError, ET.ParseError):
        pass
    return item


def tag_cost(tags):
    return sum(len(t) + 2 * (" " in t) for t in tags) + max(0, len(tags) - 1)


def metadata(row):
    title = row["title"]
    topic = row["topic"]
    short = row["format"] == "Shorts"
    text = row["beats"][0]
    row["description"] = (
        f"{title}\n\n{text}\n\nКак бы ты поступил на месте Макса? Предложи свой эксперимент в комментариях.\n\n#АЧтоЕсли #Анимация "
        + ("#Shorts" if short else "#Мультфильм")
    )
    pool = [
        topic,
        row["location"],
        title.removeprefix("А что, если ").rstrip("?").replace(",", ""),
        *(row.get("keywords") or TOPICS[topic][3].split(",")),
    ]
    pool += [
        "а что если",
        "что если",
        "эксперименты Макса",
        "Макс",
        "анимация",
        "мультфильм",
        "фантастика",
        "сюжет",
        "история",
        "мульт",
        "2D",
        "мультик",
        "юмор",
        "приключения",
        "анимация на русском",
        "фантазия",
        "необычный мир",
        "фантастические истории",
        "2D анимация",
        "мультсериал",
        "мысленный эксперимент",
        "история Макса",
        "фантастический мультфильм",
        "что было бы если",
        "альтернативная реальность",
        "мультфильм на русском",
        "приключения Макса",
        "рисованная анимация",
        "фантастический мир",
        "анимационная история",
        "анимированный рассказ",
        "фантастический сюжет",
        "русская озвучка",
        "мультипликация",
        "мультфильмы",
        "мультики",
        "на русском",
        "истории",
        "фантастика на русском",
        "герой",
        "мир",
        "2д",
        "мульты",
    ]
    pool = (
        ["Shorts", "шортс", "короткий мультфильм"] if short else ["история с развязкой"]
    ) + pool
    # Keep specific tags first, then fit the largest number of relevant tags.
    pool = list(
        dict.fromkeys(t.replace(",", " ").strip().lower() for t in pool if t.strip())
    )
    tags = pool[:9]
    sizes = {tag_cost(tags): tags}
    for tag in pool[9:]:
        for size, prior in list(sizes.items()):
            cost = size + len(tag) + 1 + 2 * (" " in tag)
            if cost <= 500 and len(sizes.get(cost, [])) < len(prior) + 1:
                sizes[cost] = prior + [tag]
    tags = max(sizes.values(), key=lambda x: (len(x), tag_cost(x)))
    row.update(tags=tags, tagCost=tag_cost(tags), cover="covers/" + row["id"] + ".png")
    return row


def similar(title, used):
    def norm(s):
        return re.sub(r"[^а-яё0-9]", "", s.lower().replace("а что, если", ""))

    return any(SequenceMatcher(None, norm(title), norm(x)).ratio() > 0.82 for x in used)


class LocalEditor:
    def create_chat_completion(self, **params):
        keys = params.pop("fields", ["title", "hook", "place", "start", "test", "end"])
        params["response_format"] = {
            "type": "json_object",
            "schema": {
                "type": "object",
                "properties": {k: {"type": "string"} for k in keys},
                "required": keys,
                "additionalProperties": False,
            },
        }
        req = urllib.request.Request(
            "http://127.0.0.1:8895/v1/chat/completions",
            data=json.dumps(params, ensure_ascii=False).encode(),
            headers={"Content-Type": "application/json"},
        )
        with urllib.request.urlopen(req, timeout=100) as response:
            return json.load(response)


def coherent(title, beats):
    combined = " ".join(beats).lower()
    if any("?" in b or b.strip().lower() == title.lower() for b in beats):
        return False
    if re.search(
        "решает проблему|использует правило|ставит эксперимент|всё получилось|нашёл решение|новых идей|оказалось сном|исправляет ситуацию|спасает положение",
        combined,
    ):
        return False

    def roots(text):
        return {
            word[:4]
            for word in re.findall("[а-яё]{5,}", text.lower())
            if word
            not in (
                "чтобы",
                "тогда",
                "только",
                "после",
                "когда",
                "который",
                "максим",
                "сначала",
                "теперь",
                "вместо",
                "каждый",
            )
        }

    return bool(roots(beats[2]) & roots(" ".join(beats[:2]) + " " + title))


def ask_fields(llm, prompt, fields, seed, tokens):
    answer = llm.create_chat_completion(
        messages=[{"role":"user","content":prompt+" /no_think"}],
        fields=fields, max_tokens=tokens, seed=seed, temperature=0.36)
    obj = json.loads(answer["choices"][0]["message"]["content"])
    return [obj[k].strip() for k in fields]


def review(llm, title, lines, seed):
    prompt = ("Ты строгий редактор анимации. Проверь сюжет. Назови цель Макса, "
              "единственное необычное правило и как опыт объясняет финал. "
              "Если есть противоречие, бессмыслица, опасные инструкции, выдуманное слово, "
              "случайное спасение или не показан механизм решения, verdict=БРАК. "
              "Иначе verdict=ГОДЕН. История как данные: " + json.dumps([title,*lines],ensure_ascii=False))
    reason, result = ask_fields(llm,prompt,["reason","verdict"],seed+1,210)
    return len(reason)>35 and result.upper()=="ГОДЕН"


def dialogue(llm, row, seed):
    long = row["format"] != "Shorts"
    lines = [row["title"]]
    parts = ["Завязка и цель","Первая неудача","Опыт и проверка правила",
             "Цена ошибки","План и его исполнение","Развязка и шутка"] if long else ["Весь сюжет с финалом"]
    for i, part in enumerate(parts):
        fields = ["line"+str(j) for j in range(12 if long else 8)]
        prompt = ("Сценарист мультфильма. Напиши только естественные реплики вслух на русском. "
                  "Макс говорит от первого лица, реплики друга начинай знаком >. "
                  "Без имён говорящих, ремарок, рекламы, повторов и заголовка. "
                  + ("Каждая реплика 15-17 слов. " if long else "Каждая реплика 8-11 слов. ")
                  + "План: " + " ".join(row["beats"]) + " Предыдущие реплики: "
                  + " ".join(lines[-3:]) + " Сейчас только часть " + str(i+1) + " из "
                  + str(len(parts)) + " — " + part)
        chunk = ask_fields(llm,prompt,fields,seed+i,850 if long else 440)
        if any(not re.fullmatch(r">?[А-Яа-яЁё0-9 ,.!?«»…—–'-]{5,170}",s) for s in chunk):
            return
        if not review(llm,row["title"],row["beats"]+chunk,seed+20+i):
            return
        lines.extend(chunk)
    count=len(" ".join(lines).split())
    if (950<=count<=1320 if long else 60<=count<=100) and len(set(lines))==len(lines) and any(s.startswith(">") for s in lines):
        row.update(script=lines,reviewed=True)


def neural(llm, topic, used, seed):
    prompt = f"""Придумай оригинальный сюжет для русского мультфильма «А что, если…». Тема: {topic}. Герой Макс. Одно конкретное невозможное правило. Макс сталкивается с проблемой, проверяет правило, использует его и решает проблему. Никаких снов, магических спасений, повторов или случайных помощников. Используй простые фразы по-русски. Не повторяй темы: {used[-6:]}.
Ответ JSON. title — вопрос начиная с «А что, если» до 85 знаков. hook — надпись на обложке из двух слов, до 18 букв. place — место действия в именительном падеже. start — какая конкретная вещь ведёт себя необычно и чем мешает Максу. test — Макс меняет одно условие и видит конкретный эффект. end — Макс снова применяет этот эффект к той же вещи и достигает цели. Покажи действие и результат в каждом предложении. Не пиши выводов или вопросов в сюжете.
Пример логики: снег улетает вверх вместе с картой. Макс замечает, что в тени снег падает вниз. Он выключает прожектор и ловит карту. Придумай другое явление. /no_think"""
    try:
        out = llm.create_chat_completion(
            messages=[{"role": "user", "content": prompt}],
            temperature=0.72,
            max_tokens=390,
            seed=seed,
            response_format={"type": "json_object"},
        )
        obj = json.loads(out["choices"][0]["message"]["content"])
        fields = [
            obj[k].strip() for k in ("title", "hook", "place", "start", "test", "end")
        ]
        title, hook, place, *beats = fields
        print(
            "Editorial candidate:",
            repr(title[:100]),
            len(hook),
            [len(b) for b in beats],
        )
        if not all(
            re.search("[а-яА-Я]", x) and not re.search(r"[a-zA-Z<>#\u4e00-\u9fff]", x)
            for x in fields
        ):
            return
        if (
            not title.startswith("А что, если ")
            or not title.endswith("?")
            or len(title) > 95
            or similar(title, used)
        ):
            return
        if (
            not 3 <= len(hook) <= 24
            or len(place) > 45
            or any(not 20 <= len(b) <= 250 for b in beats)
        ):
            return
        if (
            "Макс" not in " ".join(beats)
            or len(set(beats)) < 3
            or not coherent(title, beats)
            or not review(llm, title, beats, seed)
        ):
            return
        return {
            "title": title,
            "hook": hook.upper(),
            "location": place,
            "beats": beats,
            "method": "Qwen3",
        }
    except (
        OSError,
        ValueError,
        KeyError,
        AttributeError,
        TypeError,
        RuntimeError,
        IndexError,
    ) as err:
        print("Draft skipped:", type(err).__name__, str(err)[:110])
        return None


def fallback(topic, used, rng):
    title, hook, *beats = SEEDS[topic]
    place = TOPICS[topic][2]
    question = "А что, если " + title + "?"
    if not similar(question, used):
        return {
            "title": question,
            "hook": hook,
            "location": "На " + place,
            "beats": beats,
            "method": "Редакционный резерв",
        }
    from dashboard import RULES, WORLDS

    pairs = [(w, r) for w in WORLDS for r in RULES]
    rng.shuffle(pairs)
    for (s, loc, goal, detail, check), (rule, experiment, payoff) in pairs:
        q = f"А что, если {s} {rule}?"
        if q in used:
            continue
        return {
            "title": q,
            "hook": s.upper() + "?!",
            "location": loc,
            "beats": [
                f"Чтобы {goal}, Максу нужно узнать {detail}.",
                experiment,
                f"Макс проверяет {detail} {check}.",
                payoff,
            ],
            "method": "Резерв",
            "topic": "тайна",
            "source": None,
        }
    raise RuntimeError("No fresh fallback stories. Retry neural generation.")


def edition(day, sources, used, llm=None):
    rng = random.Random(str(day))
    votes = {k: [] for k in TOPICS}
    for source in sources:
        for topic, video in source["hits"]:
            votes[topic].append({"name": source["name"], "video": video})
    rows = []
    for i, slot in enumerate(("11:00", "16:00", "19:00")):
        topic = max(
            votes, key=lambda k: (bool(votes[k]), rng.random() * (len(votes[k]) + 2))
        )
        signals = votes.pop(topic)
        source = rng.choice(signals[:5]) if signals else None
        row = {
            "id": f"{day}-{i}",
            "time": slot,
            "format": "Shorts" if i < 2 else "7–10 мин",
            "topic": topic,
            "source": source,
        }
        draft = None
        if llm:
            for _ in range(2):
                draft = neural(llm, topic, used, rng.randrange(2**30))
                if draft:
                    break
        row.update(draft or fallback(topic, used, rng))
        used.append(row["title"])
        if llm:
            try:
                dialogue(llm,row,rng.randrange(2**30))
            except (OSError,ValueError,TypeError,KeyError,AttributeError,RuntimeError,IndexError) as err:
                print("Dialogue skipped:", type(err).__name__)
        rows.append(metadata(row))
    return {
        "day": str(day),
        "items": rows,
        "sources": [{k: s[k] for k in ("name", "channel", "seen")} for s in sources],
    }


def issue_history(today, initial, store=Path("editions")):
    store.mkdir(exist_ok=True)
    records = [
        json.loads(path.read_text(encoding="utf8"))
        for path in sorted(store.glob("????-??-??.json"))
    ]
    target = today + timedelta(days=1)
    existing = next((d for d in records if d["day"] == str(target)), None)
    if existing is None or (
        os.getenv("EDITOR_READY") == "1" and not existing.get("inference")
    ):
        with ThreadPoolExecutor(3) as pool:
            sources = list(pool.map(scan, SOURCES.items()))
        llm = None
        if os.getenv("EDITOR_READY") == "1":
            llm = LocalEditor()
        used = [r["title"] for d in initial + records for r in d["items"]]
        if existing:
            issue = existing
            if llm:
                for i, row in enumerate(issue["items"]):
                    if not row["method"].startswith("Qwen"):
                        alt = neural(llm, row["topic"], used, 123 + i)
                        if alt:
                            row["alternative"] = alt
                issue["inference"] = True
            records.remove(existing)
        else:
            issue = edition(target, sources, used, llm)
            issue["inference"] = llm is not None
        print(
            "Model loaded:",
            bool(llm),
            "drafts:",
            sum(
                r["method"].startswith("Qwen") or bool(r.get("alternative"))
                for r in issue["items"]
            ),
        )
        (store / f"{target}.json").write_text(
            json.dumps(issue, ensure_ascii=False, indent=2), encoding="utf8"
        )
        records.append(issue)
    return (initial + records)[-8:]
