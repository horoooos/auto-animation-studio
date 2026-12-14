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


def hero(x, y, size, t, mouth, gesture, walk=False):
    # All shots use this one character in local coordinates.
    skin = "ffbe89"
    red = "ed5030"
    orange = "ff772c"
    hair = "24213f"
    c.save()
    c.translate(x, y + 3 * sin(t * 3))
    c.scale(size, size)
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
    c.rotate(3 * sin(t * 2) + (-5 if gesture else 2))
    box(-77, -121, 153, 149, 58, N)
    box(-70, -114, 139, 135, 51, "ee855d")
    box(-59, -108, 128, 124, 48, skin)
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
        blink = t % 3.3 < 0.13
        if blink:
            line(u - 11, -40, u + 11, -40, 5, N)
        else:
            dot(u, -40, 17, N)
            dot(u, -40, 14, W)
            dot(u + 4, -39, 9, N)
            dot(u + 6, -43, 3, W)
        tilt = (-5 if gesture else 2) * d
        line(u - 10, -65 + tilt, u + 9, -65 - tilt, 6, N)
        for a in range(3):
            dot(u - 7 + 6 * a, -17 + (a % 2) * 3, 1.8, "c0654b")
    if mouth > 0.11:
        box(0, -18, 27, 6 + mouth * 16, 9, N)
        if mouth > 0.45:
            box(6, -14 + mouth * 10, 15, 5, 3, "ff7983")
    else:
        line(4, -11, 19, -9, 4, N)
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
