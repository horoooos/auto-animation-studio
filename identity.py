"""Shared vector identity for channel art and story covers."""

import random
from pathlib import Path

import skia as sk

import art as a


def sky(w, h, accent, seed=10):
    surf = sk.Surface(w, h)
    a.c = surf.getCanvas()
    p = sk.Paint()
    p.setShader(
        sk.GradientShader.MakeLinear(
            [(0, 0), (w, h)], [a.col("0a112c"), a.col(accent), a.col("151735")]
        )
    )
    a.c.drawPaint(p)
    rng = random.Random(seed)
    for _ in range(160):
        x, y = rng.random() * w, rng.random() * h
        r = rng.uniform(1, 4)
        a.dot(x, y, r, "adcbff")
        if r > 3.7:
            a.line(x - 10, y, x + 10, y, 2, a.W)
            a.line(x, y - 10, x, y + 10, 2, a.W)
    return surf


def planet(x, y, r):
    a.c.save()
    a.c.translate(x, y)
    a.c.rotate(-19)
    a.dot(0, 0, r, "e35a38")
    a.dot(-0.07 * r, -0.09 * r, 0.88 * r, "ff9c40")
    a.dot(-0.28 * r, -0.34 * r, 0.45 * r, "ffc769")
    p = a.paint(a.B)
    p.setStyle(sk.Paint.kStroke_Style)
    p.setStrokeWidth(r * 0.12)
    a.c.drawArc(
        sk.Rect.MakeXYWH(-r * 1.6, -r * 0.32, r * 3.2, r * 0.64), -47, 274, False, p
    )
    a.c.restore()


def brand(folder):
    folder.mkdir(exist_ok=True, parents=True)
    s = sky(1000, 1000, "403791")
    a.dot(500, 500, 482, a.B)
    a.dot(500, 500, 461, "222053")
    a.hero(476, 690, 3.54, 0.8, 0.65, True)
    a.label("?", 813, 498, 278, a.N)
    a.label("?", 806, 485, 278, "ffcc50")
    s.makeImageSnapshot().save(str(folder / "avatar.png"))
    s = sky(2560, 1440, "3a2882")
    for x, y, r in [(248, 418, 157), (2298, 988, 231), (1581, 179, 73)]:
        planet(x, y, r)
    for j in range(24):
        x = j * 110
        h = 120 + (j * 71) % 260
        a.box(x, 1440 - h, 112, h, 6, "101432")
        for k in range(3):
            for m in range(6):
                if (m + j + k) % 3:
                    a.box(x + 15 + k * 30, 1462 - h + m * 35, 12, 16, 3, "544b97")
    a.dot(804, 725, 238, "151638")
    a.dot(804, 725, 224, a.B)
    a.dot(804, 725, 210, "2a2664")
    a.hero(787, 713, 1.06, 0.9, 0.55, True)
    a.label("А ЧТО, ЕСЛИ…", 1526, 762, 156, a.N, 895)
    a.label("А ЧТО, ЕСЛИ…", 1518, 751, 156, a.W, 895)
    a.box(1146, 791, 752, 66, 33, "ffb649")
    a.label("ЭКСПЕРИМЕНТЫ МАКСА", 1522, 838, 40, a.N, 698)
    for x, y, r in [
        (1120, 578, 31),
        (1967, 594, 23),
        (1905, 552, 10),
        (478, 866, 54),
        (2050, 666, 25),
    ]:
        a.star(x, y, r, a.B)
    s.makeImageSnapshot().save(str(folder / "banner.png"))


if __name__ == "__main__":
    brand(Path("out/channel"))


def cover(row, folder):
    import textwrap

    from editor import TOPICS

    short = row["format"] == "Shorts"
    w, h = (1080, 1920) if short else (1920, 1080)
    if row.get("scene") in ("city","spin","studio") and row.get("script"):
        variant=row.get("variant",0)
        s=sk.Surface(w,h)
        a.c=s.getCanvas()
        a.c.scale(2,2)
        idx=min(len(row["script"])-1,[0,20,40][variant])
        if row.get("scene")=="studio" and not short:
            a.poster(row,variant)
        elif row.get("scene")=="city" and not short:
            a.city(["street","phone","cinema"][variant],1,1,.6,"")
            a.hero(195,241,[1.22,1.52,.87][variant],1,.8,True,False,"panic")
            title=["ГОРОД ПУСТ","КТО ЗВОНИТ?","Я ОДИН?"][variant]
        else:
            a.stage(row,idx,1.3,.51,row["script"][idx],0,.7,not short)
            title=(["ЗЕМЛЯ ВСТАЛА","КУДА ЛЕТИМ?","ВОЛНА ИДЁТ"] if row.get("scene")=="spin" and not short else
                [row["hook"],row["topic"].upper()+"?",row.get("series","Макс").upper()])[variant]
        y=715 if short else 405
        if short:
            a.headline(row["hook"].upper(),263,107,474)
        elif row.get("scene")!="studio":
            a.box(0,y,w/2,h/2-y,0,a.N)
            a.label(title,w/4,y+86,74,[a.A,a.B,a.W][variant],w/2-60)
        path=folder/row["cover"]
        path.parent.mkdir(exist_ok=True,parents=True)
        s.makeImageSnapshot().save(str(path))
        return
    if row.get("scene") in ("basket","jump"):
        s=sk.Surface(w,h)
        a.c=s.getCanvas()
        a.c.scale(2,2)
        a.experiment(row["scene"],4,.55,1.3,.55,True)
        a.box(0,746,540,214,0,a.N)
        a.label(row["hook"],270,833,52,a.A,498)
        a.label("А ЧТО, ЕСЛИ…",270,891,22,a.B)
        path=folder/row["cover"]
        path.parent.mkdir(exist_ok=True,parents=True)
        s.makeImageSnapshot().save(str(path))
        return
    seed = int.from_bytes(row["title"].encode(), "big") % 2147483647
    hue = random.Random(seed).choice(["4633a1", "205b89", "802157", "184d68", "514899"])
    s = sky(w, h, hue, seed)
    x, y = (744, 881) if short else (1455, 706)
    for r, k in [(339, "171439"), (321, a.B), (297, "272552")]:
        a.dot(x, y, r, k)
    kind = TOPICS[row["topic"]][1]
    text = row["title"].lower()
    if "лун" in text:
        a.dot(x, y, 250, "929ed0")
        a.dot(x - 22, y - 20, 218, "e3edff")
        for u, v, r in [
            (-66, -134, 45),
            (83, -106, 31),
            (122, 48, 53),
            (70, 140, 21),
            (-125, 34, 32),
        ]:
            a.dot(x + u, y + v, r, "abbce5")
        a.line(x - 81, y + 107, x + 100, y - 54, 52, a.N)
        a.line(x - 81, y + 107, x + 100, y - 54, 31, a.A)
        a.line(x - 39, y + 72, x - 9, y + 105, 27, a.A)
        a.dot(x + 97, y - 52, 84, a.N)
        a.dot(x + 97, y - 52, 69, a.A)
        a.dot(x + 97, y - 52, 33, a.N)
    elif "снег" in text or "лёд" in text:
        for u, v, r in [(0, 0, 139), (157, 137, 48), (-131, -155, 44)]:
            a.c.save()
            a.c.translate(x + u, y + v)
            for _ in range(6):
                a.line(0, 0, 0, -r, r * 0.14, a.W)
                for d in (-1, 1):
                    a.line(0, -r * 0.52, d * r * 0.27, -r * 0.77, r * 0.11, a.W)
                a.c.rotate(60)
            a.c.restore()
        a.label("↑", x + 153, y - 65, 171, a.A, 132)
    elif "пирог" in text:
        a.prop("pie", x - 24, y - 82, 1.8, 1)
        a.prop("pie", x + 35, y + 90, 1.8, 3)
        a.label("×2", x + 167, y + 205, 128, a.B, 190)
    elif kind == "planet":
        planet(x, y, 189)
    else:
        a.prop(kind, x, y, 2.1, seed % 8)
    if short:
        a.hero(330, 1308, 3.22, 0.65, 0.8, True)
        a.box(149, 155, 782, 100, 50, a.A)
        a.label("А ЧТО, ЕСЛИ…", 540, 227, 71, a.N, 706)
        lines = textwrap.wrap(row["hook"], 12, break_long_words=False)
        if len(lines) > 2:
            lines = [lines[0], " ".join(lines[1:])]
        for j, t in enumerate(lines):
            a.label(t, 546, 412 + j * 127, 130, a.N, 967)
            a.label(t, 540, 402 + j * 127, 130, a.W if j == 0 else a.B, 966)
    else:
        a.hero(448, 818, 4.4, 0.65, 0.8, True)
        a.label("А ЧТО, ЕСЛИ…", 1335, 128, 78, a.B, 1020)
        a.label(row["hook"], 1343, 325, 171, a.N, 1060)
        a.label(row["hook"], 1335, 313, 171, a.W, 1060)
    path = folder / row["cover"]
    path.parent.mkdir(exist_ok=True, parents=True)
    s.makeImageSnapshot().save(str(path))
