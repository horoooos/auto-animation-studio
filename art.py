import random
import sys
from math import cos, pi, sin

import skia as sk

N = "100f2a"
W = "fff6df"
A = "ffad42"
B = "57f3d9"
font = sk.Typeface.MakeFromName(
    "Arial" if sys.platform == "win32" else "DejaVu Sans", sk.FontStyle.Bold()
)
rng = random.Random(44)
stars = [
    (rng.randrange(540), rng.randrange(630), rng.uniform(0.5, 2)) for _ in range(165)
]


def col(h):
    return int(h, 16) | 0xFF000000


def paint(h):
    return sk.Paint(Color=col(h), AntiAlias=True)


def box(x, y, w, h, r, k):
    c.drawRoundRect(sk.Rect.MakeXYWH(x, y, w, h), r, r, paint(k))


def dot(x, y, r, k):
    c.drawCircle(x, y, r, paint(k))


def line(x, y, u, v, d, k):
    p = paint(k)
    p.setStrokeWidth(d)
    p.setStrokeCap(sk.Paint.kRound_Cap)
    c.drawLine(x, y, u, v, p)


def label(s, x, y, size, k, width=460):
    f = sk.Font(font, size)
    if f.measureText(s) > width:
        f.setSize(size * width / f.measureText(s))
    c.drawString(s, x - f.measureText(s) / 2, y, f, paint(k))


def poly(k, *points):
    path = sk.Path()
    path.moveTo(*points[0])
    for pt in points[1:]:
        path.lineTo(*pt)
    path.close()
    c.drawPath(path, paint(k))


def hero(x, y, size, t, mouth, gesture, walk=False, mood='calm', action='stand'):
    walk=walk or action=="run"
    # All shots use this one character in local coordinates.
    skin = "ffbe89"
    red = "ed5030"
    orange = "ff772c"
    hair = "24213f"
    c.save()
    c.translate(x, y + 3 * sin(t * 3))
    c.scale(size, size)
    if action=="swim": c.rotate(60+9*sin(4*t))
    if action=="fall": c.rotate(23*sin(t*3))
    if action=="float": c.rotate(12*sin(2*t))
    if action=="turn": c.scale(.82+.18*cos(t*4),1)
    if action=="run": c.rotate(8)
    for d in (-1, 1):
        dx = sin(t * 7) * 23 * d if walk else 0
        h = 167 - (max(0, d * cos(t * 7)) * 13 if walk else 0)
        line(d * 23, 101, d * 31 + dx, h, 39, N)
        line(d * 23, 101, d * 31 + dx, h, 26, "36385c")
        box(d * 31 + dx - 22, h - 10, 52, 29, 12, N)
        box(d * 31 + dx - 17, h - 5, 42, 18, 8, W)
        box(d * 31 + dx - 14, h - 6, 19, 10, 5, B)
    box(-60, 9, 120, 117, 30, N)
    box(-54, 15, 108, 103, 23, red)
    box(-45, 16, 97, 91, 22, orange)
    for d in (-1, 1):
        raise_hand = gesture and d == 1
        ex = d * (69 + 6 * sin(3 * t))
        ey = 73 + 6 * cos(3 * t)
        px = ex + d * (33 if raise_hand else 5)
        py = ey + (-43 + 10 * sin(t * 5) if raise_hand else 27)
        if walk and not raise_hand:
            px += d * 18 * cos(t * 7)
        if action=="guard": px,py=d*37,-39
        if action=="swim": px,py=d*98*cos(4*t),64+87*sin(4*t)*d
        if action=="drive": px,py=d*44,55+d*9*sin(4*t)
        if action=="phone" and d==1: px,py=86,-14
        if action=="door" and d==1: px,py=103+10*sin(t*4),76
        for k, r in [(N, 37), (red, 26), (orange, 19)]:
            line(d * 45, 40, ex, ey, r, k)
            line(ex, ey, px, py, r, k)
        dot(px, py, 17, N)
        dot(px, py, 12, skin)
        if raise_hand:
            line(px, py, px + 18, py - 17, 14, N)
            line(px, py, px + 18, py - 17, 6, skin)
    box(-65, -3, 130, 45, 21, N)
    box(-59, 0, 118, 36, 18, red)
    for d in [-1, 1]:
        line(18 * d, 34, 22 * d, 59, 4, W)
    poly(N, (4, 49), (-17, 82), (-1, 82), (-9, 103), (21, 68), (6, 68), (14, 49))
    poly(B, (6, 54), (-10, 78), (5, 78), (1, 88), (13, 72), (1, 72), (10, 54))
    c.save()
    c.rotate(3 * sin(t * 2) + (-5 if gesture else 2)+mouth*1.6)
    box(-77, -121, 153, 149, 58, N)
    box(-70, -114, 139, 135, 51, "ee855d")
    cheek=paint(skin)
    cheek.setShader(sk.GradientShader.MakeLinear([(-50,-80),(36,22)],[col("ffdaab"),col("ffaf7c")]))
    c.drawRoundRect(sk.Rect.MakeXYWH(-59,-108,128,124),48,48,cheek)
    dot(-64, -30, 18, N)
    dot(-64, -30, 12, skin)
    # Quiff and headphones
    for k, r in [(N, 1), (hair, 0.91)]:
        c.save()
        c.scale(r, r)
        poly(
            k,
            (-70, -31),
            (-92, -94),
            (-74, -93),
            (-95, -124),
            (-54, -116),
            (-58, -154),
            (-22, -139),
            (17, -168),
            (16, -146),
            (75, -153),
            (62, -133),
            (91, -109),
            (70, -73),
            (40, -94),
            (21, -74),
            (17, -91),
            (-26, -65),
            (-23, -82),
            (-51, -65),
        )
        c.restore()
    poly(
        "484467",
        (-61, -112),
        (-29, -116),
        (1, -137),
        (-8, -119),
        (43, -132),
        (2, -108),
        (-39, -98),
    )
    for k, w in [(N, 16), (B, 7)]:
        p = paint(k)
        p.setStrokeWidth(w)
        p.setStyle(sk.Paint.kStroke_Style)
        c.drawArc(sk.Rect.MakeXYWH(-84, -140, 158, 175), 175, 132, False, p)
    box(-92, -65, 39, 67, 17, N)
    box(-87, -59, 28, 55, 14, "197797")
    box(-82, -57, 23, 47, 11, B)
    line(-74, -43, -74, -24, 5, W)
    for d in (-1, 1):
        u = 13 + 29 * d
        blink = max(0,1-abs((t+1.4)%3.39-.11)/.11)
        if blink>.92:
            line(u - 11, -40, u + 11, -40, 5, N)
        else:
            c.save()
            c.translate(0,-40*blink)
            c.scale(1,1-blink)
            dot(u, -40, 17, N)
            dot(u, -40, 14, W)
            gaze=3+2*sin(2*t)
            dot(u+gaze,-41+2*sin(1.7*t),9,N)
            dot(u+gaze+2,-45+2*sin(1.7*t),3,W)
            c.restore()
        tilt = (-5 if gesture else 2) * d
        line(u - 10, -65 + tilt, u + 9, -65 - tilt, 6, N)
        for a in range(3):
            dot(u - 7 + 6 * a, -17 + (a % 2) * 3, 1.8, "c0654b")
    if mood in ("fear","panic","cold","sad"):
        for d in (-1,1):
            if blink<.3:dot(13+29*d,-39,5,N)
            if mood in ("sad","cold"): dot(15+29*d,-20+5*sin(5*t),4,"78caff")
        if mood=="panic": line(73,-78,91,-102,6,A)
    if mood in ("laugh","tired"):
        for d in (-1,1): box(13+29*d-15,-43,30,10,5,N)
    if mood=="think": label("?",85,-98,47,A)
    if mood=="angry": line(-26,-68,12,-56,6,N)
    if mood=="confident": line(33,-59,57,-70,5,N)
    if mood=="surprise": dot(13,-7,9,N)
    if mouth > 0.11:
        box(0, -18, 27, 6 + mouth * 16, 9, N)
        if mouth > 0.45:
            box(6, -14 + mouth * 10, 15, 5, 3, "ff7983")
    else:
        if mood in ("panic","fear","sad","cold","surprise"): dot(13,-7,8,N)
        else: line(4, -11, 19, -9, 4, N)
        line(19, -9, 26, -13, 4, N)
    c.restore()
    c.restore()


def star(x, y, r, k):
    poly(
        k,
        *[
            (
                x + cos(i * pi / 5 - pi / 2) * r * (0.46 if i % 2 else 1),
                y + sin(i * pi / 5 - pi / 2) * r * (0.46 if i % 2 else 1),
            )
            for i in range(10)
        ],
    )


def prop(kind, x, y, z, t):
    c.save()
    c.translate(x, y + 6 * sin(t * 2))
    c.scale(z, z)
    c.rotate(5 * sin(t * 1.6))
    if kind == "letter":
        c.rotate(-9)
        box(-110, -70, 220, 140, 11, N)
        box(-104, -64, 208, 128, 7, "ffc688")
        poly(W, (-103, 61), (-4, -13), (103, 61))
        poly("e89365", (-104, -58), (0, 32), (104, -58))
        poly(W, (-104, -63), (0, 19), (104, -63))
        dot(0, 14, 24, "a72c48")
        dot(0, 10, 21, "ff5339")
        label("?", 0, 20, 29, W)
    elif kind == "bread":
        c.rotate(-30)
        box(-110, -35, 220, 70, 34, N)
        box(-104, -30, 208, 60, 30, "ca622c")
        box(-102, -30, 202, 48, 24, A)
        for u in (-67, -24, 19, 62):
            line(u, -20, u + 13, 1, 11, "fff0ad")
    elif kind == "glass":
        box(-58, -77, 116, 158, 12, N)
        box(-52, -71, 104, 144, 8, "d5ffff")
        box(-47, -21, 94, 88, 6, "54b6df")
        star(0, 10, 42, "fc483d")
    elif kind == "clock":
        for r, k in [(90, N), (84, A), (74, N), (69, W)]:
            dot(0, 0, r, k)
        for j in range(12):
            dot(59 * sin(j * pi / 6), 59 * cos(j * pi / 6), 3, N)
        line(0, 0, -34, 19, 7, N)
        line(0, 0, 45 * sin(t), -45 * cos(t), 5, "ef5333")
        dot(0, 0, 7, N)
    elif kind == "phone":
        box(-53, -93, 106, 186, 18, N)
        box(-46, -86, 92, 172, 13, "35507b")
        label("ЛЁША", 0, -43, 18, W)
        dot(0, 34, 24, B)
        line(-8, 26, 8, 42, 8, N)
        for d in [-1, 1]:
            for j in range(2):
                u = d * (65 + j * 14)
                line(u, -15, u + d * 6, 0, 5, B)
                line(u + d * 6, 0, u, 15, 5, B)
    elif kind == "tape":
        box(-106, -63, 212, 126, 12, N)
        box(-99, -56, 198, 112, 9, "ff7642")
        box(-87, -42, 174, 70, 6, W)
        for d in (-1, 1):
            dot(d * 47, -6, 26, N)
            for j in range(6):
                a = j * pi / 3 + t * 2
                dot(d * 47 + 14 * cos(a), -6 + 14 * sin(a), 4, B)
        box(-60, 36, 120, 14, 5, N)
    elif kind == "pie":
        box(-102, 25, 204, 21, 10, N)
        box(-94, -17, 188, 51, 19, "b64437")
        box(-99, -33, 198, 46, 19, A)
        for j in range(-2, 3):
            line(31 * j, -24, 31 * j + 13, -7, 7, "ae502d")
        for d in [-1, 0, 1]:
            u = 40 * d + sin(4 * t + d) * 6
            line(u, -50, u + 5, -68, 5, W)
    elif kind == "star":
        c.rotate(15 * t)
        for j in range(10):
            a = pi * j / 5
            line(96 * cos(a), 96 * sin(a), 119 * cos(a), 119 * sin(a), 5, A)
        star(0, 0, 97, N)
        star(0, 0, 86, A)
        star(0, -4, 68, "fff598")
    elif kind == "shadow":
        c.rotate(sin(t * 4) * 17)
        dot(0, -44, 67, N)
        poly(
            N,
            (-65, -58),
            (-84, -101),
            (-41, -90),
            (-34, -126),
            (4, -98),
            (53, -125),
            (50, -75),
        )
        box(-47, 5, 94, 94, 33, N)
        for d in [-1, 1]:
            dot(23 * d, -46, 8, W)
            line(d * 32, 42, d * 73, 12 + sin(5 * t) * 21, 22, N)
            line(d * 23, 80, d * 40, 129, 24, N)
    c.restore()


backgrounds = {}


def frame(ep, chapter, heading, title, t, i, who, mouth, caption, cover=False, scale=2):
    global c
    wide = ep == 3
    w, h = (960, 540) if wide else (540, 960)
    surf = sk.Surface(w * scale, h * scale)
    c = surf.getCanvas()
    c.scale(scale, scale)
    sky, horizon, tower, lit = [
        ("1b1947", "fe7555", "412453", "ffcf83"),
        ("08173d", "4657cb", "181e55", "7dd9ff"),
        ("112b51", "30b7bd", "164568", "91ffe6"),
        ("34225c", "f19099", "532759", "ffcc8a"),
    ][(chapter + ep - 1) % 4]
    key = (ep, chapter, scale, cover)
    if wide and key in backgrounds:
        surf.writePixels(backgrounds[key], 0, 0)
    else:
        p = sk.Paint()
        p.setShader(
            sk.GradientShader.MakeLinear(
                [(0, 0), (0, h * 0.8)], [col(sky), col(horizon)]
            )
        )
        c.drawPaint(p)
        for x, y, r in stars:
            dot(x * w / 540, y * h / 950, r * (0.72 + 0.24 * sin(t * 3 + y)), W)
        dot(w * 0.76, h * 0.35, 103 if wide else 81, lit)
        for layer in (0, 1):
            for j in range(-1, w // 60 + 3):
                u = j * 60 - 28 + 26 * sin(t * 0.15 + layer)
                top = h * (0.62 + layer * 0.13) - ((j * 73 + chapter * 17) % 125)
                k = tower if not layer else N
                box(u, top, 61, h, 2, k)
                if j % 3 == 0:
                    line(u + 30, top, u + 30, top - 23, 3, k)
                for a in range(3):
                    for b in range(4):
                        if (a + b + j) % 3:
                            box(
                                u + 9 + a * 16,
                                top + 14 + b * 19,
                                6,
                                9,
                                1,
                                lit if not layer else tower,
                            )
        if wide:
            if not cover:
                scenery(chapter, lit, tower)
            backgrounds.clear()
            backgrounds[key] = surf.makeImageSnapshot().bitmap()
    if wide and not cover and chapter in (6, 7, 9):
        u = (t * 80) % 1600 - 720
        box(u, 241, 700, 110, 24, "a5d7e3")
        box(u, 313, 700, 12, 2, "fc5431")
        for j in range(10):
            box(u + 16 + j * 68, 258, 54, 42, 6, N)
    ground = 405 if wide else 710
    box(0, ground, w, h, 0, N)
    line(0, ground, w, ground, 5, lit)
    if wide:
        kind = [
            "letter",
            "bread",
            "letter",
            "glass",
            "glass",
            "pie",
            "phone",
            "clock",
            "letter",
            "letter",
            "tape",
            "bread",
            "clock",
            "phone",
            "pie",
            "letter",
        ][chapter]
    else:
        kind = "shadow" if ep == 1 else "star"
    if cover:
        if wide:
            hero(193, 349, 1.5, t, 0.65, True)
            prop(kind, 745, 323, 1.45, t)
            label(title, 630, 111, 54, N, 610)
            label(title, 627, 106, 54, W, 610)
        else:
            prop(kind, 381, 344, 0.93, t)
            hero(185, 499, 1.43, t, 0.61, True)
            for j, s in enumerate(title.split()):
                label(s, 270, 115 + j * 68, 69, N)
                label(s, 267, 111 + j * 68, 69, W if not j else A)
            label("А ЧТО, ЕСЛИ…", 270, 855, 31, B)
    else:
        focus = i % 5
        if wide:
            size = [0.98, 1.42, 0.98, 1.6, 0.94][focus]
            x = [245, 202, 162, 211, 301][focus] + (
                15 * sin(t * 2) if focus == 4 else 0
            )
            y = ground - 185 * size if size <= 1.1 else 337
            prop(
                kind,
                [680, 694, 637, 690, 679][focus],
                232,
                [1, 1.23, 1.63, 0.93, 1.19][focus],
                t,
            )
            if chapter in (8, 9) and i % 2 == 0:
                prop("letter", 494, 306, 0.66, t + 1)
        else:
            size = [1.22, 1.58, 1.09, 1.43, 1.15][focus]
            x = 181 + 12 * sin(t)
            y = ground - 180 * size if size < 1.3 else 561
            prop(kind, 373, 251, 0.9, t)
        hero(x, y, size, t, mouth if not who else 0, focus in [0, 2, 3], focus == 4)
        box(0, ground + 3, w, h, 0, N)
        label("А ЧТО, ЕСЛИ…", 133 if wide else 270, 47 if wide else 72, 21, B)
        if wide:
            label(f"{chapter + 1:02}   /   " + heading.upper(), 710, 47, 19, W, 445)
        if who:
            box(w - 202, ground - 46, 170, 34, 17, N)
            label("ЗА КАДРОМ" if ep != 3 else "В ЭФИРЕ", w - 117, ground - 23, 15, B)
        words = caption.split()
        limit = 48 if wide else 23
        rows = [caption]
        if len(caption) > limit:
            mid = min(
                range(1, len(words)),
                key=lambda a: abs(len(" ".join(words[:a])) - len(caption) / 2),
            )
            rows = [" ".join(words[:mid]), " ".join(words[mid:])]
        for j, s in enumerate(rows):
            label(
                s,
                w / 2,
                ground + (76 if wide else 84) + (j - (len(rows) - 1) / 2) * 38,
                29 if wide else 31,
                B if who else W,
                w - 72,
            )
    return surf.makeImageSnapshot()


def scenery(chapter, lit, tower):
    if chapter in (1, 5, 11, 15):
        for j in range(16):
            box(j * 60, 65, 60, 55, 0, "de4b37" if j % 2 else W)
            box(j * 60, 91, 60, 50, 24, "de4b37" if j % 2 else W)
        box(403, 82, 314, 64, 12, N)
        label("РАДИО КУХНИ" if chapter == 15 else "БУЛОЧНАЯ", 560, 124, 27, A)
        box(0, 291, 960, 126, 0, "77384a")
        for u in range(0, 970, 108):
            box(u, 292, 102, 108, 7, "482743")
            for n in range(3):
                box(u + 10, 308 + n * 27, 82, 18, 9, "df8748")
                for d in range(3):
                    line(
                        u + 23 + d * 23,
                        311 + n * 27,
                        u + 28 + d * 23,
                        318 + n * 27,
                        3,
                        "ffdc8d",
                    )
        box(0, 282, 960, 16, 5, "ffd187")
    elif chapter in (6, 7, 8, 9, 13, 14):
        box(0, 64, 960, 29, 3, N)
        for u in range(0, 970, 225):
            line(u, 83, u, 410, 19, N)
            line(u, 155, u + 70, 87, 11, N)
            line(u, 155, u - 70, 87, 11, N)
        box(376, 74, 236, 63, 8, "15213c")
        label("ВОКЗАЛ  •  02" if chapter >= 13 else "ВОКЗАЛ  •  01", 494, 114, 22, W)
    elif chapter in (0, 2, 3, 4, 10, 12):
        box(0, 67, 960, 20, 0, tower)
        for x in (0, 840):
            box(x, 68, 120, 349, 2, "713e68")
            for k in range(4):
                box(x + k * 32, 68, 15, 349, 7, "8b4979")
        box(390, 85, 18, 320, 0, tower)
        box(100, 185, 740, 14, 0, tower)
        box(0, 342, 960, 70, 0, "6f3b4e")
        box(0, 338, 960, 11, 0, "e89761")
        for j in range(5):
            box(406 + j * 33, 270 + j * 6, 27, 68 - j * 6, 3, [W, A, B][j % 3])
            line(411 + j * 33, 322, 427 + j * 33, 322, 4, tower)
        if chapter in (2, 3, 12):
            box(528, 106, 267, 223, 20, N)
            box(536, 114, 251, 207, 14, "287fbf")
            box(548, 126, 227, 183, 12, "194979")
            dot(753, 213, 10, A)

def experiment(kind, i, u, t, mouth, poster=False):
    """Story-specific camera and action in 540x960 portrait coordinates."""
    phase = u*u*(3-2*u)
    c.save()
    c.clear(col("192243"))
    if kind=="basket":
        zoom=1+.09*(sin(.85*t)+1)/2
        c.translate(270,380)
        c.scale(zoom,zoom)
        c.translate(-270,-380)
        for k in range(5):
            box(k*128-40,72,113,480,6,"34466d")
            for j in range(3):
                box(k*128-34,121+j*103,101,93,4,"70a8c9" if j<2 else "5378a0")
        for k in range(4):
            box(0,535+k*36,540,36,0,["563554","ad5043"][k%2])
        box(0,674,540,110,0,"e9a365")
        for k in range(-4,6):
            line(270+k*54,674,270+k*85,765,2,"b7694b")
        line(0,717,540,717,5,W)
        box(461,226,28,178,4,N)
        box(466,230,17,168,4,W)
        for k in range(6):
            line(369+k*16,357,391+k*8,417,2,W)
        for k in range(3):
            line(375+5*k,370+16*k,444-5*k,370+16*k,2,W)
        line(362,355,465,355,10,"ff5038")
        if poster: i,u,phase=7,.45,.45
        trajectory=[(229,534),(229,534),(361,92),(439,202),(229,534),(361,92),
                    (223,410),(223,410),(412,520),(412,558)]
        x,y=trajectory[i]
        ex,ey=trajectory[i+1]
        x+=(ex-x)*phase
        y+=(ey-y)*phase
        if i==3:
            for n in range(17):
                z=n/16
                dot(229+184*z,534-177*z-580*z*(1-z),4,W)
            x,y=229,534
        if i==7:
            x=223+189*min(1,phase*1.6)
            y=410-205*min(1,phase*1.6)+315*max(0,(phase-.625)/.375)
        if i in (7,8):
            f=phase if i==7 else 1
            hx=120+171*f
            hy=378-184*f
        else:
            hx,hy=121,514 if i<6 else 514-136*phase
        hero(hx,hy,.91,t,mouth,True)
        c.save()
        c.translate(x,y)
        c.rotate(120*t)
        dot(0,0,35,N)
        dot(0,0,31,"ff8338")
        line(-30,0,30,0,3,N)
        line(0,-30,0,30,3,N)
        for side in (-1,1):
            for j in range(-6,6):
                line(side*(15+j*j*.35),j*3,side*(15+(j+1)**2*.35),(j+1)*3,2,N)
        c.restore()
        if not poster and i in (3,4):
            box(25,159,168,38,19,N)
            label("ПОВТОР",109,186,20,B)
    else:
        for x,y,r in stars[:80]:
            dot(x,y,r,W)
        if i<2 or i==8:
            c.translate(0,4*sin(31*t)*(1-u))
            for j in range(4):
                box(0,295+j*68,540,76,0,"343861")
                for k in range(11):
                    x=k*53+7
                    y=285+j*68-31*abs(sin(t*4))
                    box(x-17,y+7,34,41,12,[B,A,"cf5280","7c70cd"][(j+k)%4])
                    dot(x,y,15,"eda17f")
                    line(x-10,y+16,x-23,y-13,7,"eda17f")
            box(0,572,540,200,0,"217677")
            line(0,622,540,622,6,W)
            hero(153,520-74*abs(sin(4*t)),1,t,mouth,True)
            box(340,484,121,84,15,N)
            dot(402,525,31,"484d78")
            dot(402,525,19,B)
            dot(402,525,12,N)
            for x in (350,456):
                line(401,563,x,705,10,N)
        else:
            z=sin(pi*u)**2
            y=338+(9*z if i==5 else 0)
            dot(293,y,154,"3251a4")
            dot(285,y-9,143,"399ce3")
            poly("5ac69a",(166,y-45),(218,y-116),(280,y-93),(256,y-46),(283,y-16),(203,y+3))
            poly("4dba86",(309,y-32),(401,y-58),(422,y+10),(365,y+106),(336,y+66))
            n=14 if i>=4 else 2
            for k in range(n):
                c.save()
                c.translate(293,y)
                c.rotate(180*k+18 if n==2 else (k-7)*10)
                h=-156-(44*z if i in (2,3,5,7) else 12)
                line(0,h,0,h-19,7,W)
                line(-8,h-13,8,h-13,5,W)
                dot(0,h-23,7,A)
                c.restore()
            hero(104,580,.82,t,mouth,True)
            if i>=4:
                label("МАСШТАБ УСЛОВНЫЙ",346,648,15,W,280)
    c.restore()

def city(scene,i,t,u,caption):
    night=i>20
    lit="ffd384"
    sky="363473" if night else "68abd4"
    c.clear(col(sky))
    dot(788,94,58,lit)
    for k in range(-1,11):
        x=k*108-24*sin(.26*t)
        top=112+(k*41)%98
        box(x,top,104,300,4,"273457")
        for j in range(3):
            for m in range(3):
                box(x+11+31*m,top+18+j*39,19,24,1,lit if (k+j+m)%7==0 else "496183")
    if scene in ("flat","phone","radio"):
        for x,y,w,h in [(0,0,405,416),(896,0,100,416),(0,0,960,34),(0,296,960,123)]:
            box(x,y,w,h,0,"393056")
        line(650,34,650,300,10,N)
        box(365,322,574,97,8,"86484b")
        box(358,315,589,21,5,lit)
        if scene=="phone" or i<4:
            c.save()
            c.translate(645+4*sin(27*t),192)
            c.rotate(-6)
            box(-76,-137,152,274,24,N)
            box(-67,-125,134,249,18,"234773")
            label("ПАПА" if i<36 else "ВТОРНИК",0,-62,21,W,122)
            label("18:30" if i>60 else "09:00",0,-19,30,B)
            dot(0,68,24,B)
            label("▶",1,75,23,N)
            c.restore()
        elif scene=="radio":
            box(470,147,395,164,18,N)
            box(489,165,251,68,7,"175456")
            for k in range(44):
                v=4+abs(sin(t*6+k)*cos(k*.35+t))*21
                line(497+k*5.4,199-v,497+k*5.4,199+v,2,B)
            for k in range(4):
                dot(518+k*61,270,19,"5f6381")
            dot(800,225,47,"5f6381")
            dot(800,225,36,W)
            line(800,225,810,200,5,N)
            line(441,310,429,234,11,N)
            box(409,169,43,81,20,B)
        else:
            box(493,283,248,27,12,W)
            for k in range(4):
                box(536+24*k,260-14*k,103,23,11,A)
    elif scene=="street":
        x=349-42*u
        box(x,181,553,188,23,A)
        for k in range(6):
            box(x+15+k*88,208,78,79,8,N)
        box(x+360,206,95,162,2,N)
        label("42",x+503,335,28,N)
        for k in (93,471):
            dot(x+k,366,38,N)
            dot(x+k,366,19,"717193")
        box(330,102,12,310,4,N)
        box(303,75,65,136,18,N)
        dot(336,108,20,"ff5956" if u>.54 else "58314d")
        dot(336,176,20,B if u<=.54 else "234557")
    elif scene=="cinema":
        box(399,120,506,320,8,"982f4e")
        for k in range(3):
            box(448+k*142,225,124,187,6,N)
            box(457+k*142,233,106,108,5,"426786")
        box(369,92,565,125,16,"ea6749")
        box(387,107,527,94,5,W)
        for k in range(22):
            dot(390+25*k,98,5,lit if (k+int(5*t))%3 else W)
        label("АНШЛАГ",648,174,55,N)
        label("19:00",654,291,30,B)
    else:
        box(0,0,960,410,0,"265776")
        for j in range(3):
            for k in range(12):
                box(38+81*k,84+j*109,52,78,6,[A,"be4450",B][(k+j)%3])
            box(0,163+j*109,960,17,1,N)
        box(573,120,302,299,14,"333458")
        box(588,140,272,151,9,N)
        label("ТАЛОН 48" if "талон" in caption else "КАССА",722,213,34,W)
        label("→",720+11*sin(t*4),263,44,B)
        box(640,333,155,17,6,N)
        box(667,342,99,48*u,1,W)
    if i>=10 and scene!="phone":
        x=383+28*sin(.85*t)
        y=364+3*sin(6*t)
        line(x+41,y,x+72,y-24+13*sin(9*t),12,"d88749")
        for dx in (-24,31):
            line(x+dx,y,x+dx,402,14,"e79c50")
        box(x-41,y-15,95,46,22,"d88749")
        dot(x-33,y-29,36,"f8be74")
        box(x-29,y-61,23,52,11,"663442")
        dot(x-47,y-35,5,N)
        dot(x-65,y-22,9,N)
    box(24,22,294,43,21,N)
    label(dict(flat="ДОМА",street="ОСТАНОВКА",radio="РАДИОКЛУБ",market="ГОРОД",cinema="КИНОТЕАТР",phone="ВТОРНИК")[scene],171,52,22,W,255)

def subtitles(line_text,u,who,w,h,wide,progress):
    words=line_text.split()
    if not wide:
        if not words:return
        weights=[2+len(word)**.8+1.6*word.endswith((",",".","!","?")) for word in words]
        pos=u*sum(weights)
        at=0
        while at+1<len(words) and pos>=weights[at]:
            pos-=weights[at]
            at+=1
        chunk=words[at//3*3:at//3*3+3]
        rows=[chunk] if len(" ".join(chunk))<16 else [chunk[:2],chunk[2:]]
        for k,parts in enumerate(rows):
            if not parts: continue
            parts=[w.upper() for w in parts]
            f=sk.Font(font,46)
            f.setSize(46*min(1,438/max(1,f.measureText(" ".join(parts)))))
            x=249-f.measureText(" ".join(parts))/2
            for j,word in enumerate(parts):
                hot=(k*2+j==at%3)
                lift=5*sin(pi*min(1,pos/weights[at])) if hot else 0
                ink(word,x,672+51*k-lift,f,"ffda37" if hot else "ffffff")
                x+=f.measureText(word+" ")
        return
    n=6 if wide else 4
    at=min(int(u*len(words)),len(words)-1)
    j=at//n*n
    floor=405 if wide else 713
    box(0,floor,w,h-floor,0,N)
    for k in range(1 if wide else 2):
        chunk=words[j+k*(n if wide else 2):j+(k+1)*(n if wide else 2)]
        if not chunk: continue
        size=42 if wide else 46
        f=sk.Font(font,size)
        factor=min(1,(w-(80 if wide else 96))/max(1,f.measureText(" ".join(chunk))))
        f.setSize(size*factor)
        x=(w-f.measureText(" ".join(chunk)))/2-(0 if wide else 14)
        for z,word in enumerate(chunk):
            active=j+k*2+z==at
            c.drawString(word,x,floor+65+55*k,f,paint((A if not who else B) if active else W))
            x+=f.measureText(word+" ")
    box(0,floor,w*progress,5,0,B)


def shot_for(line_text,topic):
    import re
    for pattern,shot in [('этаж|башн|небоскр|высотк|лифт','tower'),('чёрн.{1,4} дыр|черн.{1,4} дыр|лун|затмени','moon'),
                         ('прилив|отлив|уровень моря','tide'),('солнечн|солнц|луч света','light'),
                         ('шар|мяч','ball'),('орбит|траектори','orbit'),('корабл|судно','boat'),('телефон|звон|сообщен','phone'),('волна|моря|вода|океан|плыв','wave'),
                         ('ветер|воздух|пыль','wind'),('снег|лёд|льд|холод','ice'),
                         ('машин|автобус|тормоз','bus'),('радио|эфир','radio'),('улиц|площад','street'),
                         ('чай|стакан','tea'),('планет|экватор|земл|орбит','globe')]:
        if re.search(pattern,line_text.lower()):return shot
    return {"космос":"globe","время":"clock","Земля":"globe","еда":"pie","тайна":"letter",
            "технологии":"tape","суперспособности":"star"}.get(topic,"flat")


def guest(x,y,mouth,who,t):
    c.save()
    c.translate(x,y+3*sin(t*4))
    dot(0,-6,82,N)
    box(-76,-10,152,90,25,"692955" if who==2 else N)
    box(-62,38,124,101,28,"5c53ae" if who==2 else "238495")
    dot(0,-7,65,"ffbe89")
    for d in (-1,1):
        dot(27*d,-14,16,W)
        dot(27*d-4,-13,9,N)
        line(24*d,-39,40*d,-44,5,N)
    box(-16,14,32,5+mouth*17,6,N)
    if who==2:
        for j in range(5):dot(-56+j*25,-52-12*sin(j),22,"692955")
        dot(57,-52,12,A)
    else:box(-72,-81,140,34,14,"316a8b")
    c.restore()


def stage(row,i,t,u,caption,who,mouth,wide):
    shot=row["shots"][i] if row.get("shots") else shot_for(caption,row["topic"])
    if not wide:
        return vertical(row,shot,i,t,u,caption,who,mouth)
    w,h=960,405
    x,y=(639,196) if wide else (282,221)
    c.clear(col("101837"))
    c.save()
    z=1+.036*(1-cos(pi*u))+.085*max(0,1-t)
    c.translate(w*.5,h*.5)
    c.scale(z,z)
    c.translate(-w*.5,-h*.5)
    if shot=="wind": c.translate(2*sin(31*t),2*cos(23*t))
    if shot in ("phone","flat","radio","street","store","cinema") and row.get("scene")=="city":
        c.save()
        c.scale(1.77,1.77)
        c.translate(-490,0)
        city(shot,5 if shot!="phone" else 1,t,u,caption)
        c.restore()
    else:
        for a,b,r in stars[:80]: dot((a*2-t*4*r)%w,b%h,r,W)
        box(x-233,y-158,466,318,34,"324a77")
        box(x-225,y-150,450,302,29,"15264c")
        subject(shot,x,y,u,t,i,caption)
    text=caption.lower()
    action=next((v for k,v in [("побеж","run"),("бегу","run"),("прыг","jump"),("упал","fall"),
             ("плы","swim"),("невес","float"),("обер","turn"),("закрыл лицо","guard"),("рул","drive"),
             ("телефон","phone"),("двер","door")] if k in text),"stand")
    mood=next((v for k,v in [("страш","fear"),("холод","cold"),("устал","tired"),("смеш","laugh"),
        ("зли","angry"),("один","sad"),("уверен","confident"),("почему","think"),("!","panic"),("?","surprise")] if k in text),"calm")
    hx=(187 if wide else 146)+(75*u if action=="run" else 9*sin(t))
    size=1.02 if wide else .94
    hy=h-size*184
    box(hx-81,h-14,169,16,8,N)
    if action=="jump":hy-=95*4*u*(1-u)
    if action=="float":hy-=48+37*sin(2*t)
    if mood=="cold":hx+=3*sin(38*t)
    hero(hx,hy,size,t,0 if who else mouth,action=="stand",False,mood,action)
    if action=="phone":box(hx+72,hy-45,30,58,6,N)
    if action=="door":dot(hx+102,hy+75,11,A)
    if who:guest(w-112,h-138,mouth,who,t)
    c.restore()
    if not wide:label(row["hook"],265,49,32,A,462)


def demonstration(shot,x,y,u,t,i):
    c.save()
    c.translate(x,y)
    c.clipRect(sk.Rect.MakeXYWH(-218,-144,436,288))
    if shot in ("moon","tide","tower","ball"):
        for sx,sy,r in stars[:50]:dot(sx-270,sy%286-143,r,W)
        if shot=="moon":
            for j in range(2):
                dx=j*210-104
                dot(dx,0,85,"294263")
                if not j:
                    dot(dx,0,58,"c2cde1")
                    for cx,cy,r in [(17,-21,14),(-25,7,17),(12,32,8)]:dot(dx+cx,cy,r,"919abd")
                else:
                    for m in range(5):
                        q=2*t+m*pi*.4
                        dot(dx+21*cos(q),11*sin(q),4,A)
                    dot(dx,0,10,N)
                label("ЛУНА" if j==0 else "ТА ЖЕ МАССА",dx,118,20,W,189)
            label("МАСШТАБ УСЛОВНЫЙ",0,-114,15,B)
        elif shot=="tower":
            box(-220,113,440,40,0,"337c93")
            for m in range(11):
                y0=113-23*(m+1)+80*(1-u)
                if y0>96:continue
                box(-57,y0,114,22,2,"556e9b")
                for q in range(4):box(-47+25*q,y0+4,18,14,2,A if (q+m)%4 else W)
            box(69,92-191*u,46,43,9,B)
            label("↑",92,121-191*u,26,N)
            for n in range(12):line(-103,110-21*n,-94,110-21*n,3,W)
        elif shot=="ball":
            box(-220,-72,440,220,0,"207393")
            for j in range(50):dot(j*59%435-216,139-(t*48+j*123)%203,2,"a0e9fb")
            for j in range(2):
                by=-67+min(u*195,4 if j==0 else 192)
                bx=181*j-94
                dot(bx,by,35,"ce4c63" if j else A)
                for dx,dy in [(0,-9),(13,-5),(2,6)]:dot(bx+dx,by+dy,4,N)
        else:
            dot(-105,-80,35,"d6dff0")
            for m in range(28):
                level=20+17*cos(t*1.6)+7*sin(m*.62+t*2)
                box(-218+16*m,level,17,150,4,"287aac")
            box(99,-40,26,176,3,"efb881")
            for m in range(10):line(101,-32+16*m,116,-32+16*m,3,N)
    elif shot in ("shadow","night"):
        day=shot=="shadow"
        box(-220,-150,440,300,0,"80cfea" if day else "232651")
        box(-220,-18,440,170,0,"ffe2ac" if day else "896985")
        if day:
            dot(-134,-84,38,A)
            for k in range(12):
                r=t*.35+pi*k/6
                line(-134+46*cos(r),-84+46*sin(r),-134+55*cos(r),-84+55*sin(r),4,W)
        line(147,-70,147,135,9,N)
        box(120,-105,54,49,11,N)
        if not day:
            poly("ffd68e",(125,-75),(164,-75),(205,143),(-190,143))
        box(128,-97,38,33,8,"526388" if day else W)
        d=1 if day else -1
        for sign in (-1,1):
            line(d*59,61,d*(59+sign*(19+8*sin(6*t))),2,17,"423859")
        dot(d*59,64,28,"423859")
        box(d*59-22,74,44,74,20,"423859")
        dot(d*70,56,4,W)
    elif shot in ("light","orbit"):
        for sx,sy,r in stars[:50]:dot(sx-270,sy%286-143,r,W)
        if shot=="light":
            dot(-183,0,45,A)
            dot(177,0,34,B)
            dot(177,0,27,"2862bb")
            line(-139,0,142,0,2,"485679")
            for j in range(9):
                q=-137+280*((u+j/9)%1)
                if q>=-137+280*u-1:dot(q,0,5,"fff8a0")
            label("150 МЛН КМ",0,-72,23,W)
            label("≈ 8 МИН 20 С",0,91,29,A)
        else:
            dot(-76,0,36,A)
            p=paint("7580a9")
            p.setStyle(sk.Paint.kStroke_Style)
            p.setStrokeWidth(3)
            c.drawCircle(-76,0,116,p)
            line(40,0,40,130,3,B)
            q=min(0,(u-.57)*3)
            dot(-76+116*cos(q),116*sin(q)+max(0,u-.57)*285,15,B)
            poly(B,(30,121),(50,121),(40,142))
    else:
        box(-220,-145,440,300,0,"799cc7")
        dot(149,-100,24,"ffdb93")
        height=-25+u*115
        if shot in ("boat","dry"):
            height=135 if shot=="dry" else (-12+92*u if i>22 else -10+sin(2*t)*4)
            box(-220,95,440,70,0,"77b17a")
            box(-220,height,440,160-height,0,"2667a1")
            box(-210,-12,65,112,3,"825450")
            line(-210,-11,-145,-11,6,"ee4649")
            for j in range(9):line(-145,j*12,-134,j*12,2,W)
            c.save()
            c.translate(25,min(90,height))
            c.rotate(5 if shot=="dry" else sin(2*t)*2)
            poly(N,(-102,-32),(119,-32),(79,8),(-70,8))
            box(-71,-72,130,40,6,W)
            box(-52,-94,65,22,4,A)
            for j in range(5):dot(-56+j*24,-51,7,N)
            c.restore()
        elif shot=="drain":
            box(-220,-54,440,210,0,"17629c")
            poly("353060",(-220,-22),(-37,105),(37,105),(220,-22),(220,160),(-220,160))
            dot(0,104,32,B)
            dot(0,104,25,N)
            for k in range(56):
                q=(t*.8+k*.037)%1
                dot((1-q)*192*sin(k*77+q*5),-50+150*q,3,W)
            label("20 М",0,-77,28,N)
        elif shot=="duck":
            height=-41+147*u
            left=min(28,height)
            box(-218,left,220,150-left,0,"137cb6")
            box(0,height,218,150-height,0,"137cb6")
            box(-19,28,38,125,6,N)
            v=left-12+sin(4*t)*3
            box(-149,v-9,88,36,17,A)
            dot(-79,v-20,21,A)
            dot(-73,v-23,4,N)
            poly("fc6129",(-60,v-21),(-39,v-15),(-60,v-11))
            line(-205,left, -22,left,2,W)
            line(22,height,212,height,2,W)
        else:
            box(-218,height,436,150-height,0,"23689f")
            poly("71554b",(-220,-52),(-94,33),(-47,-23),(35,91),(79,16),(101,58),(154,-37),(222,99),(222,150),(-220,150))
            line(-220,height,220,height,4,B)
    c.restore()


def subject(shot,x,y,u,t,i,caption):
    if shot in SPECIAL:
        c.save()
        c.translate(x,y)
        closeup(shot,i,u,t)
        c.restore()
        return
    if shot in ("shadow","night","light","orbit","duck","drain","boat","dry","ridge","moon","tower","tide","ball"):
        demonstration(shot,x,y,u,t,i)
    elif shot=="globe":
        dot(x,y,128,B)
        dot(x,y,123,"2968ad")
        for k in range(7):
            angle=t*(0 if "останов" in caption.lower() else .73)+k*1.63
            if cos(angle)>0:
                lat=(k*41)%144-72
                dot(x+sin(angle)*(88-abs(lat)*.24),y+lat,13+10*cos(angle),"55c69c")
        for dy,dx in [(0,122),(-105,61)]:
            line(x-dx,y+dy,x+dx,y+dy,3,W)
            dot(x+dx*sin(t),y+dy,7,A)
        line(x-132,y+6,x+140,y+6,3,A)
        poly(A,(x+155,y+6),(x+131,y-6),(x+131,y+18))
    elif shot in ("bus","wind","street"):
        for k in range(8):
            bx=x-219+k*55
            top=y-125+(k*37)%85
            box(bx,top,52,y+75-top,3,"386386")
            for j in range(3):box(bx+11,top+14+28*j,27,13,2,"8ecfe5")
        box(x-220,y+70,440,55,7,N)
        for k in range(6):box(x-206+k*72,y+94,44,5,1,W)
        dx=x-109+(200*(u-.5) if shot=="bus" else 0)
        dy=y-14-(35*sin(pi*u) if shot=="bus" and i<33 else 0)
        box(dx,dy,218,87,14,A)
        for k in range(5):box(dx+9+41*k,dy+11,35,38,6,N)
        for k in (39,178):
            dot(dx+k,dy+82,22,N)
            dot(dx+k,dy+82,10,W)
        if shot=="wind":
            for k in range(60):
                bx=x-217+(k*53+t*370)%393
                by=y-108+(k*79)%215+9*sin(6*t+k)
                line(bx,by,bx+27,by-4,2+k%4,"f0bf88")
    elif shot in ("ice","wave"):
        dot(x+105,y-70,48,A)
        poly("91cce1",(x-210,y+41),(x-120,y-83),(x-3,y+42))
        for j,color in enumerate(("2481bc","55c7e4","2466a5")):
            for k in range(50):
                dy=(7 if shot=="ice" else 30)*sin(k*.22-4*t+j)
                box(x-218+k*8.7,y+24+j*26+dy,10,105-j*26-dy,3,color)
        if shot=="ice":box(x-185,y+38,365,31,11,W)
    elif shot=="tea":
        dx=x-65+60*min(.5,u)
        box(x-207,y+78,414,21,5,"9d614d")
        dot(dx+67,y+17,42,W)
        dot(dx+67,y+17,25,"15264c")
        box(dx-67,y-59,134,137,19,W)
        box(dx-52,y-50,104,108,5,"c26530")
        if i<60:
            for k in range(8):
                v=max(0,min(1,(u-.32)*2-k*.045))
                dot(dx+35+157*v,y-44-65*sin(v*pi)+109*v,7,"ff994f")
    elif shot in ("phone","radio"):
        box(x-77,y-129,154,258,23,N)
        box(x-67,y-112,134,208,14,"327997")
        dot(x,y+56,25,B)
        for j in range(14):
            r=abs(sin(t*6+j)) * 29
            line(x-52+j*8,y-35-r,x-52+j*8,y-35+r,4,W)
    else:prop("letter" if shot=="flat" else shot,x,y,1.18,t)


def ink(text,x,y,f,color):
    edge=paint("20152c")
    edge.setStyle(sk.Paint.kStrokeAndFill_Style)
    edge.setStrokeJoin(sk.Paint.kRound_Join)
    edge.setStrokeWidth(f.getSize()*.18)
    c.drawString(text,x,y+3,f,edge)
    c.drawString(text,x,y,f,edge)
    c.drawString(text,x,y,f,paint(color))


def headline(text,x,y,width,size=62):
    f=sk.Font(font,size)
    f.setSize(size*min(1,width/max(1,f.measureText(text))))
    ink(text,x-f.measureText(text)/2,y,f,"ffdc37")


def backdrop(w,h,t,sea):
    p=paint(N)
    colors=("4cbadd","197ca1","142c56") if sea else ("392663","245286","10163e")
    p.setShader(sk.GradientShader.MakeLinear([(0,0),(w*.3,h)],list(map(col,colors))))
    c.drawRect(sk.Rect.MakeWH(w,h),p)
    for sx,sy,r in stars[:65]:
        dot((sx*w/540-t*r*3)%w,sy*h/630,r,"98d9fb")
    for j in range(10):
        x=j*w/9+8*sin(t+j)
        line(x,h*.86,x+(x-w*.5)*.8,h,5,"2184a5" if sea else "333768")


def vertical(row,shot,i,t,u,caption,who,mouth):
    sea=shot in ("duck","drain","ridge","tide","boat","dry","wave","ball")
    backdrop(540,960,t,sea)
    # Track the experiment, then pull focus to the speaker.
    ease=u*u*(3-2*u)
    focus=.5-.5*cos(pi*min(1,max(0,(u-.21)*1.95)))
    if i%3==2: focus=1-focus
    if i%3==0: focus*=.42
    z=1.36+.14*(1-focus)+.03*sin(t)
    c.save()
    c.translate(270+9*sin(t*.9),260-25*focus if shot in SPECIAL else 298-50*focus)
    c.scale(z,z)
    subject(shot,0,0,ease,t,i,caption)
    c.restore()
    if shot in SPECIAL:
        focus*=.32
    scale=1.53+.83*focus
    x=166+63*focus+10*sin(t*1.8)
    y=635-85*focus
    mood="surprise" if "?" in caption else "panic" if "!" in caption else "calm"
    if who:
        hero(81,588,1.02,t,0,False,False,mood)
        c.save()
        c.translate(372-59*focus,545-57*focus)
        c.scale(scale,scale)
        guest(0,0,mouth,who,t)
        c.restore()
    else:
        motion="float" if shot=="rise" else "turn" if shot=="mask" and i==2 else "stand"
        hero(x,y,scale,t,mouth,i%3!=1,False,mood,motion)
    if t<1.1:
        headline(row["hook"].upper(),264,107+7*sin(min(1,t*3)*pi),481,58)


def poster(row,variant):
    shots=row.get("shots") or [shot_for(s,row["topic"]) for s in row["script"]]
    options=list(dict.fromkeys(shots))
    shot=row.get("coverShot") or options[variant%len(options)]
    if row.get("scene")=="city":shot="phone"
    if row.get("scene")=="spin":shot=["bus","globe","wave"][variant]
    sea=shot in ("duck","drain","ridge","boat","dry","tide")
    backdrop(960,540,0,sea)
    poly("cb3940" if sea else "df5332",(0,0),(454,0),(286,540),(0,540))
    for j in range(12):
        y=j*50
        for k in range(4):dot(15+k*24,y+12*(k%2),6,"ff8861")
    c.save()
    c.translate(659,220)
    c.scale(1.34,1.34)
    subject(shot,0,0,.54,1.3,shots.index(shot) if shot in shots else 0,row["title"])
    if row.get("scene")=="city" and shot=="phone":label("ПАПА",0,-72,29,W,124)
    c.restore()
    hero(203,[365,339,382][variant],[2.1,1.94,2.21][variant],1.12,.93,True,False,("panic","think","surprise")[variant])
    headline(row["hook"].upper(),480,493,863,91)


SPECIAL={"rope","keys","rise","mask","fridge"}


def closeup(shot,i,u,t):
    # Local 340 x 240 stage, shared by the animation and its cover.
    def ring(x,y,r,width,color):
        p=paint(color)
        p.setStyle(sk.Paint.kStroke_Style)
        p.setStrokeWidth(width)
        c.drawCircle(x,y,r,p)

    def arrow(x,y,d,color):
        line(x,y,x+d,y,5,color)
        k=1 if d>0 else -1
        poly(color,(x+d,y),(x+d-13*k,y-9),(x+d-13*k,y+9))

    if shot=="rope":
        gap=24*min(1,max(0,(i+u-3)*1.6))
        if i==0:gap=17
        dot(-32,0,85,N)
        dot(-32,0,80,"328afb" if i<5 else W)
        c.save()
        c.clipRect(sk.Rect.MakeXYWH(-111,-78,158,156))
        c.translate(-32,0)
        c.rotate(9*t)
        for x,y,r in [(-27,-27,34),(-15,14,17),(25,32,28),(45,-19,18)]:
            dot(x,y,r,"4bda9c" if i<5 else N)
        c.restore()
        ring(-32,0,83+gap,5,A)
        for k in (-1,1):
            poly(A,(93+k*12,-17),(93+k*27,-41),(93+k*30,-8))
        dot(93,-4,30,A)
        for k in (-1,1):dot(91+k*10,-6,4,N)
        line(87,6,93,9,3,N)
        line(99,6,93,9,3,N)
        headline("≈ 16 СМ" if i>=5 else "+1 М",99,67,111,28)
    elif shot=="fridge":
        box(-86,-110,150,224,16,N)
        box(-80,-104,138,210,12,"beeafa")
        box(-68,-88,110,175,8,"2962a2")
        for y in (-40,23,70):line(-62,y,36,y,6,W)
        for j in range(3):
            box(-55+29*j,-74,19,30,4,("ff7242",B,A)[j])
        box(-30,-20,26,38,7,W)
        box(-30,-23,26,8,2,"fa4442")
        opened=.87 if i==0 else .5-.5*cos(pi*min(1,(i+u)/2))
        width=132*cos(opened*2.15)
        box(-77+min(0,width),-101,max(4,abs(width)),204,6,"e6f8ff")
        for j in range(4):
            arrow(-42+12*sin(4*t+j),-64+42*j,-78,"82faff")
            if i>=3 or i==0:arrow(63,-51+35*j,46+14*sin(4*t+j),"ff7b37")
        box(127,-89,22,146,11,W)
        dot(138,59,20,W)
        dot(138,59,14,"fa442d")
        level=20+92*min(1,(i+u)/5)
        box(133,50-level,10,level+9,4,"fa442d")
    elif shot=="mask":
        line(-151,84,151,84,6,"87664e")
        for x in (-123,123):
            dot(x,84,13,A)
            line(x,84,x,-12,6,A)
        q=sin(t*2.25)
        turn=min(1,max(0,i+u-3)) if i<5 else max(0,1-u) if i==5 else 0
        if turn>.85:
            for d,color in [(0,N),(-6,W)]:
                for a,b in zip([(63,-98),(11,-64),(-3,-25),(-59,12),(5,26),(21,69)],[(11,-64),(-3,-25),(-59,12),(5,26),(21,69),(65,80)]):
                    line(a[0]+d,a[1],b[0]+d,b[1],14,color)
            arrow(91,5,-102,A)
        else:
            c.save()
            c.scale(1-.8*turn,1)
            box(-82,-103,164,188,69,N)
            box(-76,-97,152,176,65,"ebb3a0")
            box(-75,-96,138,163,62,W)
            for d in (-1,1):
                dot(33*d+q*10,-27,18,N)
                dot(33*d+q*10+4,-32,5,B)
            poly("db8d72",(-10,7),(28*q,19),(10,-24))
            line(-25+q*14,39,22+q*14,39,6,N)
            c.restore()
        dot(117*q,109,9,B)
    elif shot=="keys":
        box(-139,-111,278,160,14,N)
        box(-130,-102,260,141,10,"295177")
        box(-54,-81,108,49,6,W)
        box(54,-68,9,23,3,W)
        box(-48,-75,94,37,4,N)
        box(-46,-73,86-9*min(8,i+u),33,2,"ff5c46")
        label("0,01 ВТ" if i>=3 else "10 ВТ",0,15,30,W)
        poly("111535",(-138,44),(138,44),(166,122),(-166,122))
        for k in range(24):
            x=-129+k%8*33
            y=50+22*(k//8)
            down=5*max(0,sin(15*t+k*2))
            box(x,y,27,19,3,"4a5984")
            box(x,y+down,27,13,3,B if down>4 else W)
        if i>=7:
            line(-118,102,105,47,17,A)
            poly(W,(101,39),(134,38),(108,56))
    else:
        level=min(1,(i+u)/5)
        for j in range(4):
            y=31-83*j+166*level
            if abs(y)>143:continue
            box(-12,y-37,157,79,4,"557293")
            box(8,y-28,86,55,5,"15254b")
            label(str(j+1),52,y+13,35,A)
            line(109,y-20,131,y-20,5,B)
        line(-21,-128,-21,128,6,W)
        hero(-80,31,.46,t,0,True,False,"panic","float")
        headline(str(round(20*level))+" С",-92,-78,108,29)
