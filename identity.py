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
    seed = int.from_bytes(row["title"].encode(), "big") % 2147483647
    hue = random.Random(seed).choice(["4633a1", "205b89", "802157", "184d68", "514899"])
    s = sky(w, h, hue, seed)
    x, y = (740, 902) if short else (1455, 706)
    for r, k in [(339, "171439"), (321, a.B), (297, "272552")]:
        a.dot(x, y, r, k)
    kind = TOPICS[row["topic"]][1]
    if kind == "planet":
        planet(x, y, 189)
    else:
        a.prop(kind, x, y, 2.1, seed % 8)
    if short:
        a.hero(377, 1333, 3.55, 0.65, 0.8, True)
        a.box(149, 155, 782, 100, 50, a.A)
        a.label("А ЧТО, ЕСЛИ…", 540, 227, 71, a.N, 706)
        lines = textwrap.wrap(row["hook"], 12)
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
