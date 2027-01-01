"""Render del episodio infantil. Uso:
  python3 kids_render.py long [f0 f1 out.mp4]      -> 1920x1080
  python3 kids_render.py short T0 T1 out.mp4       -> 1080x1920 (tramo T0..T1 en segundos)
  --frames=t1,t2  guarda JPG de control"""
import sys, json, math, subprocess, random
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter

FPS = 25
TL = json.load(open("kids_timeline.json")); EV = TL["events"]; TOTAL = TL["duration"]
from script import OBJS, WORDS
import script as _SC
TITLE = getattr(_SC, "TITLE", ("¡CONTAMOS", "DEL 1 AL 10!"))   # título del episodio (2 líneas)
FD = "/usr/share/fonts/opentype/inter/"
_fc = {}
def font(size, w="InterDisplay-Black.otf"):
    size = max(1, int(size)); k = (w, size)
    if k not in _fc: _fc[k] = ImageFont.truetype(FD + w, int(size))
    return _fc[k]

def clamp(x, a=0., b=1.): return max(a, min(b, x))
def ease(x): x = clamp(x); return 1 - (1 - x) ** 3
def elastic(x):
    x = clamp(x)
    if x >= 1: return 1.0
    return 1 - math.cos(x * math.pi * 3.2) * math.exp(-5.2 * x)

COL = dict(sky1=(118, 197, 247), sky2=(214, 241, 255), hill1=(126, 206, 96), hill2=(92, 180, 74), dark=(40, 40, 60),
           yellow=(255, 211, 51), orange=(255, 150, 40), red=(240, 70, 70), green=(98, 196, 84), purple=(160, 100, 230),
           pink=(255, 130, 190), cyan=(110, 205, 250), blue=(60, 120, 240), white=(255, 255, 255), brown=(140, 90, 50))
RAINBOW = [COL[c] for c in ("red", "orange", "yellow", "green", "cyan", "blue", "purple", "pink", "red", "orange")]
COL.update(teal=(25, 175, 160), lime=(150, 205, 40), magenta=(215, 60, 150), gold=(225, 160, 25))   # colores extra (meses del año)

# ---------- estado a partir de la línea de tiempo ----------
def build_blocks():
    blocks = []; cur = None
    for e in EV:
        for a in e["do"]:
            if a[0] == "scene":
                cur = dict(kind=a[1], args=list(a[2:]), start=e["start"], pops=[], numeral=None, q=[], rpops=[],
                           confetti=None, cd=[], launch=None, sa=None, sb=None, sc=None, reveal=None, popall=None, dancing=None, fill=None,
                           trace=None, sides=[])
                blocks.append(cur)
            elif cur is not None:
                k = a[0]; t = e["start"]
                if k == "pop": cur["pops"].append((a[1], t))
                elif k == "side": cur["sides"].append((a[1], t))
                elif k == "trace": cur["trace"] = t
                elif k == "numeral": cur["numeral"] = (a[1], t)
                elif k == "qmark": cur["q"].append((a[1], t))
                elif k == "rpop": cur["rpops"].append((a[1], t))
                elif k == "cd": cur["cd"].append((a[1], t))
                elif k == "bg": cur["bg"] = a[1]
                elif k == "play": cur.setdefault("plays", []).append((t, a[1], a[2], a[3] if len(a) > 3 else 1.0))   # suena una frase de instr.py
                elif k in ("beat", "turn"): cur.setdefault("beats", []).append((k, t))
                elif k in ("confetti", "launch", "sa", "sb", "sc", "reveal", "popall", "dancing", "fill", "sea"): cur[k] = t
    for i, b in enumerate(blocks):
        b["end"] = blocks[i + 1]["start"] if i + 1 < len(blocks) else TOTAL
        b["idx"] = i
        if b.get("sea") is None: b["sea"] = None
        if b.get("bg") is None: b["bg"] = getattr(_SC, "BG", {}).get(b["kind"], getattr(_SC, "BG", {}).get("*"))   # BG = {"*": "sala", "dance": "noche"}
    return blocks
BLOCKS = build_blocks()
SPEECH = [e for e in EV if e.get("text")]

def block_at(t):
    b = BLOCKS[0]
    for x in BLOCKS:
        if x["start"] <= t: b = x
        else: break
    return b

def speaking(t):
    for e in SPEECH:
        if e["start"] <= t < e["end"]:
            i = int((t - e["start"]) * FPS); env = e["env"]
            return e["who"], env[min(i, len(env) - 1)]
    return None, 0.0

def q_on(b, t):
    on = False
    for v, tt in b["q"]:
        if tt <= t: on = bool(v)
    return on

# ---------- sprites de objetos (supermuestreo 4x) ----------
def star_pts(cx, cy, r1, r2, n=5, rot=-90):
    pts = []
    for i in range(n * 2):
        r = r1 if i % 2 == 0 else r2; a = math.radians(rot + i * 180 / n)
        pts.append((cx + r * math.cos(a), cy + r * math.sin(a)))
    return pts

def heart(d, cx, cy, r, col):
    d.ellipse([cx - r, cy - r * 0.8, cx, cy + r * 0.2], fill=col)
    d.ellipse([cx, cy - r * 0.8, cx + r, cy + r * 0.2], fill=col)
    d.polygon([(cx - r * 0.97, cy - r * 0.15), (cx + r * 0.97, cy - r * 0.15), (cx, cy + r * 1.0)], fill=col)

# ---------- formas geométricas (episodio de formas) ----------
SHAPES = ("circulo", "cuadrado", "triangulo", "estrellaf", "corazonf", "rectangulo", "ovalo", "rombo", "hexagono")
SHAPE_NAME = {"circulo": "CÍRCULO", "cuadrado": "CUADRADO", "triangulo": "TRIÁNGULO", "estrellaf": "ESTRELLA", "corazonf": "CORAZÓN",
              "rectangulo": "RECTÁNGULO", "ovalo": "ÓVALO", "rombo": "ROMBO", "hexagono": "HEXÁGONO"}
SHAPE_COL = {"circulo": "red", "cuadrado": "blue", "triangulo": "green", "estrellaf": "yellow", "corazonf": "pink",
             "rectangulo": "orange", "ovalo": "purple", "rombo": "cyan", "hexagono": "yellow"}
FACE_DY = {"triangulo": 0.25, "corazonf": -0.05, "estrellaf": 0.08}

def shape_verts(kind, cx, cy, r):
    """Vértices (lados/puntas) de la forma; None si es curva."""
    if kind == "cuadrado":
        h = r * 0.86; return [(cx - h, cy - h), (cx + h, cy - h), (cx + h, cy + h), (cx - h, cy + h)]
    if kind == "triangulo":
        return [(cx, cy - r * 1.05), (cx + r * 1.05, cy + r * 0.78), (cx - r * 1.05, cy + r * 0.78)]
    if kind == "estrellaf":
        return star_pts(cx, cy + r * 0.08, r * 1.12, r * 0.48)
    if kind == "rectangulo":   # acostado, como una puerta tumbada o un libro
        return [(cx - r * 1.12, cy - r * 0.66), (cx + r * 1.12, cy - r * 0.66), (cx + r * 1.12, cy + r * 0.66), (cx - r * 1.12, cy + r * 0.66)]
    if kind == "rombo":
        return [(cx, cy - r * 1.12), (cx + r * 0.8, cy), (cx, cy + r * 1.12), (cx - r * 0.8, cy)]
    if kind == "hexagono":     # lado plano arriba, como una celdita de panal
        return [(cx + r * 1.02 * math.cos(math.radians(a)), cy + r * 1.02 * math.sin(math.radians(a))) for a in (-120, -60, 0, 60, 120, 180)]
    return None

def shape_pts(kind, cx, cy, r, dense=96):
    """Contorno cerrado de la forma (lista de puntos), empezando arriba y en sentido horario."""
    if kind == "circulo":
        return [(cx + r * math.cos(math.radians(-90 + 360 * i / dense)), cy + r * math.sin(math.radians(-90 + 360 * i / dense))) for i in range(dense)]
    if kind == "ovalo":        # como un huevo parado (más alto que ancho)
        return [(cx + r * 0.74 * math.cos(math.radians(-90 + 360 * i / dense)), cy + r * 1.1 * math.sin(math.radians(-90 + 360 * i / dense))) for i in range(dense)]
    if kind == "corazonf":
        pts = []
        for i in range(dense):
            a = 2 * math.pi * i / dense
            x = 16 * math.sin(a) ** 3; y = 13 * math.cos(a) - 5 * math.cos(2 * a) - 2 * math.cos(3 * a) - math.cos(4 * a)
            pts.append((cx + r * x / 15.5, cy - r * y / 15.5 - r * 0.12))
        return pts
    v = shape_verts(kind, cx, cy, r); pts = []
    per = max(2, dense // len(v))
    for i in range(len(v)):
        (x0, y0), (x1, y1) = v[i], v[(i + 1) % len(v)]
        for k in range(per): pts.append((x0 + (x1 - x0) * k / per, y0 + (y1 - y0) * k / per))
    return pts

def partial_path(pts, p):
    """Primer tramo (fracción p del perímetro) del contorno cerrado."""
    loop = pts + [pts[0]]; seg = [math.dist(loop[i], loop[i + 1]) for i in range(len(loop) - 1)]
    tot = sum(seg); goal = tot * clamp(p); out = [loop[0]]; acc = 0
    for i, s in enumerate(seg):
        if acc + s >= goal:
            k = (goal - acc) / s if s else 0
            out.append((loop[i][0] + (loop[i + 1][0] - loop[i][0]) * k, loop[i][1] + (loop[i + 1][1] - loop[i][1]) * k)); break
        out.append(loop[i + 1]); acc += s
    return out

def shape_face(d, kind, c, r, S):
    fy = c + r * FACE_DY.get(kind, 0.0); ew = r * 0.13
    for ex in (-0.3, 0.3):
        d.ellipse([c + r * ex - ew, fy - r * 0.2 - ew * 1.2, c + r * ex + ew, fy - r * 0.2 + ew * 1.2], fill=(255, 255, 255))
        d.ellipse([c + r * ex - ew * 0.6, fy - r * 0.15 - ew * 0.7, c + r * ex + ew * 0.6, fy - r * 0.15 + ew * 0.7], fill=COL["dark"])
        d.ellipse([c + r * ex - ew * 0.25, fy - r * 0.22 - ew * 0.3, c + r * ex + ew * 0.1, fy - r * 0.22], fill=(255, 255, 255))
    d.arc([c - r * 0.25, fy - r * 0.1, c + r * 0.25, fy + r * 0.28], 20, 160, fill=COL["dark"], width=int(r * 0.07))
    for ex in (-0.5, 0.5):
        d.ellipse([c + r * ex - r * 0.11, fy + r * 0.02, c + r * ex + r * 0.11, fy + r * 0.14], fill=(255, 150, 170, 170))

# ---------- animales (caritas simples, de frente) ----------
ANIMALS = ("vaca", "perro", "gato", "pato", "oveja", "cerdo", "gallina", "caballo", "rana")
ANIMAL_COL = {"vaca": "pink", "perro": "red", "gato": "orange", "pato": "yellow", "oveja": "cyan",
              "cerdo": "pink", "gallina": "red", "caballo": "orange", "rana": "green"}

def _eyes(d, c, y, r, dx=0.32, s=0.15):
    ew = r * s
    for ex in (-dx, dx):
        x = c + r * ex
        d.ellipse([x - ew, y - ew * 1.2, x + ew, y + ew * 1.2], fill=(255, 255, 255), outline=COL["dark"], width=max(1, int(ew * 0.18)))
        d.ellipse([x - ew * 0.62, y - ew * 0.55, x + ew * 0.62, y + ew * 0.85], fill=COL["dark"])
        d.ellipse([x - ew * 0.3, y - ew * 0.45, x + ew * 0.08, y - ew * 0.05], fill=(255, 255, 255))

def _cheeks(d, c, y, r, dx=0.55):
    for ex in (-dx, dx):
        d.ellipse([c + r * ex - r * 0.12, y - r * 0.07, c + r * ex + r * 0.12, y + r * 0.07], fill=(255, 150, 170, 190))

def animal_face(d, kind, c, r, W, C):
    lw = max(2, int(W * 0.012))
    if kind == "vaca":
        for sx in (-1, 1):   # cuernos y orejas
            d.polygon([(c + sx * r * 0.42, c - r * 0.72), (c + sx * r * 0.62, c - r * 1.22), (c + sx * r * 0.72, c - r * 0.62)], fill=(250, 230, 170))
            d.ellipse([c + sx * r * 0.7 - r * 0.38, c - r * 0.62, c + sx * r * 0.7 + r * 0.38, c - r * 0.28], fill=(245, 245, 245), outline=COL["dark"], width=lw)
            d.ellipse([c + sx * r * 0.78 - r * 0.2, c - r * 0.54, c + sx * r * 0.78 + r * 0.2, c - r * 0.36], fill=C("pink"))
        d.ellipse([c - r * 0.78, c - r * 0.9, c + r * 0.78, c + r * 0.7], fill=(250, 250, 250), outline=COL["dark"], width=lw)
        d.ellipse([c - r * 0.7, c - r * 0.78, c - r * 0.22, c - r * 0.3], fill=COL["dark"])
        d.ellipse([c + r * 0.28, c - r * 0.1, c + r * 0.66, c + r * 0.3], fill=COL["dark"])
        d.ellipse([c - r * 0.62, c + r * 0.12, c + r * 0.62, c + r * 0.98], fill=C("pink"), outline=COL["dark"], width=lw)
        for sx in (-1, 1):
            d.ellipse([c + sx * r * 0.25 - r * 0.09, c + r * 0.45, c + sx * r * 0.25 + r * 0.09, c + r * 0.62], fill=(170, 80, 100))
        _eyes(d, c, c - r * 0.28, r)
        d.arc([c - r * 0.22, c + r * 0.62, c + r * 0.22, c + r * 0.86], 20, 160, fill=COL["dark"], width=lw)
    elif kind == "perro":
        body = C("brown"); ear = (100, 60, 35) if not C("brown") == (205, 205, 215) else (185, 185, 198)
        d.ellipse([c - r * 0.9, c - r * 0.85, c + r * 0.9, c + r * 0.85], fill=body)
        d.ellipse([c - r * 0.42, c + r * 0.0, c + r * 0.42, c + r * 0.78], fill=(235, 205, 165) if body != (205, 205, 215) else (225, 225, 232))
        for sx in (-1, 1):   # orejas caídas
            d.ellipse([c + sx * r * 0.95 - r * 0.32, c - r * 0.85, c + sx * r * 0.95 + r * 0.32, c + r * 0.45], fill=ear)
        d.ellipse([c - r * 0.6, c - r * 0.62, c - r * 0.05, c - r * 0.05], fill=(235, 205, 165) if body != (205, 205, 215) else (225, 225, 232))
        _eyes(d, c, c - r * 0.3, r)
        d.ellipse([c - r * 0.18, c + r * 0.08, c + r * 0.18, c + r * 0.32], fill=COL["dark"])
        d.ellipse([c - r * 0.08, c + r * 0.11, c + r * 0.02, c + r * 0.18], fill=(255, 255, 255, 180))
        d.line([(c, c + r * 0.32), (c, c + r * 0.45)], fill=COL["dark"], width=lw)
        d.arc([c - r * 0.25, c + r * 0.3, c, c + r * 0.55], 0, 180, fill=COL["dark"], width=lw)
        d.arc([c, c + r * 0.3, c + r * 0.25, c + r * 0.55], 0, 180, fill=COL["dark"], width=lw)
        d.rounded_rectangle([c - r * 0.1, c + r * 0.5, c + r * 0.1, c + r * 0.75], radius=int(r * 0.1), fill=C("red"))
        _cheeks(d, c, c + r * 0.15, r)
    elif kind == "gato":
        body = C("orange")
        for sx in (-1, 1):
            d.polygon([(c + sx * r * 0.85, c - r * 0.25), (c + sx * r * 0.75, c - r * 1.15), (c + sx * r * 0.2, c - r * 0.65)], fill=body)
            d.polygon([(c + sx * r * 0.7, c - r * 0.4), (c + sx * r * 0.68, c - r * 0.92), (c + sx * r * 0.38, c - r * 0.62)], fill=COL["pink"] if body != (205, 205, 215) else (225, 225, 232))
        d.ellipse([c - r * 0.95, c - r * 0.8, c + r * 0.95, c + r * 0.85], fill=body)
        for k in (-0.25, 0.0, 0.25):   # rayitas
            d.line([(c + r * k, c - r * 0.78), (c + r * k * 0.8, c - r * 0.5)], fill=(225, 110, 20) if body != (205, 205, 215) else (185, 185, 198), width=int(W * 0.02))
        d.ellipse([c - r * 0.4, c + r * 0.05, c + r * 0.4, c + r * 0.6], fill=(255, 235, 210) if body != (205, 205, 215) else (225, 225, 232))
        _eyes(d, c, c - r * 0.2, r, dx=0.35, s=0.16)
        d.polygon([(c - r * 0.1, c + r * 0.1), (c + r * 0.1, c + r * 0.1), (c, c + r * 0.22)], fill=COL["pink"] if body != (205, 205, 215) else (185, 185, 198))
        d.arc([c - r * 0.2, c + r * 0.12, c, c + r * 0.36], 0, 180, fill=COL["dark"], width=lw)
        d.arc([c, c + r * 0.12, c + r * 0.2, c + r * 0.36], 0, 180, fill=COL["dark"], width=lw)
        for sx in (-1, 1):   # bigotes
            for dy in (-0.05, 0.08):
                d.line([(c + sx * r * 0.42, c + r * (0.2 + dy)), (c + sx * r * 1.12, c + r * (0.14 + dy * 2.2))], fill=COL["dark"], width=max(1, lw // 2))
        _cheeks(d, c, c + r * 0.05, r, 0.6)
    elif kind == "pato":
        body = C("yellow")
        for k, (x, y) in enumerate(((-0.1, -1.0), (0.08, -1.08), (0.22, -0.98))):   # copete
            d.ellipse([c + r * x - r * 0.12, c + r * y - r * 0.2, c + r * x + r * 0.12, c + r * y + r * 0.2], fill=body)
        d.ellipse([c - r * 0.92, c - r * 0.92, c + r * 0.92, c + r * 0.92], fill=body)
        _eyes(d, c, c - r * 0.3, r, dx=0.34, s=0.17)
        bk = C("orange") if body != (205, 205, 215) else (185, 185, 198)
        d.ellipse([c - r * 0.6, c + r * 0.0, c + r * 0.6, c + r * 0.38], fill=bk)
        d.ellipse([c - r * 0.52, c + r * 0.24, c + r * 0.52, c + r * 0.56], fill=(235, 120, 20) if body != (205, 205, 215) else (175, 175, 188))
        d.line([(c - r * 0.5, c + r * 0.3), (c + r * 0.5, c + r * 0.3)], fill=(200, 95, 15), width=lw)
        for sx in (-1, 1): d.ellipse([c + sx * r * 0.2 - r * 0.04, c + r * 0.1, c + sx * r * 0.2 + r * 0.04, c + r * 0.16], fill=(170, 80, 10))
        _cheeks(d, c, c + r * 0.02, r, 0.68)
    elif kind == "oveja":
        wool = (250, 250, 252) if C("cyan") != (205, 205, 215) else (205, 205, 215)
        for i in range(12):
            a = math.radians(i * 30); x, y = c + r * 0.72 * math.cos(a), c + r * 0.72 * math.sin(a)
            d.ellipse([x - r * 0.36, y - r * 0.36, x + r * 0.36, y + r * 0.36], fill=wool, outline=(215, 215, 225), width=lw)
        d.ellipse([c - r * 0.8, c - r * 0.8, c + r * 0.8, c + r * 0.8], fill=wool)
        face = (95, 85, 95) if wool[0] == 250 else (160, 160, 172)
        for sx in (-1, 1):
            d.ellipse([c + sx * r * 0.62 - r * 0.3, c - r * 0.32, c + sx * r * 0.62 + r * 0.3, c - r * 0.08], fill=face)
        d.ellipse([c - r * 0.48, c - r * 0.5, c + r * 0.48, c + r * 0.78], fill=face)
        for (x, y) in ((-0.25, -0.62), (0.0, -0.72), (0.25, -0.62)):   # flequillo
            d.ellipse([c + r * x - r * 0.2, c + r * y - r * 0.2, c + r * x + r * 0.2, c + r * y + r * 0.2], fill=wool)
        _eyes(d, c, c - r * 0.12, r, dx=0.2, s=0.13)
        d.arc([c - r * 0.16, c + r * 0.3, c + r * 0.16, c + r * 0.52], 20, 160, fill=(255, 255, 255), width=lw)
        _cheeks(d, c, c + r * 0.22, r, 0.3)
    else:
        g = C("red") == (205, 205, 215)
        def G(rgb):   # color fijo de detalle; en gris, gris con la misma luminosidad
            if not g: return rgb
            v = int(150 + 0.36 * (0.3 * rgb[0] + 0.59 * rgb[1] + 0.11 * rgb[2])); return (v, v, min(255, v + 8))
        if kind == "cerdo":
            body = C("pink"); dk = G((235, 110, 150))
            for sx in (-1, 1):   # orejas triangulares
                d.polygon([(c + sx * r * 0.25, c - r * 0.72), (c + sx * r * 0.85, c - r * 1.12), (c + sx * r * 0.82, c - r * 0.35)], fill=body)
                d.polygon([(c + sx * r * 0.42, c - r * 0.7), (c + sx * r * 0.76, c - r * 0.95), (c + sx * r * 0.74, c - r * 0.5)], fill=dk)
            d.ellipse([c - r * 0.95, c - r * 0.85, c + r * 0.95, c + r * 0.9], fill=body)
            _eyes(d, c, c - r * 0.35, r, dx=0.36, s=0.14)
            d.ellipse([c - r * 0.42, c - r * 0.08, c + r * 0.42, c + r * 0.42], fill=G((255, 170, 200)), outline=dk, width=lw)
            for sx in (-1, 1):
                d.ellipse([c + sx * r * 0.16 - r * 0.07, c + r * 0.06, c + sx * r * 0.16 + r * 0.07, c + r * 0.28], fill=G((180, 70, 110)))
            d.arc([c - r * 0.22, c + r * 0.42, c + r * 0.22, c + r * 0.68], 20, 160, fill=COL["dark"], width=lw)
            _cheeks(d, c, c + r * 0.2, r, 0.66)
        elif kind == "gallina":
            body = G((252, 252, 250)) if not g else (215, 215, 222); red = C("red") if not g else (175, 175, 188)
            for (x, y, rr) in ((-0.22, -0.88, 0.2), (0.0, -1.0, 0.24), (0.22, -0.88, 0.2)):   # cresta
                d.ellipse([c + r * x - r * rr, c + r * y - r * rr, c + r * x + r * rr, c + r * y + r * rr], fill=red)
            d.ellipse([c - r * 0.88, c - r * 0.85, c + r * 0.88, c + r * 0.92], fill=body, outline=G((215, 215, 225)), width=lw)
            _eyes(d, c, c - r * 0.3, r, dx=0.33, s=0.15)
            d.polygon([(c - r * 0.2, c - r * 0.02), (c + r * 0.2, c - r * 0.02), (c, c + r * 0.3)], fill=G((255, 185, 40)))
            d.line([(c - r * 0.2, c + r * 0.08), (c + r * 0.2, c + r * 0.08)], fill=G((220, 140, 20)), width=lw)
            d.ellipse([c - r * 0.1, c + r * 0.28, c + r * 0.1, c + r * 0.55], fill=red)   # barbilla
            _cheeks(d, c, c + r * 0.05, r, 0.58)
        elif kind == "caballo":
            body = C("brown"); light = G((225, 180, 135)); mane = G((70, 40, 25))
            for sx in (-1, 1):   # orejas
                d.polygon([(c + sx * r * 0.2, c - r * 0.75), (c + sx * r * 0.55, c - r * 1.25), (c + sx * r * 0.62, c - r * 0.6)], fill=body)
                d.polygon([(c + sx * r * 0.33, c - r * 0.78), (c + sx * r * 0.52, c - r * 1.08), (c + sx * r * 0.55, c - r * 0.7)], fill=light)
            d.ellipse([c - r * 0.68, c - r * 0.95, c + r * 0.68, c + r * 0.55], fill=body)
            d.ellipse([c - r * 0.58, c + r * 0.05, c + r * 0.58, c + r * 1.02], fill=light)
            for (x, y, rr) in ((-0.15, -0.88, 0.2), (0.08, -0.95, 0.22), (0.25, -0.82, 0.17)):   # flequillo
                d.ellipse([c + r * x - rr * r, c + r * y - rr * r, c + r * x + rr * r, c + r * y + rr * r], fill=mane)
            d.polygon([(c - r * 0.1, c - r * 0.6), (c + r * 0.1, c - r * 0.6), (c, c - r * 0.35)], fill=G((255, 255, 255)))   # mancha
            _eyes(d, c, c - r * 0.3, r, dx=0.32, s=0.14)
            for sx in (-1, 1):
                d.ellipse([c + sx * r * 0.24 - r * 0.08, c + r * 0.42, c + sx * r * 0.24 + r * 0.08, c + r * 0.62], fill=G((120, 70, 45)))
            d.arc([c - r * 0.25, c + r * 0.6, c + r * 0.25, c + r * 0.88], 20, 160, fill=COL["dark"], width=lw)
            _cheeks(d, c, c + r * 0.12, r, 0.52)
        elif kind == "rana":
            body = C("green"); belly = G((185, 235, 140))
            for sx in (-1, 1):   # ojos saltones
                d.ellipse([c + sx * r * 0.45 - r * 0.36, c - r * 0.95, c + sx * r * 0.45 + r * 0.36, c - r * 0.25], fill=body)
            d.ellipse([c - r * 1.0, c - r * 0.6, c + r * 1.0, c + r * 0.8], fill=body)
            d.ellipse([c - r * 0.6, c + r * 0.05, c + r * 0.6, c + r * 0.75], fill=belly)
            _eyes(d, c, c - r * 0.6, r, dx=0.45, s=0.2)
            d.arc([c - r * 0.62, c - r * 0.35, c + r * 0.62, c + r * 0.38], 25, 155, fill=COL["dark"], width=int(lw * 1.4))
            for sx in (-1, 1):
                d.ellipse([c + sx * r * 0.12 - r * 0.04, c - r * 0.2, c + sx * r * 0.12 + r * 0.04, c - r * 0.13], fill=COL["dark"])
            _cheeks(d, c, c + r * 0.05, r, 0.7)

def granero(d, c, r, W):
    rd, wh = (215, 50, 50), (255, 255, 255); lw = int(W * 0.022)
    d.polygon([(c - r * 1.2, c - r * 0.25), (c, c - r * 1.2), (c + r * 1.2, c - r * 0.25)], fill=(170, 35, 40))
    d.line([(c - r * 1.25, c - r * 0.2), (c, c - r * 1.25), (c + r * 1.25, c - r * 0.2)], fill=wh, width=lw)
    d.rectangle([c - r * 1.0, c - r * 0.35, c + r * 1.0, c + r * 1.15], fill=rd)
    d.rectangle([c - r * 0.45, c + r * 0.25, c + r * 0.45, c + r * 1.15], fill=wh)
    d.rectangle([c - r * 0.37, c + r * 0.33, c + r * 0.37, c + r * 1.15], fill=rd)
    d.line([(c - r * 0.37, c + r * 0.33), (c + r * 0.37, c + r * 1.15)], fill=wh, width=lw)
    d.line([(c + r * 0.37, c + r * 0.33), (c - r * 0.37, c + r * 1.15)], fill=wh, width=lw)
    d.rectangle([c - r * 0.2, c - r * 0.75, c + r * 0.2, c - r * 0.35], fill=wh)
    d.rectangle([c - r * 0.14, c - r * 0.69, c + r * 0.14, c - r * 0.41], fill=(250, 210, 90))

# ---------- frutas (episodio de frutas) ----------
# ---------- animales de la selva (caritas, mismo estilo que la granja) ----------
JUNGLE = ("leon", "mono", "elefantito", "serpiente", "loro", "jirafa", "cocodrilo", "palmera")
ANIMAL_COL.update({"leon": "orange", "mono": "brown", "elefantito": "blue", "serpiente": "green", "loro": "red",
                   "jirafa": "yellow", "cocodrilo": "green", "palmera": "green"})

def _ell_pts(cx, cy, a, b, ang, n=40):
    ca, sa = math.cos(math.radians(ang)), math.sin(math.radians(ang))
    return [(cx + a * math.cos(2 * math.pi * k / n) * ca - b * math.sin(2 * math.pi * k / n) * sa,
             cy + a * math.cos(2 * math.pi * k / n) * sa + b * math.sin(2 * math.pi * k / n) * ca) for k in range(n)]

def jungle_face(d, kind, c, r, W, C, K):
    lw = max(2, int(W * 0.012)); dk = COL["dark"]
    if kind == "leon":
        mane = K((200, 105, 30)); face = C("yellow") if C("yellow") != (205, 205, 215) else (215, 215, 222)
        face = K((250, 200, 70)); light = K((255, 235, 170))
        for i in range(14):   # melena
            a = math.radians(i * 360 / 14); x, y = c + r * 0.82 * math.cos(a), c + r * 0.82 * math.sin(a)
            d.ellipse([x - r * 0.38, y - r * 0.38, x + r * 0.38, y + r * 0.38], fill=mane)
        d.ellipse([c - r * 0.95, c - r * 0.95, c + r * 0.95, c + r * 0.95], fill=K((225, 130, 40)))
        for sx in (-1, 1):   # orejitas
            d.ellipse([c + sx * r * 0.52 - r * 0.2, c - r * 0.8, c + sx * r * 0.52 + r * 0.2, c - r * 0.4], fill=face)
            d.ellipse([c + sx * r * 0.52 - r * 0.1, c - r * 0.7, c + sx * r * 0.52 + r * 0.1, c - r * 0.5], fill=K((235, 150, 120)))
        d.ellipse([c - r * 0.7, c - r * 0.68, c + r * 0.7, c + r * 0.72], fill=face)
        d.ellipse([c - r * 0.42, c + r * 0.02, c + r * 0.42, c + r * 0.58], fill=light)
        _eyes(d, c, c - r * 0.22, r, dx=0.3, s=0.14)
        d.polygon([(c - r * 0.16, c + r * 0.05), (c + r * 0.16, c + r * 0.05), (c, c + r * 0.22)], fill=K((150, 70, 40)))
        d.arc([c - r * 0.2, c + r * 0.12, c, c + r * 0.38], 0, 180, fill=dk, width=lw)
        d.arc([c, c + r * 0.12, c + r * 0.2, c + r * 0.38], 0, 180, fill=dk, width=lw)
        for sx in (-1, 1):
            for (x, y) in ((0.2, 0.3), (0.3, 0.22), (0.3, 0.38)):
                d.ellipse([c + sx * r * x - r * 0.03, c + r * y - r * 0.03, c + sx * r * x + r * 0.03, c + r * y + r * 0.03], fill=K((180, 120, 60)))
        _cheeks(d, c, c + r * 0.12, r, 0.5)
    elif kind == "mono":
        body = K((140, 85, 45)); skin = K((245, 205, 160))
        for sx in (-1, 1):   # orejas grandes
            d.ellipse([c + sx * r * 0.88 - r * 0.32, c - r * 0.35, c + sx * r * 0.88 + r * 0.32, c + r * 0.3], fill=body)
            d.ellipse([c + sx * r * 0.88 - r * 0.18, c - r * 0.2, c + sx * r * 0.88 + r * 0.18, c + r * 0.16], fill=skin)
        d.ellipse([c - r * 0.85, c - r * 0.9, c + r * 0.85, c + r * 0.85], fill=body)
        for (x, y, rr) in ((-0.06, -0.95, 0.14), (0.1, -1.0, 0.12)):   # pelitos
            d.ellipse([c + r * x - r * rr, c + r * y - r * rr, c + r * x + r * rr, c + r * y + r * rr], fill=body)
        for sx in (-1, 1):   # máscara en forma de corazón
            d.ellipse([c + sx * r * 0.27 - r * 0.33, c - r * 0.62, c + sx * r * 0.27 + r * 0.33, c + r * 0.05], fill=skin)
        d.ellipse([c - r * 0.55, c - r * 0.12, c + r * 0.55, c + r * 0.72], fill=skin)
        _eyes(d, c, c - r * 0.3, r, dx=0.27, s=0.14)
        for sx in (-1, 1):
            d.ellipse([c + sx * r * 0.08 - r * 0.04, c + r * 0.08, c + sx * r * 0.08 + r * 0.04, c + r * 0.16], fill=K((120, 70, 40)))
        d.chord([c - r * 0.3, c + r * 0.12, c + r * 0.3, c + r * 0.55], 10, 170, fill=K((170, 60, 60)), outline=dk, width=lw)
        _cheeks(d, c, c + r * 0.15, r, 0.46)
    elif kind == "elefantito":
        body = C("blue") if C("blue") != (205, 205, 215) else (205, 205, 215)
        body = K((150, 170, 205)); inner = K((240, 170, 190)); dark2 = K((120, 140, 180))
        for sx in (-1, 1):   # orejas enormes
            d.ellipse([c + sx * r * 0.78 - r * 0.55, c - r * 0.75, c + sx * r * 0.78 + r * 0.55, c + r * 0.45], fill=body, outline=dark2, width=lw)
            d.ellipse([c + sx * r * 0.82 - r * 0.36, c - r * 0.55, c + sx * r * 0.82 + r * 0.36, c + r * 0.28], fill=inner)
        d.ellipse([c - r * 0.68, c - r * 0.8, c + r * 0.68, c + r * 0.5], fill=body)
        pts = []   # trompa que baja y se enrosca hacia arriba
        for k in range(28):
            u = k / 27
            x = c + r * (0.0 + 0.32 * math.sin(u * math.pi * 0.9) * u)
            y = c + r * (0.05 + 0.95 * math.sin(u * math.pi * 0.62))
            pts.append((x, y, r * (0.22 - 0.1 * u)))
        for (x, y, rr) in pts: d.ellipse([x - rr, y - rr, x + rr, y + rr], fill=body)
        for (x, y, rr) in pts[4::5]: d.arc([x - rr, y - rr * 0.3, x + rr, y + rr * 0.3], 20, 160, fill=dark2, width=max(1, lw // 2))
        _eyes(d, c, c - r * 0.3, r, dx=0.3, s=0.14)
        _cheeks(d, c, c + r * 0.02, r, 0.42)
    elif kind == "serpiente":
        body = K((90, 190, 80)); dark2 = K((60, 150, 60)); spot = K((255, 215, 60))
        d.polygon([(c + r * 0.55, c + r * 0.75), (c + r * 1.05, c + r * 1.0), (c + r * 0.7, c + r * 0.62)], fill=dark2)   # colita
        for k, (y, w) in enumerate(((0.72, 0.92), (0.36, 0.78))):   # cuerpo enroscado
            d.ellipse([c - r * w, c + r * (y - 0.26), c + r * w, c + r * (y + 0.3)], fill=dark2 if k == 0 else body, outline=dark2, width=lw)
            for j in range(-2, 3):
                x = c + j * r * w * 0.36
                d.ellipse([x - r * 0.07, c + r * (y + 0.06), x + r * 0.07, c + r * (y + 0.18)], fill=spot)
        d.ellipse([c - r * 0.75, c - r * 0.85, c + r * 0.75, c + r * 0.2], fill=body)
        for (x, y) in ((-0.35, -0.62), (0.0, -0.75), (0.35, -0.62)):
            d.ellipse([c + r * x - r * 0.08, c + r * y - r * 0.06, c + r * x + r * 0.08, c + r * y + r * 0.06], fill=spot)
        _eyes(d, c, c - r * 0.38, r, dx=0.3, s=0.15)
        d.arc([c - r * 0.4, c - r * 0.3, c + r * 0.4, c + r * 0.06], 20, 160, fill=dk, width=lw)
        tg = K((230, 40, 70)); tw = int(lw * 1.6)   # lengua bífida que sale de la boca
        d.line([(c, c + r * 0.05), (c, c + r * 0.3)], fill=tg, width=tw)
        d.line([(c, c + r * 0.28), (c - r * 0.1, c + r * 0.42)], fill=tg, width=tw)
        d.line([(c, c + r * 0.28), (c + r * 0.1, c + r * 0.42)], fill=tg, width=tw)
        for sx in (-1, 1): d.ellipse([c + sx * r * 0.1 - r * 0.03, c - r * 0.16, c + sx * r * 0.1 + r * 0.03, c - r * 0.1], fill=dark2)
        _cheeks(d, c, c - r * 0.18, r, 0.52)
    elif kind == "loro":
        body = K((230, 50, 55))
        for k, (col, ang) in enumerate(((K((255, 205, 40)), -30), (K((60, 140, 240)), 0), (K((80, 200, 90)), 30))):   # copete
            d.polygon(_ell_pts(c + r * 0.45 * math.sin(math.radians(ang)), c - r * 0.95, r * 0.13, r * 0.38, ang), fill=col)
        d.ellipse([c - r * 0.85, c - r * 0.85, c + r * 0.85, c + r * 0.85], fill=body)
        for sx in (-1, 1):   # parches blancos de los ojos
            d.ellipse([c + sx * r * 0.36 - r * 0.28, c - r * 0.52, c + sx * r * 0.36 + r * 0.28, c - r * 0.0], fill=K((255, 255, 255)))
        _eyes(d, c, c - r * 0.26, r, dx=0.36, s=0.13)
        # pico curvo
        d.chord([c - r * 0.3, c - r * 0.12, c + r * 0.3, c + r * 0.7], 180, 360, fill=K((250, 215, 120)), outline=dk, width=lw)
        d.polygon([(c - r * 0.3, c + r * 0.29), (c + r * 0.3, c + r * 0.29), (c + r * 0.02, c + r * 0.62)], fill=K((250, 215, 120)))
        d.line([(c - r * 0.3, c + r * 0.29), (c + r * 0.02, c + r * 0.62), (c + r * 0.3, c + r * 0.29)], fill=dk, width=lw)
        d.ellipse([c - r * 0.22, c + r * 0.3, c + r * 0.22, c + r * 0.52], fill=K((60, 60, 70)))
        _cheeks(d, c, c + r * 0.12, r, 0.6)
    elif kind == "jirafa":
        face = K((250, 205, 80)); spot = K((200, 120, 40)); light = K((255, 230, 170))
        for sx in (-1, 1):   # cuernitos (osiconos) y orejas
            d.line([(c + sx * r * 0.22, c - r * 0.6), (c + sx * r * 0.28, c - r * 1.1)], fill=face, width=int(r * 0.14))
            d.ellipse([c + sx * r * 0.28 - r * 0.12, c - r * 1.22, c + sx * r * 0.28 + r * 0.12, c - r * 0.98], fill=spot)
            d.polygon(_ell_pts(c + sx * r * 0.62, c - r * 0.5, r * 0.28, r * 0.12, -sx * 25), fill=face)
            d.polygon(_ell_pts(c + sx * r * 0.62, c - r * 0.5, r * 0.16, r * 0.06, -sx * 25), fill=K((240, 160, 140)))
        d.ellipse([c - r * 0.55, c - r * 0.8, c + r * 0.55, c + r * 0.6], fill=face)
        for (x, y, rr) in ((-0.32, -0.55, 0.1), (0.3, -0.6, 0.08), (-0.4, 0.05, 0.09), (0.38, 0.0, 0.1), (0.05, -0.72, 0.07)):
            d.ellipse([c + r * x - r * rr, c + r * y - r * rr * 0.85, c + r * x + r * rr, c + r * y + r * rr * 0.85], fill=spot)
        d.ellipse([c - r * 0.45, c + r * 0.15, c + r * 0.45, c + r * 0.98], fill=light)
        _eyes(d, c, c - r * 0.25, r, dx=0.26, s=0.13)
        for sx in (-1, 1): d.ellipse([c + sx * r * 0.15 - r * 0.05, c + r * 0.38, c + sx * r * 0.15 + r * 0.05, c + r * 0.5], fill=spot)
        d.arc([c - r * 0.22, c + r * 0.55, c + r * 0.22, c + r * 0.82], 20, 160, fill=dk, width=lw)
        _cheeks(d, c, c + r * 0.1, r, 0.42)
    elif kind == "cocodrilo":
        body = K((80, 170, 80)); dark2 = K((55, 135, 60)); belly = K((190, 230, 140))
        for sx in (-1, 1):   # ojos sobre bultitos
            d.ellipse([c + sx * r * 0.38 - r * 0.3, c - r * 0.98, c + sx * r * 0.38 + r * 0.3, c - r * 0.38], fill=body)
        d.rounded_rectangle([c - r * 0.85, c - r * 0.6, c + r * 0.85, c + r * 0.15], radius=int(r * 0.35), fill=body)
        d.rounded_rectangle([c - r * 0.62, c - r * 0.1, c + r * 0.62, c + r * 0.95], radius=int(r * 0.3), fill=body)   # hocico
        d.rounded_rectangle([c - r * 0.55, c + r * 0.42, c + r * 0.55, c + r * 0.88], radius=int(r * 0.22), fill=belly)
        d.line([(c - r * 0.6, c + r * 0.45), (c + r * 0.6, c + r * 0.45)], fill=dk, width=lw)
        for j in range(6):   # dientitos
            x = c - r * 0.45 + j * r * 0.18
            d.polygon([(x - r * 0.06, c + r * 0.45), (x + r * 0.06, c + r * 0.45), (x, c + r * 0.58)], fill=K((255, 255, 255)))
        for sx in (-1, 1): d.ellipse([c + sx * r * 0.18 - r * 0.06, c + r * 0.05, c + sx * r * 0.18 + r * 0.06, c + r * 0.15], fill=dark2)
        for (x, y) in ((-0.5, -0.35), (0.5, -0.35), (0.0, -0.45)):
            d.ellipse([c + r * x - r * 0.07, c + r * y - r * 0.05, c + r * x + r * 0.07, c + r * y + r * 0.05], fill=dark2)
        _eyes(d, c, c - r * 0.68, r, dx=0.38, s=0.15)
        _cheeks(d, c, c - r * 0.2, r, 0.6)
    elif kind == "palmera":
        trunk = K((160, 105, 55)); leaf = K((60, 175, 75)); leaf2 = K((40, 140, 60))
        for k in range(9):   # tronco curvo en segmentos
            u = k / 8; x = c + r * 0.25 * math.sin(u * 1.4) ; y = c + r * (1.2 - u * 1.35)
            d.ellipse([x - r * 0.17, y - r * 0.12, x + r * 0.17, y + r * 0.12], fill=trunk, outline=K((120, 75, 35)), width=lw)
        tx, ty = c + r * 0.25 * math.sin(1.4), c - r * 0.15
        for ang, col in ((200, leaf2), (340, leaf2), (160, leaf), (20, leaf), (235, leaf), (305, leaf), (270, leaf2)):
            a = math.radians(ang); L_ = r * 0.72
            d.polygon(_ell_pts(tx + L_ * 0.55 * math.cos(a), ty + L_ * 0.55 * math.sin(a) + r * 0.08, L_ * 0.6, r * 0.15, ang), fill=col)
        for sx in (-0.12, 0.08, 0.0):
            d.ellipse([tx + r * sx - r * 0.1, ty + r * 0.02, tx + r * sx + r * 0.1, ty + r * 0.22], fill=K((120, 70, 35)))

FRUITS = ("banana", "naranja", "uvas", "fresa", "pera")
LEAF, LEAF2, STEM = (80, 175, 70), (55, 140, 55), (125, 80, 45)

def _leaf(d, K, x, y, w, h, ang):
    pts = []
    for k in range(24):
        th = 2 * math.pi * k / 24; ex, ey = w * math.cos(th), h * math.sin(th) * (1 - 0.35 * math.cos(th))
        a = math.radians(ang); pts.append((x + ex * math.cos(a) - ey * math.sin(a), y + ex * math.sin(a) + ey * math.cos(a)))
    d.polygon(pts, fill=K(LEAF))
    a = math.radians(ang); d.line([(x - w * 0.8 * math.cos(a), y - w * 0.8 * math.sin(a)), (x + w * 0.8 * math.cos(a), y + w * 0.8 * math.sin(a))], fill=K(LEAF2), width=max(2, int(h * 0.12)))

def fruit_draw(d, kind, c, r, W, K):
    lw = max(2, int(W * 0.012))
    if kind == "banana":
        cy0 = c - r * 0.85; R = r * 1.12; outer, inner, mid = [], [], []
        for i in range(61):
            u = i / 60; a = math.radians(30 + 120 * u); th = r * (0.1 + 0.5 * math.sin(math.pi * u) ** 0.8)
            ca, sa = math.cos(a), math.sin(a)
            outer.append((c - r * 0.08 + (R + th / 2) * ca, cy0 + (R + th / 2) * sa)); inner.append((c - r * 0.08 + (R - th / 2) * ca, cy0 + (R - th / 2) * sa))
            mid.append((c - r * 0.08 + (R - th * 0.1) * ca, cy0 + (R - th * 0.1) * sa))
        d.polygon(outer + inner[::-1], fill=K((255, 214, 50)), outline=K((215, 160, 20)))
        d.line(outer + inner[::-1] + [outer[0]], fill=K((215, 160, 20)), width=lw, joint="curve")
        d.line(mid[8:52], fill=K((250, 235, 140)), width=int(r * 0.07), joint="curve")
        x0, y0 = (outer[0][0] + inner[0][0]) / 2, (outer[0][1] + inner[0][1]) / 2   # tallo (derecha)
        d.polygon([(x0 - r * 0.05, y0 - r * 0.02), (x0 + r * 0.22, y0 - r * 0.32), (x0 + r * 0.32, y0 - r * 0.22), (x0 + r * 0.06, y0 + r * 0.08)], fill=K((120, 150, 60)))
        x1, y1 = (outer[-1][0] + inner[-1][0]) / 2, (outer[-1][1] + inner[-1][1]) / 2
        d.ellipse([x1 - r * 0.07, y1 - r * 0.07, x1 + r * 0.07, y1 + r * 0.07], fill=K((90, 60, 30)))
    elif kind == "naranja":
        d.ellipse([c - r * 0.95, c - r * 0.85, c + r * 0.95, c + r * 1.05], fill=K((255, 150, 35)), outline=K((225, 115, 15)), width=lw)
        rn = random.Random(7)
        for _ in range(26):
            a = rn.uniform(0, 2 * math.pi); q = rn.uniform(0.1, 0.8); x, y = c + r * 0.95 * q * math.cos(a), c + r * 0.1 + r * 0.9 * q * math.sin(a)
            d.ellipse([x - r * 0.03, y - r * 0.03, x + r * 0.03, y + r * 0.03], fill=K((240, 125, 20)))
        d.ellipse([c - r * 0.6, c - r * 0.55, c - r * 0.25, c - r * 0.2], fill=K((255, 205, 140)))
        d.line([(c, c - r * 0.82), (c + r * 0.05, c - r * 1.0)], fill=K(STEM), width=int(r * 0.09))
        _leaf(d, K, c + r * 0.32, c - r * 0.98, r * 0.32, r * 0.14, -20)
    elif kind == "uvas":
        d.line([(c, c - r * 0.75), (c + r * 0.12, c - r * 1.15)], fill=K(STEM), width=int(r * 0.09))
        _leaf(d, K, c + r * 0.42, c - r * 1.0, r * 0.36, r * 0.18, -25)
        g = r * 0.25
        for row, (yy, n) in enumerate(((-0.55, 4), (-0.12, 3), (0.3, 3), (0.7, 2), (1.05, 1))):
            for k in range(n):
                x = c + (k - (n - 1) / 2) * g * 1.75 + (0.06 * r if row % 2 else 0); y = c + r * yy
                d.ellipse([x - g, y - g, x + g, y + g], fill=K((150, 75, 200)), outline=K((105, 45, 155)), width=lw)
                d.ellipse([x - g * 0.55, y - g * 0.6, x - g * 0.15, y - g * 0.2], fill=K((215, 175, 240)))
    elif kind == "fresa":
        body = K((235, 45, 70))
        d.ellipse([c - r * 0.92, c - r * 0.62, c + r * 0.92, c + r * 0.42], fill=body)
        d.polygon([(c - r * 0.9, c - r * 0.18), (c + r * 0.9, c - r * 0.18), (c + r * 0.18, c + r * 1.0), (c - r * 0.18, c + r * 1.0)], fill=body)
        d.ellipse([c - r * 0.22, c + r * 0.8, c + r * 0.22, c + r * 1.12], fill=body)
        for (x, y) in ((-0.55, -0.25), (-0.2, -0.3), (0.2, -0.3), (0.55, -0.25), (-0.38, 0.1), (0.0, 0.08), (0.38, 0.1),
                       (-0.2, 0.45), (0.2, 0.45), (0.0, 0.78)):
            d.ellipse([c + r * x - r * 0.04, c + r * y - r * 0.065, c + r * x + r * 0.04, c + r * y + r * 0.065], fill=K((255, 225, 90)))
        d.polygon(star_pts(c, c - r * 0.6, r * 0.62, r * 0.22, n=6, rot=-90), fill=K(LEAF))
        d.line([(c, c - r * 0.65), (c + r * 0.06, c - r * 1.02)], fill=K((70, 150, 60)), width=int(r * 0.09))
        d.ellipse([c - r * 0.6, c - r * 0.45, c - r * 0.3, c - r * 0.2], fill=K((255, 150, 165)))
    elif kind == "pera":
        body = K((175, 212, 70)); ol = K((130, 170, 40))
        d.ellipse([c - r * 0.48, c - r * 0.85, c + r * 0.48, c + r * 0.1], fill=body, outline=ol, width=lw)
        d.ellipse([c - r * 0.82, c - r * 0.25, c + r * 0.82, c + r * 1.12], fill=body, outline=ol, width=lw)
        d.polygon([(c - r * 0.46, c - r * 0.3), (c + r * 0.46, c - r * 0.3), (c + r * 0.74, c + r * 0.2), (c - r * 0.74, c + r * 0.2)], fill=body)
        d.ellipse([c - r * 0.45, c - r * 0.1, c - r * 0.15, c + r * 0.35], fill=K((220, 240, 160)))
        d.line([(c, c - r * 0.82), (c + r * 0.1, c - r * 1.18)], fill=K(STEM), width=int(r * 0.09))
        _leaf(d, K, c + r * 0.38, c - r * 1.05, r * 0.3, r * 0.14, -15)

# ---------- vocales (episodio de las vocales) ----------
VOWELS = ("A", "E", "I", "O", "U")
VCOL = {"A": "red", "E": "blue", "I": "green", "O": "orange", "U": "purple"}
VOWEL_OBJS = ("abeja", "arbol", "elefante", "iglu", "isla", "oso", "uno")

def letter_draw(im, ch, W, K):
    """Letra grande con borde blanco y sombra (kind 'L_A', 'L_a'...)."""
    col = K(COL[VCOL.get(ch.upper(), "red")]); d = ImageDraw.Draw(im)
    f = font(W * (0.86 if ch.isupper() else 0.95)); c = W / 2
    d.text((c + W * 0.025, c + W * 0.035), ch, font=f, fill=(40, 40, 60, 110), anchor="mm", stroke_width=int(W * 0.045), stroke_fill=(40, 40, 60, 110))
    d.text((c, c), ch, font=f, fill=col, anchor="mm", stroke_width=int(W * 0.045), stroke_fill=(255, 255, 255))

def vowel_obj_draw(im, d, kind, c, r, W, K):
    lw = max(2, int(W * 0.012)); dark = COL["dark"]
    if kind == "abeja":
        for sx, a in ((-0.15, -25), (0.3, 20)):   # alas
            d.ellipse([c + r * sx - r * 0.38, c - r * 1.0, c + r * sx + r * 0.38, c - r * 0.25], fill=K((205, 240, 255)) + (220,), outline=K((140, 200, 235)), width=lw)
        body = Image.new("RGBA", im.size, (0, 0, 0, 0)); bd = ImageDraw.Draw(body)
        box = [c - r * 0.8, c - r * 0.55, c + r * 0.95, c + r * 0.6]
        bd.ellipse(box, fill=K((255, 205, 40)))
        for x in (0.05, 0.45):
            bd.rectangle([c + r * x, c - r * 0.7, c + r * (x + 0.2), c + r * 0.7], fill=K(dark))
        mask = Image.new("L", im.size, 0); ImageDraw.Draw(mask).ellipse(box, fill=255)
        im.paste(body, (0, 0), mask); d = ImageDraw.Draw(im)
        d.ellipse(box, outline=K((60, 50, 40)), width=lw)
        d.polygon([(c + r * 0.92, c - r * 0.08), (c + r * 1.22, c + r * 0.03), (c + r * 0.92, c + r * 0.14)], fill=K(dark))
        hx = c - r * 0.78
        for sx in (-1, 1):   # antenas
            d.line([(hx + sx * r * 0.12, c - r * 0.38), (hx + sx * r * 0.28, c - r * 0.82)], fill=K(dark), width=lw)
            d.ellipse([hx + sx * r * 0.28 - r * 0.07, c - r * 0.89, hx + sx * r * 0.28 + r * 0.07, c - r * 0.75], fill=K(dark))
        d.ellipse([hx - r * 0.45, c - r * 0.45, hx + r * 0.45, c + r * 0.42], fill=K((255, 215, 70)), outline=K((60, 50, 40)), width=lw)
        _eyes(d, hx, c - r * 0.08, r, dx=0.17, s=0.1)
        d.arc([hx - r * 0.15, c + r * 0.02, hx + r * 0.15, c + r * 0.24], 20, 160, fill=K(dark), width=lw)
        _cheeks(d, hx, c + r * 0.12, r, 0.3)
    elif kind == "elefante":
        g = K((165, 175, 200)); gd = K((125, 135, 165))
        for sx in (-1, 1):   # orejas grandes
            d.ellipse([c + sx * r * 0.78 - r * 0.55, c - r * 0.85, c + sx * r * 0.78 + r * 0.55, c + r * 0.35], fill=g, outline=gd, width=lw)
            d.ellipse([c + sx * r * 0.82 - r * 0.36, c - r * 0.65, c + sx * r * 0.82 + r * 0.36, c + r * 0.15], fill=K((250, 175, 190)))
        d.ellipse([c - r * 0.68, c - r * 0.8, c + r * 0.68, c + r * 0.55], fill=g, outline=gd, width=lw)
        tr = [(c + r * 0.0, c + r * 0.15), (c + r * 0.02, c + r * 0.55), (c + r * 0.12, c + r * 0.85), (c + r * 0.32, c + r * 1.0), (c + r * 0.48, c + r * 0.92)]
        d.line(tr, fill=gd, width=int(r * 0.34), joint="curve"); d.line(tr, fill=g, width=int(r * 0.26), joint="curve")
        for (x, y) in tr[1:4]:
            d.arc([x - r * 0.1, y - r * 0.03, x + r * 0.1, y + r * 0.05], 20, 160, fill=gd, width=max(1, lw // 2))
        _eyes(d, c, c - r * 0.25, r, dx=0.3, s=0.14)
        _cheeks(d, c, c + r * 0.08, r, 0.45)
        for sx in (-1, 1):   # colmillos chiquitos
            d.polygon([(c + sx * r * 0.2, c + r * 0.35), (c + sx * r * 0.33, c + r * 0.38), (c + sx * r * 0.3, c + r * 0.55)], fill=K((255, 252, 240)))
    elif kind == "iglu":
        d.ellipse([c - r * 1.3, c + r * 0.6, c + r * 1.3, c + r * 1.05], fill=K((235, 245, 255)))
        cy0 = c + r * 0.8; rx = r * 1.1; ry = r * 1.25
        d.pieslice([c - rx, cy0 - ry, c + rx, cy0 + ry], 180, 360, fill=K((240, 248, 255)), outline=K((150, 195, 230)), width=lw * 2)
        rows = 5
        for k in range(1, rows):
            y = cy0 - ry * k / rows; hw = rx * math.sqrt(max(0, 1 - ((cy0 - y) / ry) ** 2))
            d.line([(c - hw, y), (c + hw, y)], fill=K((170, 205, 235)), width=lw)
        for k in range(rows):
            y0, y1 = cy0 - ry * k / rows, cy0 - ry * (k + 1) / rows; hw = rx * math.sqrt(max(0, 1 - ((cy0 - y0) / ry) ** 2))
            nb = max(2, int(5 - k)); off = 0.5 if k % 2 else 0
            for j in range(nb):
                x = c - hw + (j + off + 0.5) * (2 * hw / (nb + 0.5))
                if abs(x - c) < hw * 0.95: d.line([(x, y0), (x, y1 + 2)], fill=K((170, 205, 235)), width=lw)
        d.pieslice([c - r * 0.38, cy0 - r * 0.75, c + r * 0.38, cy0 + r * 0.75], 180, 360, fill=K((60, 110, 190)))
        d.rectangle([c - r * 0.38, cy0 - r * 0.02, c + r * 0.38, cy0 + r * 0.04], fill=K((60, 110, 190)))
    elif kind == "oso":
        b = K((165, 105, 60)); bl = K((230, 190, 145))
        for sx in (-1, 1):
            d.ellipse([c + sx * r * 0.68 - r * 0.3, c - r * 1.0, c + sx * r * 0.68 + r * 0.3, c - r * 0.4], fill=b)
            d.ellipse([c + sx * r * 0.68 - r * 0.16, c - r * 0.86, c + sx * r * 0.68 + r * 0.16, c - r * 0.54], fill=bl)
        d.ellipse([c - r * 0.92, c - r * 0.85, c + r * 0.92, c + r * 0.85], fill=b)
        d.ellipse([c - r * 0.42, c + r * 0.0, c + r * 0.42, c + r * 0.62], fill=bl)
        _eyes(d, c, c - r * 0.25, r, dx=0.33, s=0.14)
        d.ellipse([c - r * 0.17, c + r * 0.08, c + r * 0.17, c + r * 0.3], fill=K(dark))
        d.ellipse([c - r * 0.08, c + r * 0.11, c + r * 0.0, c + r * 0.17], fill=(255, 255, 255, 170))
        d.line([(c, c + r * 0.3), (c, c + r * 0.42)], fill=K(dark), width=lw)
        d.arc([c - r * 0.2, c + r * 0.3, c, c + r * 0.52], 0, 180, fill=K(dark), width=lw)
        d.arc([c, c + r * 0.3, c + r * 0.2, c + r * 0.52], 0, 180, fill=K(dark), width=lw)
        _cheeks(d, c, c + r * 0.12, r, 0.58)
    elif kind == "arbol":
        d.rounded_rectangle([c - r * 0.18, c + r * 0.1, c + r * 0.18, c + r * 1.2], radius=int(r * 0.06), fill=K((140, 90, 50)))
        d.polygon([(c - r * 0.18, c + r * 1.2), (c - r * 0.42, c + r * 1.25), (c + r * 0.42, c + r * 1.25), (c + r * 0.18, c + r * 1.2)], fill=K((140, 90, 50)))
        for (x, y, rr) in ((-0.5, -0.1, 0.5), (0.5, -0.1, 0.5), (0, -0.55, 0.6), (-0.3, 0.25, 0.42), (0.3, 0.25, 0.42), (0, 0.0, 0.5)):
            d.ellipse([c + r * x - r * rr, c + r * y - r * rr, c + r * x + r * rr, c + r * y + r * rr], fill=K((85, 180, 75)))
        for (x, y, rr) in ((-0.25, -0.65, 0.22), (0.35, -0.35, 0.18)):
            d.ellipse([c + r * x - r * rr, c + r * y - r * rr, c + r * x + r * rr, c + r * y + r * rr], fill=K((130, 210, 110)))
        for (x, y) in ((-0.5, -0.05), (0.15, -0.6), (0.55, 0.05), (-0.1, 0.3), (0.3, -0.15)):
            d.ellipse([c + r * x - r * 0.09, c + r * y - r * 0.09, c + r * x + r * 0.09, c + r * y + r * 0.09], fill=K((235, 60, 60)))
    elif kind == "isla":
        d.ellipse([c - r * 1.35, c + r * 0.5, c + r * 1.35, c + r * 1.25], fill=K((70, 160, 235)))
        for k in range(3):
            x = c - r * 0.9 + k * r * 0.9; d.arc([x - r * 0.18, c + r * 0.95, x + r * 0.18, c + r * 1.15], 200, 340, fill=(255, 255, 255), width=lw)
        d.chord([c - r * 0.95, c + r * 0.35, c + r * 0.95, c + r * 1.05], 180, 360, fill=K((250, 215, 120)))
        tr = [(c - r * 0.05, c + r * 0.62), (c + r * 0.02, c + r * 0.2), (c + r * 0.15, c - r * 0.2), (c + r * 0.3, c - r * 0.5)]
        d.line(tr, fill=K((150, 100, 55)), width=int(r * 0.16), joint="curve")
        tx, ty = tr[-1]
        for ang in (-160, -120, -60, -20, 30, 170):
            a = math.radians(ang); _leaf(d, K, tx + r * 0.36 * math.cos(a), ty + r * 0.22 * math.sin(a) + r * 0.05, r * 0.42, r * 0.13, ang)
        for (x, y) in ((0.2, -0.38), (0.38, -0.36)):
            d.ellipse([c + r * x - r * 0.08, c + r * y - r * 0.08, c + r * x + r * 0.08, c + r * y + r * 0.08], fill=K((120, 80, 40)))
    elif kind == "uno":
        d.ellipse([c - r, c - r, c + r, c + r], fill=K(COL["purple"]), outline=(255, 255, 255), width=int(W * 0.03))
        d.text((c, c + r * 0.05), "1", font=font(r * 1.5), fill=(255, 255, 255), anchor="mm", stroke_width=int(W * 0.015), stroke_fill=K(dark))

# ---------- letras M y P: colores de las consonantes y objetos nuevos ----------
VCOL.update({"M": "pink", "P": "blue", "S": "green", "L": "orange"})
LETTER_SPRITES = ("mariposa", "limon", "sopa")   # limón y sopa: episodio de las letras S y L

def letter_sprite_draw(d, kind, c, r, W, C, K):
    lw = max(2, int(W * 0.012))
    if kind in ("limon", "sopa"): return sl_sprite_draw(d, kind, c, r, W, C, K)
    if kind == "mariposa":   # mariposa de frente con alas de colores
        wa = C("purple"); wb = K((255, 130, 190)); ol = K((110, 60, 170)); body = K((95, 60, 125))
        for sx in (-1, 1):
            xa, xb = c + sx * r * 0.06, c + sx * r * 1.05
            d.ellipse([min(xa, xb), c - r * 0.98, max(xa, xb), c + r * 0.12], fill=wa, outline=ol, width=lw)   # ala de arriba
            xa, xb = c + sx * r * 0.04, c + sx * r * 0.78
            d.ellipse([min(xa, xb), c - r * 0.08, max(xa, xb), c + r * 0.88], fill=wb, outline=ol, width=lw)   # ala de abajo
            x, y = c + sx * r * 0.58, c - r * 0.45
            d.ellipse([x - r * 0.22, y - r * 0.22, x + r * 0.22, y + r * 0.22], fill=K(COL["yellow"]), outline=(255, 255, 255), width=lw)
            x, y = c + sx * r * 0.42, c + r * 0.45
            d.ellipse([x - r * 0.13, y - r * 0.13, x + r * 0.13, y + r * 0.13], fill=(255, 255, 255, 220))
            d.line([(c + sx * r * 0.06, c - r * 0.78), (c + sx * r * 0.22, c - r * 1.08), (c + sx * r * 0.34, c - r * 1.18)], fill=body, width=lw, joint="curve")   # antenas
            d.ellipse([c + sx * r * 0.34 - r * 0.07, c - r * 1.25, c + sx * r * 0.34 + r * 0.07, c - r * 1.11], fill=body)
        d.rounded_rectangle([c - r * 0.12, c - r * 0.45, c + r * 0.12, c + r * 0.9], radius=int(r * 0.12), fill=body)
        hy = c - r * 0.6; hr = r * 0.27
        d.ellipse([c - hr, hy - hr, c + hr, hy + hr], fill=body)
        _eyes(d, c, hy - r * 0.03, r, dx=0.11, s=0.085)
        d.arc([c - r * 0.1, hy + r * 0.0, c + r * 0.1, hy + r * 0.16], 20, 160, fill=(255, 255, 255), width=lw)

def sl_sprite_draw(d, kind, c, r, W, C, K):
    lw = max(2, int(W * 0.012))
    if kind == "limon":   # limón amarillo con puntitas, hoja y brillo
        body = K((255, 222, 40)); ol = K((215, 170, 10))
        pts = []
        for i in range(120):
            a = 2 * math.pi * i / 120; ca, sa = math.cos(a), math.sin(a)
            tip = 0.16 * max(0.0, abs(ca)) ** 14   # puntitas a los lados
            pts.append((c + r * (0.92 + tip) * ca, c + r * 0.12 + r * 0.66 * sa))
        d.polygon(pts, fill=body); d.line(pts + [pts[0]], fill=ol, width=lw, joint="curve")
        rn = random.Random(11)
        for _ in range(22):
            a = rn.uniform(0, 2 * math.pi); q = rn.uniform(0.15, 0.8)
            x, y = c + r * 0.85 * q * math.cos(a), c + r * 0.12 + r * 0.58 * q * math.sin(a)
            d.ellipse([x - r * 0.025, y - r * 0.025, x + r * 0.025, y + r * 0.025], fill=K((240, 200, 20)))
        d.ellipse([c - r * 0.55, c - r * 0.3, c - r * 0.12, c - r * 0.08], fill=K((255, 245, 170)))
        d.line([(c, c - r * 0.52), (c + r * 0.04, c - r * 0.72)], fill=K(STEM), width=int(r * 0.08))
        _leaf(d, K, c + r * 0.3, c - r * 0.72, r * 0.36, r * 0.15, -18)
    elif kind == "sopa":   # plato hondo con sopa caliente, vapor y cuchara
        for k, dx in enumerate((-0.35, 0.0, 0.35)):   # vapor
            pts = [(c + r * dx + r * 0.09 * math.sin(j / 3.0 + k), c - r * 0.25 - r * 0.07 * j) for j in range(11)]
            d.line(pts, fill=(255, 255, 255, 210), width=int(r * 0.08), joint="curve")
        d.line([(c + r * 0.35, c - r * 0.05), (c + r * 0.95, c - r * 0.6)], fill=K((180, 185, 200)), width=int(r * 0.1))   # cuchara
        d.ellipse([c + r * 0.82, c - r * 0.72, c + r * 1.06, c - r * 0.5], fill=K((180, 185, 200)))
        d.chord([c - r * 0.98, c - r * 0.45, c + r * 0.98, c + r * 0.98], 0, 180, fill=K(COL["red"]), outline=K((190, 45, 45)), width=lw)   # el plato
        d.ellipse([c - r * 0.98, c - r * 0.0, c + r * 0.98, c + r * 0.52], fill=K((255, 175, 60)), outline=K((190, 45, 45)), width=lw)   # la sopa
        for (x, y, cc) in ((-0.45, 0.25, (110, 190, 80)), (0.1, 0.18, (255, 120, 40)), (0.5, 0.3, (110, 190, 80)), (-0.1, 0.36, (255, 120, 40))):
            d.ellipse([c + r * (x - 0.08), c + r * (y - 0.06), c + r * (x + 0.08), c + r * (y + 0.06)], fill=K(cc))
        d.rounded_rectangle([c - r * 0.4, c + r * 0.86, c + r * 0.4, c + r * 1.0], radius=int(r * 0.05), fill=K((190, 45, 45)))
        for x in (-0.55, 0.55): d.ellipse([c + r * (x - 0.1), c + r * 0.62, c + r * (x + 0.1), c + r * 0.74], fill=K((255, 150, 160)))

# ---------- opuestos: objetos nuevos (luna, taza, helado, auto, caracol, caritas, vasos, puertas) ----------
OPP_SPRITES = ("luna", "taza", "helado", "auto", "caracol", "carafeliz", "caratriste", "vaso_lleno", "vaso_vacio", "puerta_a", "puerta_c")

def opp_sprite_draw(d, kind, c, r, W, C, K):
    lw = max(2, int(W * 0.014)); dk = K(COL["dark"])
    if kind == "luna":
        d.ellipse([c - r * 1.05, c - r * 1.05, c + r * 1.05, c + r * 1.05], fill=K((255, 226, 110)))
        d.ellipse([c - r * 0.25, c - r * 1.35, c + r * 1.45, c + r * 0.55], fill=(0, 0, 0, 0))
        for (x, y, rr) in ((-0.55, 0.45, 0.13), (-0.75, -0.15, 0.09), (-0.2, 0.8, 0.08)):
            d.ellipse([c + r * x - r * rr, c + r * y - r * rr, c + r * x + r * rr, c + r * y + r * rr], fill=K((240, 200, 80)))
        d.arc([c - r * 0.78, c - r * 0.28, c - r * 0.42, c - r * 0.02], 20, 160, fill=dk, width=lw)
        d.arc([c - r * 0.72, c + r * 0.12, c - r * 0.32, c + r * 0.45], 20, 150, fill=dk, width=lw)
        d.ellipse([c - r * 0.98, c - r * 0.02, c - r * 0.72, c + r * 0.16], fill=(255, 150, 170, 170))
    elif kind == "taza":
        d.ellipse([c - r * 1.2, c + r * 0.82, c + r * 1.0, c + r * 1.18], fill=K((250, 250, 255)), outline=K((200, 205, 220)), width=lw)
        d.ellipse([c + r * 0.25, c - r * 0.2, c + r * 1.1, c + r * 0.7], outline=C("red"), width=int(r * 0.17))
        d.rounded_rectangle([c - r * 0.95, c - r * 0.45, c + r * 0.55, c + r * 0.98], radius=int(r * 0.3), fill=C("red"))
        d.ellipse([c - r * 0.95, c - r * 0.62, c + r * 0.55, c - r * 0.25], fill=C("red"))
        d.ellipse([c - r * 0.85, c - r * 0.55, c + r * 0.45, c - r * 0.32], fill=K((120, 70, 40)))
        heart(d, c - r * 0.2, c + r * 0.3, r * 0.32, K((255, 255, 255)))
    elif kind == "helado":
        d.polygon([(c - r * 0.6, c + r * 0.05), (c + r * 0.6, c + r * 0.05), (c, c + r * 1.45)], fill=K((228, 172, 100)))
        def _edge(sd, f): return (c + sd * r * 0.6 * (1 - f), c + r * 0.05 + r * 1.4 * f)
        for f in (0.0, 0.2, 0.4):
            for sd in (-1, 1):
                d.line([_edge(sd, f), _edge(-sd, f + 0.35)], fill=K((196, 135, 70)), width=lw)
        d.ellipse([c - r * 0.55, c - r * 1.2, c + r * 0.55, c - r * 0.2], fill=K((170, 225, 250)))
        d.ellipse([c - r * 0.72, c - r * 0.58, c + r * 0.72, c + r * 0.3], fill=C("pink"))
        for x in (-0.5, -0.1, 0.35):
            d.ellipse([c + r * x - r * 0.12, c + r * 0.1, c + r * x + r * 0.12, c + r * 0.42], fill=C("pink"))
        d.ellipse([c - r * 0.14, c - r * 1.42, c + r * 0.14, c - r * 1.14], fill=K((230, 45, 60)))
        _eyes(d, c, c - r * 0.2, r * 0.9, dx=0.28, s=0.13)
        d.arc([c - r * 0.2, c - r * 0.12, c + r * 0.2, c + r * 0.15], 20, 160, fill=dk, width=lw)
    elif kind == "auto":
        d.rounded_rectangle([c - r * 1.25, c - r * 0.15, c + r * 1.25, c + r * 0.6], radius=int(r * 0.25), fill=C("red"))
        d.polygon([(c - r * 0.75, c - r * 0.12), (c - r * 0.5, c - r * 0.72), (c + r * 0.4, c - r * 0.72), (c + r * 0.75, c - r * 0.12)], fill=C("red"))
        d.polygon([(c - r * 0.6, c - r * 0.16), (c - r * 0.43, c - r * 0.6), (c - r * 0.07, c - r * 0.6), (c - r * 0.07, c - r * 0.16)], fill=K((170, 225, 250)))
        d.polygon([(c + r * 0.03, c - r * 0.16), (c + r * 0.03, c - r * 0.6), (c + r * 0.36, c - r * 0.6), (c + r * 0.6, c - r * 0.16)], fill=K((170, 225, 250)))
        d.ellipse([c + r * 1.0, c - r * 0.02, c + r * 1.22, c + r * 0.2], fill=K((255, 230, 90)))
        d.rectangle([c - r * 1.25, c + r * 0.12, c + r * 1.25, c + r * 0.2], fill=K((255, 255, 255)))
        for x in (-0.68, 0.68):
            d.ellipse([c + r * x - r * 0.33, c + r * 0.28, c + r * x + r * 0.33, c + r * 0.94], fill=dk)
            d.ellipse([c + r * x - r * 0.14, c + r * 0.47, c + r * x + r * 0.14, c + r * 0.75], fill=K((200, 200, 210)))
    elif kind == "caracol":
        body = K((255, 205, 120)); dbody = K((225, 160, 80))
        d.rounded_rectangle([c - r * 1.3, c + r * 0.5, c + r * 1.0, c + r * 0.95], radius=int(r * 0.22), fill=body, outline=dbody, width=lw)
        d.ellipse([c + r * 0.5, c - r * 0.25, c + r * 1.2, c + r * 0.9], fill=body, outline=dbody, width=lw)
        for (x0, x1) in ((0.7, 0.62), (1.02, 1.16)):
            d.line([(c + r * x0, c - r * 0.05), (c + r * x1, c - r * 0.62)], fill=dbody, width=int(lw * 1.6))
            d.ellipse([c + r * x1 - r * 0.12, c - r * 0.76, c + r * x1 + r * 0.12, c - r * 0.52], fill=(255, 255, 255), outline=dk, width=lw)
            d.ellipse([c + r * x1 - r * 0.05, c - r * 0.68, c + r * x1 + r * 0.07, c - r * 0.56], fill=dk)
        d.arc([c + r * 0.72, c + r * 0.2, c + r * 1.05, c + r * 0.5], 20, 160, fill=dk, width=lw)
        d.ellipse([c - r * 1.05, c - r * 0.7, c + r * 0.55, c + r * 0.85], fill=C("purple"), outline=K((120, 70, 190)), width=lw)
        sx, sy = c - r * 0.25, c + r * 0.08
        pts = [(sx + r * 0.68 * (1 - a / (5.2 * math.pi)) * math.cos(a), sy + r * 0.68 * (1 - a / (5.2 * math.pi)) * math.sin(a)) for a in [i * 0.15 for i in range(int(5 * math.pi / 0.15))]]
        d.line(pts, fill=K((215, 185, 250)), width=int(lw * 1.5), joint="curve")
    elif kind in ("carafeliz", "caratriste"):
        happy = kind == "carafeliz"
        d.ellipse([c - r * 1.1, c - r * 1.1, c + r * 1.1, c + r * 1.1], fill=K((255, 214, 70)), outline=K((235, 170, 40)), width=lw)
        _eyes(d, c, c - r * 0.25, r * 1.1, dx=0.32, s=0.15)
        if happy:
            d.chord([c - r * 0.55, c - r * 0.1, c + r * 0.55, c + r * 0.75], 0, 180, fill=K((150, 40, 55)))
            d.ellipse([c - r * 0.25, c + r * 0.45, c + r * 0.25, c + r * 0.72], fill=K((255, 120, 140)))
            _cheeks(d, c, c + r * 0.2, r * 1.1, dx=0.62)
        else:
            d.arc([c - r * 0.42, c + r * 0.38, c + r * 0.42, c + r * 0.95], 200, 340, fill=dk, width=int(lw * 1.6))
            for sx_ in (-1, 1):
                d.line([(c + sx_ * r * 0.18, c - r * 0.62), (c + sx_ * r * 0.55, c - r * 0.5)], fill=dk, width=int(lw * 1.4))
    elif kind in ("vaso_lleno", "vaso_vacio"):
        top, bot = c - r * 1.1, c + r * 1.15; tw, bw = r * 0.8, r * 0.6
        d.polygon([(c - tw, top), (c + tw, top), (c + bw, bot), (c - bw, bot)], fill=(225, 242, 255, 110))
        if kind == "vaso_lleno":
            wl = top + r * 0.3; k_ = (wl - top) / (bot - top); ww = tw - (tw - bw) * k_
            d.polygon([(c - ww, wl), (c + ww, wl), (c + bw, bot), (c - bw, bot)], fill=C("blue"))
            d.ellipse([c - ww, wl - r * 0.1, c + ww, wl + r * 0.1], fill=K((120, 175, 250)))
        d.line([(c - tw, top), (c - bw, bot), (c + bw, bot), (c + tw, top)], fill=K((150, 180, 210)), width=int(lw * 1.6), joint="curve")
        d.ellipse([c - tw, top - r * 0.1, c + tw, top + r * 0.1], outline=K((150, 180, 210)), width=lw)
        d.line([(c - tw * 0.7, top + r * 0.35), (c - bw * 0.72, bot - r * 0.25)], fill=(255, 255, 255, 200), width=int(lw * 1.8))
    elif kind in ("puerta_a", "puerta_c"):
        x0, x1, y0, y1 = c - r * 0.75, c + r * 0.75, c - r * 1.3, c + r * 1.3
        d.rectangle([x0 - r * 0.14, y0 - r * 0.14, x1 + r * 0.14, y1], fill=K((255, 255, 255)))
        if kind == "puerta_c":
            d.rectangle([x0, y0, x1, y1], fill=K((175, 105, 55)))
            for (a, b_) in ((0.12, 0.45), (0.55, 0.9)):
                d.rectangle([x0 + r * 0.18, y0 + (y1 - y0) * a, x1 - r * 0.18, y0 + (y1 - y0) * b_], outline=K((140, 80, 40)), width=lw)
            d.ellipse([x1 - r * 0.38, c - r * 0.05, x1 - r * 0.14, c + r * 0.19], fill=K((255, 211, 51)))
        else:
            d.rectangle([x0, y0, x1, y1], fill=K((70, 50, 95)))
            d.rectangle([x0, y1 - r * 0.25, x1, y1], fill=K((235, 190, 110)))
            d.polygon([(x0, y0), (x0 + r * 0.55, y0 - r * 0.18), (x0 + r * 0.55, y1 + r * 0.15), (x0, y1)], fill=K((175, 105, 55)))
            d.ellipse([x0 + r * 0.34, c, x0 + r * 0.5, c + r * 0.2], fill=K((255, 211, 51)))

# paneles de opuestos: clave -> (fondo A, fondo B, función que dibuja el lado)
OPP_BG = {"tam": ((200, 235, 255), (200, 235, 255)), "pos": ((190, 228, 255), (190, 228, 255)),
          "dia": ((130, 205, 250), (40, 45, 110)), "vaso": ((255, 244, 205), (255, 244, 205)),
          "puerta": ((255, 220, 230), (255, 220, 230)), "temp": ((255, 215, 190), (210, 236, 255)),
          "vel": ((215, 245, 205), (215, 245, 205)), "cara": ((255, 240, 185), (205, 222, 252))}
_pbg = {}
def opp_panel(key, side, t, P):
    """Cuadro P x P (RGBA) con el lado A o B del opuesto, animado."""
    ck = (key, side, P)
    if ck not in _pbg:
        S = 3; Q = P * S; im = Image.new("RGBA", (Q, Q), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
        bg = OPP_BG[key][0 if side == "A" else 1]
        d.rectangle([0, 0, Q, Q], fill=bg)
        if key in ("pos", "dia", "vel"):
            gcol = (110, 190, 80) if not (key == "dia" and side == "B") else (40, 95, 60)
            d.ellipse([-Q * 0.3, Q * 0.74, Q * 1.3, Q * 1.6], fill=gcol)
        if key == "vel": d.rectangle([0, Q * 0.8, Q, Q * 0.92], fill=(150, 150, 165)); [d.rectangle([x, Q * 0.855, x + Q * 0.08, Q * 0.865], fill=(255, 255, 255)) for x in np.arange(0, Q, Q * 0.16)]
        if key == "puerta":
            for yy in np.arange(Q * 0.12, Q, Q * 0.12): d.line([(0, yy), (Q, yy)], fill=(250, 200, 215), width=S * 2)
        mask = Image.new("L", (Q, Q), 0); ImageDraw.Draw(mask).rounded_rectangle([0, 0, Q - 1, Q - 1], radius=int(Q * 0.09), fill=255)
        _pbg[ck] = (im.resize((P, P), Image.LANCZOS), mask.resize((P, P), Image.LANCZOS))
    base, mask = _pbg[ck]; im = base.copy(); d = ImageDraw.Draw(im); h = P / 2
    if key == "tam":
        if side == "A": paste_c(im, sprite("pelota", int(P * 0.92)), h, h + 8 + math.sin(t * 2.5) * 5, 1.0, math.sin(t * 2) * 4)
        else: paste_c(im, sprite("pelota", int(P * 0.3)), h, P * 0.68 + math.sin(t * 2.5) * 3, 1.0, math.sin(t * 2) * 4)
    elif key == "pos":
        if side == "A":
            y = P * 0.24 + math.sin(t * 3) * 10; paste_c(im, sprite("pelota", int(P * 0.32)), h, y, 1.0, t * 40)
            for k in range(3): d.line([(h - 40 + k * 40, y + 75), (h - 40 + k * 40, y + 120)], fill=(255, 255, 255), width=6)
        else:
            sq = 1 + 0.04 * abs(math.sin(t * 3)); paste_c(im, sprite("pelota", int(P * 0.32)), h, P * 0.74, sq)
    elif key == "dia":
        if side == "A":
            paste_c(im, sprite("sol", int(P * 0.5)), P * 0.66, P * 0.32, 1.0, t * 20)
            paste_c(im, sprite("nube", int(P * 0.42)), P * 0.28 + math.sin(t * 0.8) * 12, P * 0.5)
        else:
            rn = random.Random(11)
            for k in range(14):
                x, y = rn.uniform(0.06, 0.94) * P, rn.uniform(0.06, 0.62) * P; s = (7 + 5 * rn.random()) * (0.7 + 0.3 * math.sin(t * 4 + k))
                d.polygon(star_pts(x, y, s * 1.6, s * 0.6), fill=(255, 240, 150))
            paste_c(im, sprite("luna", int(P * 0.5)), P * 0.6, P * 0.36, 1.0, math.sin(t * 1.5) * 5)
    elif key == "vaso":
        paste_c(im, sprite("vaso_lleno" if side == "A" else "vaso_vacio", int(P * 0.82)), h, h + 15)
        if side == "A":
            for k in range(5):
                ph = (t * 0.45 + k / 5) % 1; x = h + (k - 2) * 26 + math.sin(t * 3 + k) * 6; y = P * 0.78 - ph * P * 0.42; rr = 6 + k % 3 * 2
                d.ellipse([x - rr, y - rr, x + rr, y + rr], outline=(255, 255, 255, 220), width=3)
    elif key == "puerta":
        paste_c(im, sprite("puerta_a" if side == "A" else "puerta_c", int(P * 0.9)), h, h + 22)
    elif key == "temp":
        if side == "A":
            paste_c(im, sprite("taza", int(P * 0.72)), h, P * 0.64)
            for k in range(3):
                x0 = h - 50 + k * 40
                for j in range(3):
                    ph = (t * 0.6 + j / 3 + k * 0.17) % 1; yb = P * 0.36 - ph * P * 0.3; a = int(230 * math.sin(ph * math.pi))
                    pts = [(x0 + math.sin((yy / 14) + t * 3 + k) * 9, yb - yy) for yy in range(0, 50, 5)]
                    d.line(pts, fill=(255, 255, 255, a), width=7, joint="curve")
        else:
            paste_c(im, sprite("helado", int(P * 0.78)), h, h + 12, 1.0, math.sin(t * 2) * 3)
            rn = random.Random(5)
            for k in range(12):
                x = rn.uniform(0.05, 0.95) * P + math.sin(t * 1.5 + k) * 10; y = ((rn.random() + t * 0.12) % 1) * P; s = 7 + 4 * rn.random()
                for a in range(3):
                    ang = math.radians(a * 60 + t * 40)
                    d.line([(x - s * math.cos(ang), y - s * math.sin(ang)), (x + s * math.cos(ang), y + s * math.sin(ang))], fill=(255, 255, 255, 230), width=3)
    elif key == "vel":
        if side == "A":
            ph = (t * 0.7) % 1; x = -P * 0.35 + ph * P * 1.7; y = P * 0.68 + math.sin(t * 25) * 2
            for k in range(4): d.line([(x - 120 - k * 18, y - 40 + k * 22), (x - 70 - k * 18, y - 40 + k * 22)], fill=(255, 255, 255), width=6)
            paste_c(im, sprite("auto", int(P * 0.5)), x, y)
        else:
            x = P * 0.42 + math.sin(t * 0.25) * P * 0.12
            paste_c(im, sprite("caracol", int(P * 0.55)), x, P * 0.66 + math.sin(t * 1.2) * 2)
    elif key == "cara":
        paste_c(im, sprite("carafeliz" if side == "A" else "caratriste", int(P * 0.85)), h, h + 5 + (math.sin(t * 4) * 6 if side == "A" else 0),
                1.0 + (0.03 * math.sin(t * 5) if side == "A" else 0))
        if side == "B":
            for k, sx_ in enumerate((-1, 1)):
                ph = (t * 0.5 + k * 0.5) % 1; x = h + sx_ * P * 0.15; y = P * 0.44 + ph * P * 0.28; rr = 11
                d.polygon([(x, y - rr * 1.8), (x + rr, y), (x - rr, y)], fill=(110, 180, 250, int(255 * (1 - ph))))
                d.ellipse([x - rr, y - rr, x + rr, y + rr], fill=(110, 180, 250, int(255 * (1 - ph))))
    a = np.minimum(np.asarray(im.getchannel("A")), np.asarray(mask)); im.putalpha(Image.fromarray(a))
    return im

def opp_card(im, d, panel, cx, cy, P, scale=1.0, alpha=1.0, glow=False):
    if scale <= 0.02: return
    s = P * scale / 2
    d.rounded_rectangle([cx - s + 8, cy - s + 12, cx + s + 8, cy + s + 12], radius=int(P * 0.1 * scale), fill=(40, 40, 60, int(70 * alpha)))
    if glow:
        g = s + 14 + 5 * math.sin(cx + cy)
        d.rounded_rectangle([cx - g, cy - g, cx + g, cy + g], radius=int(P * 0.12 * scale), outline=COL["yellow"], width=12)
    d.rounded_rectangle([cx - s - 9, cy - s - 9, cx + s + 9, cy + s + 9], radius=int(P * 0.1 * scale), fill=(255, 255, 255))
    paste_c(im, panel, cx, cy, scale, 0, alpha=alpha)

def opp_q_card(d, cx, cy, P, scale, t):
    if scale <= 0.02: return
    s = P * scale / 2
    d.rounded_rectangle([cx - s + 8, cy - s + 12, cx + s + 8, cy + s + 12], radius=int(P * 0.1 * scale), fill=(40, 40, 60, 70))
    d.rounded_rectangle([cx - s - 9, cy - s - 9, cx + s + 9, cy + s + 9], radius=int(P * 0.1 * scale), fill=(210, 210, 226), outline=(255, 255, 255), width=10)
    outlined(d, (cx, cy + math.sin(t * 6) * 8), "?", font(P * 0.6 * scale), (255, 255, 255), sw=max(1, int(10 * scale)))

def sparkle(d, x, y, rt, base, dur=1.2):
    if rt >= dur: return
    for j in range(10):
        a = j * 36 + rt * 90; r2 = base + rt * 230
        d.polygon(star_pts(x + r2 * math.cos(math.radians(a)), y + r2 * math.sin(math.radians(a)), 22 * (dur - rt), 9 * (dur - rt)), fill=RAINBOW[j])

def two_arrow(d, cx, cy, w, col):
    h = w * 0.28
    d.polygon([(cx - w / 2, cy), (cx - w / 2 + h * 1.2, cy - h * 1.3), (cx - w / 2 + h * 1.2, cy - h * 0.5), (cx + w / 2 - h * 1.2, cy - h * 0.5),
               (cx + w / 2 - h * 1.2, cy - h * 1.3), (cx + w / 2, cy), (cx + w / 2 - h * 1.2, cy + h * 1.3), (cx + w / 2 - h * 1.2, cy + h * 0.5),
               (cx - w / 2 + h * 1.2, cy + h * 0.5), (cx - w / 2 + h * 1.2, cy + h * 1.3)], fill=col, outline=COL["dark"], width=5)

def silhouette(spr, col=(120, 110, 170)):
    # sombra sólida: rellena los huecos semitransparentes del interior (cachetes, brillos) y conserva el borde suave
    from scipy.ndimage import binary_fill_holes, binary_erosion
    a = np.array(spr.getchannel("A")); inner = binary_erosion(binary_fill_holes(a > 8), iterations=2)
    a = np.maximum(a, (inner * 255).astype(np.uint8))
    s = Image.new("RGBA", spr.size, col + (255,)); s.putalpha(Image.fromarray(a)); return s

def mancha(d, c, r, W, base):
    """Mancha de pintura redondeada con gotitas y carita sonriente."""
    dark = tuple(int(v * 0.78) for v in base); light = tuple(int(v + (255 - v) * 0.5) for v in base)
    rn = random.Random(7)
    blobs = [(0, 0, 0.82)] + [(0.78 * math.cos(math.radians(a)), 0.78 * math.sin(math.radians(a)), 0.30 + 0.06 * (k % 2))
                              for k, a in enumerate(range(0, 360, 40))]
    drops = [(1.18, -0.55, 0.11), (-1.2, 0.35, 0.09), (0.55, 1.18, 0.1), (-0.75, -1.05, 0.08)]
    for col, grow in ((dark, 0.045), (base, 0.0)):
        for (x, y, rr) in blobs + drops:
            R = r * (rr + grow); d.ellipse([c + r * x - R, c + r * y - R, c + r * x + R, c + r * y + R], fill=col)
    d.ellipse([c - r * 0.55, c - r * 0.62, c - r * 0.2, c - r * 0.35], fill=light + (220,))
    _eyes(d, c, c - r * 0.05, r * 0.9)
    d.arc([c - r * 0.3, c + r * 0.05, c + r * 0.3, c + r * 0.45], 20, 160, fill=COL["dark"], width=int(W * 0.02))
    _cheeks(d, c, c + r * 0.2, r * 0.9)

# ---------- días de la semana ----------
DAYS = [("LUNES", "red"), ("MARTES", "orange"), ("MIÉRCOLES", "yellow"), ("JUEVES", "green"),
        ("VIERNES", "blue"), ("SÁBADO", "purple"), ("DOMINGO", "pink")]
WEEK_SPRITES = ("paleta", "regadera", "tambor", "cometa", "pastel")

def fit_font(text, maxw, size):
    while size > 10 and font(size).getlength(text) > maxw: size -= 2
    return font(size)

def week_sprite_draw(d, kind, c, r, W, C, K):
    lw = max(2, int(W * 0.014)); dk = K(COL["dark"])
    if kind == "paleta":   # paleta de pintor con pincel
        base = K((242, 210, 160)); edge = K((205, 160, 100))
        d.ellipse([c - r * 1.25, c - r * 0.9, c + r * 1.15, c + r * 0.95], fill=base, outline=edge, width=lw * 2)
        d.ellipse([c + r * 0.35, c + r * 0.2, c + r * 0.8, c + r * 0.62], fill=(0, 0, 0, 0))
        d.arc([c + r * 0.35, c + r * 0.2, c + r * 0.8, c + r * 0.62], 0, 360, fill=edge, width=lw * 2)
        for (x, y, cn) in ((-0.75, -0.15, "red"), (-0.4, -0.55, "yellow"), (0.1, -0.6, "blue"), (0.6, -0.3, "green"), (-0.55, 0.38, "purple"), (-0.05, 0.5, "pink")):
            col = C("red") if cn == "red" else K(COL[cn])
            d.ellipse([c + r * (x - 0.22), c + r * (y - 0.19), c + r * (x + 0.22), c + r * (y + 0.19)], fill=col)
        # pincel en diagonal
        d.line([(c - r * 0.1, c + r * 0.15), (c + r * 1.15, c - r * 1.15)], fill=K((150, 95, 50)), width=int(W * 0.035))
        d.polygon([(c - r * 0.18, c + r * 0.05), (c + r * 0.0, c + r * 0.25), (c - r * 0.45, c + r * 0.55)], fill=C("red"))
        d.line([(c - r * 0.05, c + r * 0.1), (c + r * 0.12, c - r * 0.07)], fill=K((200, 200, 210)), width=int(W * 0.045))
    elif kind == "regadera":   # regadera
        col = C("yellow"); dcol = tuple(max(0, v - 45) for v in col[:3])
        d.line([(c + r * 0.55, c + r * 0.35), (c + r * 1.3, c - r * 0.55)], fill=dcol, width=int(W * 0.05))
        d.polygon([(c + r * 1.15, c - r * 0.75), (c + r * 1.45, c - r * 0.45), (c + r * 1.35, c - r * 0.8)], fill=dcol)
        d.arc([c - r * 0.75, c - r * 1.15, c + r * 0.45, c - r * 0.05], 180, 360, fill=dcol, width=int(W * 0.04))
        d.rounded_rectangle([c - r * 0.95, c - r * 0.5, c + r * 0.65, c + r * 1.0], radius=int(r * 0.25), fill=col)
        d.rectangle([c - r * 0.95, c + r * 0.05, c + r * 0.65, c + r * 0.2], fill=K((255, 255, 255)))
        for (x, y) in ((1.5, -0.3), (1.65, 0.05), (1.4, 0.15)):
            gx, gy = c + r * x * 0.85, c + r * y
            d.ellipse([gx - r * 0.08, gy - r * 0.1, gx + r * 0.08, gy + r * 0.1], fill=K((90, 170, 240)))
        _eyes(d, c - r * 0.15, c + r * 0.5, r * 0.8, dx=0.3, s=0.12)
    elif kind == "tambor":   # tambor con palillos
        col = C("blue"); top = K((250, 244, 226))
        d.rectangle([c - r * 0.95, c - r * 0.35, c + r * 0.95, c + r * 0.8], fill=col)
        d.ellipse([c - r * 0.95, c + r * 0.5, c + r * 0.95, c + r * 1.1], fill=col)
        d.rectangle([c - r * 0.95, c + r * 0.62, c + r * 0.95, c + r * 0.78], fill=K((255, 211, 51)))
        d.rectangle([c - r * 0.95, c - r * 0.35, c + r * 0.95, c - r * 0.2], fill=K((255, 211, 51)))
        for k in range(5):   # cordones en zigzag
            x0 = c - r * 0.95 + k * r * 0.38
            d.line([(x0, c - r * 0.2), (x0 + r * 0.19, c + r * 0.62), (x0 + r * 0.38, c - r * 0.2)], fill=K((255, 255, 255)), width=lw * 2)
        d.ellipse([c - r * 0.95, c - r * 0.65, c + r * 0.95, c - r * 0.05], fill=top, outline=K((220, 200, 160)), width=lw * 2)
        for sx in (-1, 1):
            d.line([(c + sx * r * 0.2, c - r * 0.45), (c + sx * r * 1.05, c - r * 1.3)], fill=K((150, 95, 50)), width=int(W * 0.03))
            d.ellipse([c + sx * r * 1.05 - r * 0.14, c - r * 1.44, c + sx * r * 1.05 + r * 0.14, c - r * 1.16], fill=K((240, 70, 70)))
    elif kind == "cometa":   # cometa (barrilete) con cola de moños
        col = C("purple"); lt = tuple(int(v + (255 - v) * 0.45) for v in col[:3])
        top, rt, bot, lf = (c - r * 0.2, c - r * 1.3), (c + r * 0.65, c - r * 0.35), (c - r * 0.2, c + r * 0.85), (c - r * 1.05, c - r * 0.35)
        cen = (c - r * 0.2, c - r * 0.35)
        d.polygon([top, rt, cen], fill=col); d.polygon([rt, bot, cen], fill=lt); d.polygon([bot, lf, cen], fill=col); d.polygon([lf, top, cen], fill=lt)
        d.line([top, bot], fill=K((255, 255, 255)), width=lw); d.line([lf, rt], fill=K((255, 255, 255)), width=lw)
        tail = [(bot[0] + math.sin(k * 1.1) * r * 0.25 + k * r * 0.18, bot[1] + k * r * 0.18) for k in range(7)]
        d.line(tail, fill=K((90, 90, 110)), width=lw, joint="curve")
        for k, cn in ((2, "red"), (4, "yellow"), (6, "cyan")):
            x, y = tail[k]
            d.polygon([(x, y), (x - r * 0.2, y - r * 0.12), (x - r * 0.2, y + r * 0.12)], fill=K(COL[cn]))
            d.polygon([(x, y), (x + r * 0.2, y - r * 0.12), (x + r * 0.2, y + r * 0.12)], fill=K(COL[cn]))
        _eyes(d, cen[0], cen[1] + r * 0.05, r * 0.75, dx=0.3, s=0.12)
        d.arc([cen[0] - r * 0.18, cen[1] + r * 0.1, cen[0] + r * 0.18, cen[1] + r * 0.35], 20, 160, fill=dk, width=lw)
    elif kind == "pastel":   # pastel de dos pisos con vela
        col = C("pink"); lt = tuple(int(v + (255 - v) * 0.5) for v in col[:3]); wh = K((255, 255, 255))
        d.ellipse([c - r * 1.3, c + r * 0.95, c + r * 1.3, c + r * 1.25], fill=K((225, 225, 235)))
        d.rounded_rectangle([c - r * 1.1, c + r * 0.05, c + r * 1.1, c + r * 1.1], radius=int(r * 0.12), fill=col)
        d.rounded_rectangle([c - r * 0.75, c - r * 0.65, c + r * 0.75, c + r * 0.12], radius=int(r * 0.12), fill=lt)
        for (y0, x0, x1) in ((0.05, -1.1, 1.1), (-0.65, -0.75, 0.75)):
            d.rectangle([c + r * x0, c + r * y0, c + r * x1, c + r * (y0 + 0.14)], fill=wh)
            n = 6 if x1 > 1 else 4
            for k in range(n):
                x = c + r * x0 + (k + 0.5) * r * (x1 - x0) / n
                d.ellipse([x - r * 0.12, c + r * (y0 + 0.02), x + r * 0.12, c + r * (y0 + 0.32)], fill=wh)
        for k, cn in enumerate(("yellow", "cyan", "green", "orange", "purple")):
            x = c - r * 0.8 + k * r * 0.4
            d.ellipse([x - r * 0.07, c + r * 0.62, x + r * 0.07, c + r * 0.76], fill=K(COL[cn]))
        d.rounded_rectangle([c - r * 0.08, c - r * 1.15, c + r * 0.08, c - r * 0.6], radius=int(r * 0.04), fill=K((110, 205, 250)))
        d.polygon([(c, c - r * 1.5), (c + r * 0.13, c - r * 1.25), (c, c - r * 1.13), (c - r * 0.13, c - r * 1.25)], fill=K((255, 170, 40)))
        d.ellipse([c - r * 0.05, c - r * 1.3, c + r * 0.05, c - r * 1.18], fill=K((255, 240, 150)))

def calendar_draw(d, n, c, r, W):
    """Hoja de calendario: n = 1..7 (día) o 0 (escondido: '?')."""
    name, cn = DAYS[n - 1] if n else ("", None)
    col = COL[cn] if cn else (190, 190, 205)
    x0, y0, x1, y1 = c - r * 1.05, c - r * 1.1, c + r * 1.05, c + r * 1.25
    d.rounded_rectangle([x0 + W * 0.015, y0 + W * 0.02, x1 + W * 0.015, y1 + W * 0.02], radius=int(r * 0.18), fill=(40, 40, 60, 90))
    d.rounded_rectangle([x0, y0, x1, y1], radius=int(r * 0.18), fill=(255, 255, 255), outline=COL["dark"], width=int(W * 0.012))
    d.rounded_rectangle([x0, y0, x1, y0 + r * 0.55], radius=int(r * 0.18), fill=col, outline=COL["dark"], width=int(W * 0.012))
    d.rectangle([x0 + W * 0.006, y0 + r * 0.3, x1 - W * 0.006, y0 + r * 0.55 - W * 0.006], fill=col)
    for sx in (-0.55, 0.55):
        d.rounded_rectangle([c + r * sx - r * 0.09, y0 - r * 0.22, c + r * sx + r * 0.09, y0 + r * 0.2], radius=int(r * 0.08), fill=(120, 120, 140), outline=COL["dark"], width=int(W * 0.008))
    if n:
        d.text((c, c + r * 0.25), str(n), font=font(r * 1.15), fill=col, anchor="mm", stroke_width=int(W * 0.012), stroke_fill=COL["dark"])
        f = fit_font(name, r * 1.85, int(r * 0.36))
        d.text((c, c + r * 1.0), name, font=f, fill=COL["dark"], anchor="mm")
    else:
        d.text((c, c + r * 0.45), "?", font=font(r * 1.3), fill=(190, 190, 205), anchor="mm", stroke_width=int(W * 0.01), stroke_fill=COL["dark"])

# ---------- meses del año ----------
MONTHS = [("ENERO", "red"), ("FEBRERO", "pink"), ("MARZO", "orange"), ("ABRIL", "yellow"), ("MAYO", "green"), ("JUNIO", "cyan"),
          ("JULIO", "blue"), ("AGOSTO", "purple"), ("SEPTIEMBRE", "lime"), ("OCTUBRE", "teal"), ("NOVIEMBRE", "magenta"), ("DICIEMBRE", "gold")]

def month_cal_draw(d, n, c, r, W):
    """Hoja de calendario de un mes: nombre arriba (en su color) y su número grande; n = 0 -> '?'."""
    name, cn = MONTHS[n - 1] if n else ("", None)
    col = COL[cn] if cn else (190, 190, 205)
    x0, y0, x1, y1 = c - r * 1.1, c - r * 1.1, c + r * 1.1, c + r * 1.25
    lw = int(W * 0.012)
    d.rounded_rectangle([x0 + W * 0.015, y0 + W * 0.02, x1 + W * 0.015, y1 + W * 0.02], radius=int(r * 0.18), fill=(40, 40, 60, 90))
    d.rounded_rectangle([x0, y0, x1, y1], radius=int(r * 0.18), fill=(255, 255, 255), outline=COL["dark"], width=lw)
    d.rounded_rectangle([x0, y0, x1, y0 + r * 0.62], radius=int(r * 0.18), fill=col, outline=COL["dark"], width=lw)
    d.rectangle([x0 + W * 0.006, y0 + r * 0.32, x1 - W * 0.006, y0 + r * 0.62 - W * 0.006], fill=col)
    for sx in (-0.6, 0.6):   # argollas
        d.rounded_rectangle([c + r * sx - r * 0.09, y0 - r * 0.22, c + r * sx + r * 0.09, y0 + r * 0.2], radius=int(r * 0.08), fill=(120, 120, 140), outline=COL["dark"], width=int(W * 0.008))
    # cuadrícula suave de días
    for j in range(4):
        for i in range(5):
            gx = x0 + r * 0.28 + i * (x1 - x0 - r * 0.56) / 4; gy = y0 + r * 0.9 + j * r * 0.36
            d.ellipse([gx - r * 0.06, gy - r * 0.06, gx + r * 0.06, gy + r * 0.06], fill=(232, 232, 242))
    if n:
        f = fit_font(name, (x1 - x0) * 0.86, int(r * 0.42))
        d.text((c, y0 + r * 0.34), name, font=f, fill=(255, 255, 255), anchor="mm", stroke_width=int(W * 0.008), stroke_fill=COL["dark"])
        d.text((c, c + r * 0.52), str(n), font=font(r * (1.15 if n < 10 else 1.0)), fill=col, anchor="mm", stroke_width=int(W * 0.012), stroke_fill=COL["dark"])
    else:
        d.text((c, c + r * 0.5), "?", font=font(r * 1.25), fill=(190, 190, 205), anchor="mm", stroke_width=int(W * 0.01), stroke_fill=COL["dark"])

STORY_SPRITES = ("canasta", "plato")

def story_sprite_draw(d, kind, c, r, W, C, K):
    lw = max(2, int(W * 0.012)); dk = K((40, 40, 60))
    if kind == "canasta":   # canasta de picnic con manija y moño
        d.arc([c - r * 0.85, c - r * 1.25, c + r * 0.85, c + r * 0.55], 180, 360, fill=K((170, 110, 55)), width=int(W * 0.045))
        d.polygon([(c - r * 1.15, c - r * 0.25), (c + r * 1.15, c - r * 0.25), (c + r * 0.85, c + r * 1.05), (c - r * 0.85, c + r * 1.05)], fill=K((205, 140, 70)))
        for k in range(1, 4):   # tejido horizontal
            y = c - r * 0.25 + k * r * 0.32; w = r * 1.15 - k * r * 0.075
            d.line([(c - w, y), (c + w, y)], fill=K((165, 105, 50)), width=lw)
        for k in range(-3, 4):   # tejido vertical
            x0 = c + k * r * 0.3; d.line([(x0, c - r * 0.25), (x0 * 0.92 + c * 0.08, c + r * 1.05)], fill=K((165, 105, 50)), width=lw)
        d.rounded_rectangle([c - r * 1.25, c - r * 0.4, c + r * 1.25, c - r * 0.15], radius=int(r * 0.1), fill=K((185, 120, 60)))
        for k in range(6):   # borde a cuadritos del mantel que asoma
            x = c - r * 1.2 + k * r * 0.4
            d.rectangle([x, c - r * 0.55, x + r * 0.4, c - r * 0.4], fill=K((235, 60, 70)) if k % 2 == 0 else K((255, 255, 255)))
        heart(d, c, c + r * 0.42, r * 0.28, C("red"))
    elif kind == "plato":   # plato visto un poco desde arriba
        d.ellipse([c - r * 1.3 + W * 0.012, c - r * 0.48 + W * 0.02, c + r * 1.3 + W * 0.012, c + r * 0.62 + W * 0.02], fill=(40, 40, 60, 70))
        d.ellipse([c - r * 1.3, c - r * 0.5, c + r * 1.3, c + r * 0.6], fill=C("cyan"), outline=K((70, 150, 220)), width=lw)
        d.ellipse([c - r * 1.0, c - r * 0.32, c + r * 1.0, c + r * 0.42], fill=K((255, 255, 255)))
        d.arc([c - r * 0.9, c - r * 0.25, c + r * 0.9, c + r * 0.38], 200, 260, fill=K((215, 235, 255)), width=lw * 2)

# ---------- emociones: caritas redondas + escenas de situaciones ----------
EMO_COL = dict(feliz=(255, 212, 60), triste=(110, 170, 250), enojado=(245, 92, 80), asustado=(185, 145, 240),
               sorprendido=(255, 158, 64), tranquilo=(125, 205, 125))
EMO_SPRITES = ("helado_caido", "bloques_caidos", "tormenta", "vela", "abrazo")

def emo_draw(d, kind, c, r, W, K):
    lw = max(2, int(W * 0.012)); dk = K((40, 40, 60))
    if kind.startswith("emo_"):
        e = kind[4:]; base = EMO_COL[e]; dark = tuple(int(v * 0.72) for v in base); R = r * 1.1
        d.ellipse([c - R + W * 0.015, c - R + W * 0.025, c + R + W * 0.015, c + R + W * 0.025], fill=(40, 40, 60, 70))
        d.ellipse([c - R, c - R, c + R, c + R], fill=K(base), outline=K(dark), width=lw * 2)
        d.arc([c - R * 0.8, c - R * 0.8, c + R * 0.8, c + R * 0.8], 200, 245, fill=(255, 255, 255, 170), width=lw * 2)
        ey = c - R * 0.16
        if e == "feliz":
            _eyes(d, c, ey, R, dx=0.33, s=0.15)
            d.chord([c - R * 0.55, c - R * 0.02, c + R * 0.55, c + R * 0.72], 0, 180, fill=K((150, 40, 55)))
            d.ellipse([c - R * 0.24, c + R * 0.44, c + R * 0.24, c + R * 0.69], fill=K((255, 120, 140)))
            _cheeks(d, c, c + R * 0.16, R, dx=0.62)
        elif e == "triste":
            _eyes(d, c, ey + R * 0.04, R, dx=0.33, s=0.13)
            for sx in (-1, 1):
                d.line([(c + sx * R * 0.16, ey - R * 0.33), (c + sx * R * 0.52, ey - R * 0.2)], fill=dk, width=int(lw * 1.6))
            d.arc([c - R * 0.36, c + R * 0.36, c + R * 0.36, c + R * 0.86], 205, 335, fill=dk, width=int(lw * 1.8))
            tx, ty = c + R * 0.42, ey + R * 0.3   # lagrimita
            d.polygon([(tx, ty - R * 0.14), (tx + R * 0.08, ty + R * 0.02), (tx - R * 0.08, ty + R * 0.02)], fill=K((215, 240, 255)))
            d.ellipse([tx - R * 0.085, ty - R * 0.04, tx + R * 0.085, ty + R * 0.12], fill=K((215, 240, 255)))
        elif e == "enojado":
            _eyes(d, c, ey + R * 0.04, R, dx=0.32, s=0.13)
            for sx in (-1, 1):
                d.line([(c + sx * R * 0.12, ey - R * 0.1), (c + sx * R * 0.55, ey - R * 0.34)], fill=dk, width=int(lw * 2.4))
            d.arc([c - R * 0.34, c + R * 0.38, c + R * 0.34, c + R * 0.78], 200, 340, fill=dk, width=int(lw * 2.0))
            for sx in (-1, 1):   # nubecitas de vapor
                for k, (ox, oy, rr) in enumerate(((0.95, -0.75, 0.13), (1.08, -0.95, 0.1), (1.18, -1.12, 0.07))):
                    x, y = c + sx * R * ox, c + R * oy
                    d.ellipse([x - R * rr, y - R * rr, x + R * rr, y + R * rr], fill=(255, 255, 255, 220))
        elif e == "asustado":
            for sx in (-1, 1):
                x = c + sx * R * 0.33
                d.ellipse([x - R * 0.19, ey - R * 0.26, x + R * 0.19, ey + R * 0.22], fill=(255, 255, 255), outline=dk, width=lw)
                d.ellipse([x - R * 0.065, ey - R * 0.02, x + R * 0.065, ey + R * 0.11], fill=dk)
                d.arc([x - R * 0.22, ey - R * 0.56, x + R * 0.22, ey - R * 0.28], 200, 340, fill=dk, width=int(lw * 1.5))
            pts = [(c - R * 0.4 + k * R * 0.1, c + R * 0.52 + (R * 0.07 if k % 2 else -R * 0.07)) for k in range(9)]
            d.line(pts, fill=dk, width=int(lw * 1.6), joint="curve")
            sx_, sy_ = c - R * 0.8, c - R * 0.45   # gota de sudor
            d.polygon([(sx_, sy_ - R * 0.16), (sx_ + R * 0.09, sy_ + R * 0.02), (sx_ - R * 0.09, sy_ + R * 0.02)], fill=K((215, 240, 255)))
            d.ellipse([sx_ - R * 0.095, sy_ - R * 0.05, sx_ + R * 0.095, sy_ + R * 0.13], fill=K((215, 240, 255)))
        elif e == "sorprendido":
            _eyes(d, c, ey, R, dx=0.33, s=0.19)
            for sx in (-1, 1):
                x = c + sx * R * 0.33
                d.arc([x - R * 0.2, ey - R * 0.62, x + R * 0.2, ey - R * 0.3], 200, 340, fill=dk, width=int(lw * 1.5))
            d.ellipse([c - R * 0.17, c + R * 0.3, c + R * 0.17, c + R * 0.74], fill=K((150, 40, 55)), outline=dk, width=lw)
        elif e == "tranquilo":
            for sx in (-1, 1):
                x = c + sx * R * 0.33
                d.arc([x - R * 0.17, ey - R * 0.12, x + R * 0.17, ey + R * 0.16], 15, 165, fill=dk, width=int(lw * 1.7))
            d.arc([c - R * 0.3, c + R * 0.2, c + R * 0.3, c + R * 0.6], 25, 155, fill=dk, width=int(lw * 1.7))
            _cheeks(d, c, c + R * 0.16, R, dx=0.6)
            for k in range(3):   # notitas de calma
                x, y = c + R * (0.75 + k * 0.17), c - R * (0.75 + k * 0.2); rr = R * (0.07 - k * 0.012)
                d.ellipse([x - rr, y - rr, x + rr, y + rr], fill=(255, 255, 255, 200))
    elif kind == "helado_caido":   # cucurucho caído y helado derretido en el piso
        d.ellipse([c - r * 1.2, c + r * 0.55, c + r * 0.6, c + r * 1.05], fill=K((255, 170, 200)))
        d.ellipse([c - r * 0.95, c + r * 0.25, c - r * 0.05, c + r * 0.95], fill=K((255, 150, 190)))
        d.ellipse([c - r * 0.75, c + r * 0.4, c - r * 0.55, c + r * 0.55], fill=K((255, 215, 230)))
        d.polygon([(c - r * 0.1, c + r * 0.45), (c + r * 1.25, c - r * 0.25), (c + r * 1.05, c + r * 0.55)], fill=K((225, 165, 90)))
        for k in range(4):
            a = k * 0.25
            d.line([(c - r * 0.1 + (r * 1.15) * a, c + r * 0.45 - r * 0.7 * a + r * 0.02), (c + r * 0.25 + r * 0.8 * a, c + r * 0.62 - r * 0.05 * a)], fill=K((190, 130, 60)), width=lw)
        for (x, y) in ((-0.5, 0.45), (-0.3, 0.62), (-0.65, 0.7)):
            d.ellipse([c + r * x - r * 0.04, c + r * y - r * 0.04, c + r * x + r * 0.04, c + r * y + r * 0.04], fill=K(COL["yellow"]))
    elif kind == "bloques_caidos":   # torre de bloques derribada
        cols = (COL["red"], COL["blue"], COL["yellow"], COL["green"], COL["orange"])
        for k, (x, y, ang) in enumerate(((-0.75, 0.7, 12), (0.1, 0.78, -6), (0.85, 0.7, 20), (-0.3, 0.05, 35), (0.55, -0.05, -28))):
            s = Image.new("RGBA", (int(r * 0.9), int(r * 0.9)), (0, 0, 0, 0)); sd = ImageDraw.Draw(s); q = r * 0.9
            sd.rounded_rectangle([q * 0.08, q * 0.08, q * 0.92, q * 0.92], radius=int(q * 0.12), fill=K(cols[k]), outline=K((40, 40, 60)), width=max(2, lw // 2))
            sd.text((q / 2, q / 2), "ABCDE"[k], font=font(q * 0.5), fill=(255, 255, 255), anchor="mm")
            s = s.rotate(ang, resample=Image.BICUBIC, expand=True)
            d._image.alpha_composite(s, (int(c + r * x - s.width / 2), int(c + r * y - s.height / 2)))
    elif kind == "tormenta":   # nube oscura con rayo y gotas
        col = K((120, 125, 150))
        for (x, y, rr) in ((-0.55, -0.1, 0.5), (0, -0.45, 0.62), (0.55, -0.12, 0.5), (0.25, 0.05, 0.42), (-0.25, 0.07, 0.42)):
            d.ellipse([c + r * x - r * rr, c + r * y - r * rr, c + r * x + r * rr, c + r * y + r * rr], fill=col)
        d.polygon([(c + r * 0.05, c + r * 0.25), (c - r * 0.3, c + r * 0.85), (c - r * 0.02, c + r * 0.82), (c - r * 0.22, c + r * 1.35),
                   (c + r * 0.38, c + r * 0.62), (c + r * 0.08, c + r * 0.65), (c + r * 0.3, c + r * 0.25)], fill=K(COL["yellow"]), outline=K((230, 160, 20)))
        for (x, y) in ((-0.75, 0.6), (-0.55, 0.95), (0.6, 0.6), (0.8, 0.95)):
            d.ellipse([c + r * x - r * 0.06, c + r * y - r * 0.11, c + r * x + r * 0.06, c + r * y + r * 0.11], fill=K((110, 180, 250)))
    elif kind == "vela":   # vela con llamita
        d.rounded_rectangle([c - r * 0.32, c - r * 0.3, c + r * 0.32, c + r * 1.15], radius=int(r * 0.1), fill=K((255, 240, 245)), outline=K((230, 190, 210)), width=lw)
        for k in range(3):
            y = c + r * (-0.05 + k * 0.4); d.line([(c - r * 0.32, y), (c + r * 0.32, y - r * 0.2)], fill=K(COL["pink"]), width=lw * 2)
        d.line([(c, c - r * 0.3), (c, c - r * 0.5)], fill=dk, width=lw)
        d.ellipse([c - r * 0.24, c - r * 1.15, c + r * 0.24, c - r * 0.45], fill=K((255, 170, 40)))
        d.polygon([(c, c - r * 1.4), (c + r * 0.2, c - r * 0.85), (c - r * 0.2, c - r * 0.85)], fill=K((255, 170, 40)))
        d.ellipse([c - r * 0.11, c - r * 0.85, c + r * 0.11, c - r * 0.52], fill=K((255, 240, 150)))
    elif kind == "abrazo":   # dos corazones que se abrazan
        heart(d, c - r * 0.35, c, r * 0.8, K(COL["pink"])); heart(d, c + r * 0.35, c + r * 0.05, r * 0.8, K(COL["red"]))
        d.ellipse([c - r * 0.78, c - r * 0.45, c - r * 0.55, c - r * 0.22], fill=(255, 255, 255, 160))

# ---------- vehículos (episodio de transportes) ----------
VEHICLES = ("autobus", "tren", "avion", "bici", "bomberos", "helicoptero", "buque")
VEH_COL = {"auto": "red", "autobus": "yellow", "tren": "green", "avion": "blue", "bici": "cyan", "bomberos": "red",
           "helicoptero": "orange", "buque": "blue", "barco": "red", "cohete": "red"}
def _wheel(d, K, x, y, rr, W):
    d.ellipse([x - rr, y - rr, x + rr, y + rr], fill=K((50, 50, 66)))
    d.ellipse([x - rr * 0.48, y - rr * 0.48, x + rr * 0.48, y + rr * 0.48], fill=K((205, 205, 215)))
    d.ellipse([x - rr * 0.16, y - rr * 0.16, x + rr * 0.16, y + rr * 0.16], fill=K((120, 120, 135)))

def vehicle_draw(d, kind, c, r, W, C, K):
    lw = max(2, int(W * 0.014)); dk = K(COL["dark"]); glass = K((170, 225, 250)); white = K((255, 255, 255))
    if kind == "autobus":   # autobús largo con muchas ventanas
        body = C("yellow"); trim = K((235, 150, 40))
        d.rounded_rectangle([c - r * 1.35, c - r * 0.78, c + r * 1.35, c + r * 0.62], radius=int(r * 0.22), fill=body)
        d.rectangle([c - r * 1.35, c + r * 0.22, c + r * 1.35, c + r * 0.34], fill=trim)
        for k in range(4):
            x0 = c - r * 1.18 + k * r * 0.52
            d.rounded_rectangle([x0, c - r * 0.6, x0 + r * 0.42, c - r * 0.12], radius=int(r * 0.07), fill=glass)
        d.rounded_rectangle([c + r * 0.92, c - r * 0.6, c + r * 1.26, c - r * 0.12], radius=int(r * 0.07), fill=glass)   # parabrisas
        d.rounded_rectangle([c + r * 0.98, c - r * 0.06, c + r * 1.2, c + r * 0.5], radius=int(r * 0.05), fill=K((245, 200, 70)), outline=trim, width=lw)   # puerta
        d.ellipse([c + r * 1.22, c + r * 0.38, c + r * 1.38, c + r * 0.54], fill=K((255, 245, 170)))
        d.rounded_rectangle([c - r * 1.42, c + r * 0.36, c - r * 1.28, c + r * 0.56], radius=int(r * 0.04), fill=K((240, 70, 70)))
        for x in (-0.78, 0.62):
            _wheel(d, K, c + r * x, c + r * 0.66, r * 0.3, W)
    elif kind == "bomberos":   # camión de bomberos con escalera y sirena
        body = C("red"); dred = K((190, 40, 45))
        d.rounded_rectangle([c - r * 1.38, c - r * 0.35, c + r * 0.55, c + r * 0.62], radius=int(r * 0.1), fill=body)
        d.rounded_rectangle([c + r * 0.45, c - r * 0.72, c + r * 1.35, c + r * 0.62], radius=int(r * 0.18), fill=body)
        d.rounded_rectangle([c + r * 0.72, c - r * 0.6, c + r * 1.24, c - r * 0.12], radius=int(r * 0.07), fill=glass)
        d.rectangle([c - r * 1.38, c + r * 0.2, c + r * 1.35, c + r * 0.3], fill=K((255, 255, 255)))
        for k in range(3):   # compartimentos
            x0 = c - r * 1.25 + k * r * 0.58
            d.rounded_rectangle([x0, c - r * 0.22, x0 + r * 0.48, c + r * 0.12], radius=int(r * 0.05), fill=dred)
        d.ellipse([c - r * 0.95, c - r * 0.2, c - r * 0.75, c + r * 0.0], outline=K((255, 220, 90)), width=lw)
        # escalera
        ly0, ly1 = c - r * 0.62, c - r * 0.44
        d.rectangle([c - r * 1.42, ly0, c + r * 0.5, ly0 + r * 0.05], fill=K((215, 215, 225)))
        d.rectangle([c - r * 1.42, ly1, c + r * 0.5, ly1 + r * 0.05], fill=K((215, 215, 225)))
        for k in range(9):
            x = c - r * 1.36 + k * r * 0.22
            d.rectangle([x, ly0, x + r * 0.045, ly1 + r * 0.05], fill=K((215, 215, 225)))
        d.rectangle([c - r * 0.2, ly1, c - r * 0.1, c - r * 0.35], fill=K((150, 150, 165)))
        # sirena
        d.rounded_rectangle([c + r * 0.65, c - r * 0.9, c + r * 0.95, c - r * 0.72], radius=int(r * 0.06), fill=K((60, 140, 250)))
        d.rounded_rectangle([c + r * 0.95, c - r * 0.9, c + r * 1.2, c - r * 0.72], radius=int(r * 0.06), fill=K((255, 80, 80)))
        d.ellipse([c + r * 1.24, c + r * 0.34, c + r * 1.4, c + r * 0.5], fill=K((255, 245, 170)))
        for x in (-0.95, -0.3, 0.88):
            _wheel(d, K, c + r * x, c + r * 0.66, r * 0.28, W)
    elif kind == "tren":   # locomotora con chimenea y humo
        body = C("green"); trim = K((235, 70, 70)); roof = K((60, 60, 80))
        for k, (x, y, rr) in enumerate(((0.55, -1.05, 0.13), (0.3, -1.22, 0.17), (-0.02, -1.3, 0.21))):
            d.ellipse([c + r * x - r * rr, c + r * y - r * rr, c + r * x + r * rr, c + r * y + r * rr], fill=K((245, 245, 250)))
        d.rounded_rectangle([c - r * 1.3, c - r * 0.75, c - r * 0.35, c + r * 0.45], radius=int(r * 0.08), fill=body)   # cabina
        d.rounded_rectangle([c - r * 1.42, c - r * 0.92, c - r * 0.23, c - r * 0.72], radius=int(r * 0.07), fill=roof)
        d.rounded_rectangle([c - r * 1.12, c - r * 0.58, c - r * 0.55, c - r * 0.12], radius=int(r * 0.07), fill=glass)
        d.rounded_rectangle([c - r * 0.4, c - r * 0.28, c + r * 1.05, c + r * 0.45], radius=int(r * 0.3), fill=body)   # caldera
        for x in (-0.05, 0.4):
            d.rectangle([c + r * x, c - r * 0.28, c + r * (x + 0.08), c + r * 0.45], fill=trim)
        d.polygon([(c + r * 0.52, c - r * 0.25), (c + r * 0.45, c - r * 0.82), (c + r * 0.78, c - r * 0.82), (c + r * 0.72, c - r * 0.25)], fill=roof)   # chimenea
        d.rounded_rectangle([c + r * 0.4, c - r * 0.92, c + r * 0.84, c - r * 0.8], radius=int(r * 0.04), fill=roof)
        d.ellipse([c + r * 0.02, c - r * 0.48, c + r * 0.26, c - r * 0.24], fill=K((255, 210, 60)))   # campana
        d.ellipse([c + r * 0.98, c - r * 0.12, c + r * 1.18, c + r * 0.08], fill=K((255, 245, 170)))   # farol
        d.polygon([(c + r * 0.95, c + r * 0.45), (c + r * 1.38, c + r * 0.82), (c + r * 0.95, c + r * 0.82)], fill=trim)   # quitapiedras
        d.rectangle([c - r * 1.35, c + r * 0.4, c + r * 1.0, c + r * 0.52], fill=roof)
        _wheel(d, K, c - r * 0.82, c + r * 0.66, r * 0.34, W)
        for x in (0.1, 0.66):
            _wheel(d, K, c + r * x, c + r * 0.74, r * 0.26, W)
        d.line([(c - r * 0.82, c + r * 0.66), (c + r * 0.66, c + r * 0.74)], fill=trim, width=int(lw * 1.6))
    elif kind == "avion":   # avión de lado mirando a la derecha
        body = C("blue"); wing = K((235, 240, 250)); wd = K((200, 210, 228))
        d.polygon([(c - r * 1.05, c - r * 0.05), (c - r * 1.42, c - r * 0.95), (c - r * 1.12, c - r * 0.95), (c - r * 0.55, c - r * 0.05)], fill=K((240, 70, 70)))   # cola
        d.polygon([(c - r * 0.25, c + r * 0.0), (c + r * 0.25, c + r * 0.0), (c - r * 0.35, c - r * 0.85), (c - r * 0.6, c - r * 0.85)], fill=wd)   # ala de atrás
        d.rounded_rectangle([c - r * 1.4, c - r * 0.3, c + r * 1.05, c + r * 0.3], radius=int(r * 0.3), fill=body)
        d.ellipse([c + r * 0.6, c - r * 0.3, c + r * 1.45, c + r * 0.3], fill=body)   # nariz
        d.rectangle([c - r * 1.38, c + r * 0.05, c + r * 1.2, c + r * 0.13], fill=white)
        d.chord([c + r * 0.95, c - r * 0.25, c + r * 1.35, c + r * 0.12], 180, 330, fill=glass)   # cabina
        for k in range(5):
            x = c - r * 0.85 + k * r * 0.32
            d.ellipse([x - r * 0.08, c - r * 0.2, x + r * 0.08, c - r * 0.04], fill=glass)
        d.polygon([(c - r * 0.35, c + r * 0.12), (c + r * 0.3, c + r * 0.12), (c - r * 0.2, c + r * 0.98), (c - r * 0.55, c + r * 0.98)], fill=wing, outline=wd)   # ala
        d.polygon([(c - r * 1.38, c + r * 0.05), (c - r * 1.0, c + r * 0.05), (c - r * 1.3, c + r * 0.38), (c - r * 1.5, c + r * 0.38)], fill=wing, outline=wd)
    elif kind == "bici":   # bicicleta
        frame = C("cyan"); fw = int(lw * 2.4)
        for x in (-0.82, 0.82):
            d.ellipse([c + r * x - r * 0.55, c + r * 0.15 - r * 0.55, c + r * x + r * 0.55, c + r * 0.15 + r * 0.55], outline=dk, width=int(lw * 2.6))
            for a in range(0, 180, 30):
                ca, sa_ = math.cos(math.radians(a)), math.sin(math.radians(a))
                d.line([(c + r * x - r * 0.5 * ca, c + r * 0.15 - r * 0.5 * sa_), (c + r * x + r * 0.5 * ca, c + r * 0.15 + r * 0.5 * sa_)], fill=K((185, 185, 200)), width=max(1, lw // 2))
            d.ellipse([c + r * x - r * 0.08, c + r * 0.07, c + r * x + r * 0.08, c + r * 0.23], fill=K((150, 150, 165)))
        P_ = {"rear": (c - r * 0.82, c + r * 0.15), "crank": (c - r * 0.05, c + r * 0.22), "seat": (c - r * 0.35, c - r * 0.48),
              "head": (c + r * 0.55, c - r * 0.42), "front": (c + r * 0.82, c + r * 0.15)}
        for a_, b_ in (("rear", "crank"), ("crank", "seat"), ("seat", "rear"), ("seat", "head"), ("crank", "head"), ("head", "front")):
            d.line([P_[a_], P_[b_]], fill=frame, width=fw)
        for p in P_.values():
            d.ellipse([p[0] - fw / 2, p[1] - fw / 2, p[0] + fw / 2, p[1] + fw / 2], fill=frame)
        d.rounded_rectangle([c - r * 0.6, c - r * 0.62, c - r * 0.12, c - r * 0.5], radius=int(r * 0.06), fill=dk)   # asiento
        d.line([(c + r * 0.55, c - r * 0.42), (c + r * 0.5, c - r * 0.68)], fill=K((150, 150, 165)), width=fw)
        d.line([(c + r * 0.38, c - r * 0.72), (c + r * 0.72, c - r * 0.7)], fill=dk, width=int(fw * 1.1))   # manubrio
        d.ellipse([c + r * 0.22, c - r * 0.8, c + r * 0.38, c - r * 0.64], fill=K((255, 210, 60)))   # timbre
        d.ellipse([c - r * 0.17, c + r * 0.1, c + r * 0.07, c + r * 0.34], fill=K((90, 90, 110)))
        d.line([(c - r * 0.05, c + r * 0.22), (c + r * 0.1, c + r * 0.42)], fill=dk, width=fw)
        d.rounded_rectangle([c + r * 0.02, c + r * 0.38, c + r * 0.22, c + r * 0.46], radius=int(r * 0.03), fill=dk)
    elif kind == "helicoptero":   # helicóptero con hélice arriba
        body = C("orange")
        d.rounded_rectangle([c - r * 1.45, c - r * 0.18, c - r * 0.3, c + r * 0.0], radius=int(r * 0.08), fill=body)   # cola
        d.polygon([(c - r * 1.45, c - r * 0.1), (c - r * 1.35, c - r * 0.55), (c - r * 1.18, c - r * 0.55), (c - r * 1.2, c - r * 0.1)], fill=body)
        d.ellipse([c - r * 1.45, c - r * 0.6, c - r * 1.13, c - r * 0.28], outline=K((90, 90, 110)), width=lw)   # hélice de cola
        d.line([(c - r * 1.29, c - r * 0.6), (c - r * 1.29, c - r * 0.28)], fill=K((90, 90, 110)), width=lw)
        d.ellipse([c - r * 0.75, c - r * 0.6, c + r * 0.95, c + r * 0.55], fill=body)   # cuerpo
        d.ellipse([c + r * 0.22, c - r * 0.48, c + r * 0.86, c + r * 0.08], fill=glass)   # ventana
        d.ellipse([c - r * 0.35, c - r * 0.38, c + r * 0.05, c - r * 0.02], fill=glass)
        d.rectangle([c - r * 0.08, c - r * 0.85, c + r * 0.08, c - r * 0.58], fill=K((90, 90, 110)))   # mástil
        d.rounded_rectangle([c - r * 1.35, c - r * 0.92, c + r * 1.35, c - r * 0.82], radius=int(r * 0.05), fill=K((70, 70, 90)))   # hélice
        d.ellipse([c - r * 0.14, c - r * 0.97, c + r * 0.14, c - r * 0.77], fill=K((255, 210, 60)))
        for x in (-0.35, 0.45):   # patines
            d.line([(c + r * x, c + r * 0.45), (c + r * x - r * 0.08, c + r * 0.75)], fill=K((90, 90, 110)), width=int(lw * 1.5))
        d.rounded_rectangle([c - r * 0.75, c + r * 0.72, c + r * 0.85, c + r * 0.82], radius=int(r * 0.05), fill=K((90, 90, 110)))
    elif kind == "buque":   # barco grande con chimenea
        hull = C("blue"); red = K((235, 70, 70))
        for k, (x, y, rr) in enumerate(((0.35, -1.12, 0.13), (0.6, -1.3, 0.17))):
            d.ellipse([c + r * x - r * rr, c + r * y - r * rr, c + r * x + r * rr, c + r * y + r * rr], fill=K((245, 245, 250)))
        d.rounded_rectangle([c - r * 0.85, c - r * 0.35, c + r * 0.75, c + r * 0.2], radius=int(r * 0.06), fill=white)   # cubierta
        d.rounded_rectangle([c - r * 0.55, c - r * 0.65, c + r * 0.35, c - r * 0.3], radius=int(r * 0.06), fill=white)
        d.rounded_rectangle([c + r * 0.12, c - r * 1.0, c + r * 0.42, c - r * 0.6], radius=int(r * 0.04), fill=red)   # chimenea
        d.rectangle([c + r * 0.12, c - r * 1.0, c + r * 0.42, c - r * 0.9], fill=dk)
        for k in range(5):
            x = c - r * 0.7 + k * r * 0.3
            d.ellipse([x - r * 0.07, c - r * 0.2, x + r * 0.07, c - r * 0.06], fill=glass, outline=K((120, 130, 150)), width=max(1, lw // 2))
        for k in range(3):
            x = c - r * 0.42 + k * r * 0.25
            d.rounded_rectangle([x - r * 0.07, c - r * 0.56, x + r * 0.07, c - r * 0.4], radius=int(r * 0.03), fill=glass)
        d.polygon([(c - r * 1.35, c + r * 0.15), (c + r * 1.4, c + r * 0.15), (c + r * 1.05, c + r * 0.85), (c - r * 1.15, c + r * 0.85)], fill=hull)
        d.polygon([(c - r * 1.22, c + r * 0.58), (c + r * 1.17, c + r * 0.58), (c + r * 1.05, c + r * 0.85), (c - r * 1.15, c + r * 0.85)], fill=red)
        d.rectangle([c - r * 1.33, c + r * 0.15, c + r * 1.38, c + r * 0.24], fill=white)
        d.ellipse([c + r * 0.85, c + r * 0.3, c + r * 1.05, c + r * 0.5], outline=white, width=lw)   # ancla (aro)

# ---------- el clima (episodio del tiempo) ----------
WX_SPRITES = ("lluvia", "copo", "muneco", "paraguas", "botas", "bufanda", "gafas", "sombrero", "viento", "gorrolana",
              "arcoiris", "solnube", "solcara", "hoja", "nubegris")
WX_ICON = {"sol": "solcara", "nublado": "solnube", "lluvia": "lluvia", "tormenta": "tormenta", "viento": "viento", "nieve": "copo"}

def _cloud_at(d, cx, cy, r, col):
    for (x, y, rr) in ((-0.55, 0.15, 0.5), (0, -0.2, 0.62), (0.55, 0.12, 0.5), (0.25, 0.3, 0.42), (-0.25, 0.32, 0.42)):
        d.ellipse([cx + r * x - r * rr, cy + r * y - r * rr, cx + r * x + r * rr, cy + r * y + r * rr], fill=col)

def _drop_at(d, x, y, s, col):
    d.polygon([(x, y - s * 2.0), (x + s * 0.92, y - s * 0.35), (x - s * 0.92, y - s * 0.35)], fill=col)
    d.ellipse([x - s, y - s, x + s, y + s], fill=col)
    d.ellipse([x - s * 0.55, y - s * 0.55, x - s * 0.15, y - s * 0.05], fill=(255, 255, 255, 190))

def _sun_at(d, cx, cy, r, K, face=True):
    for i in range(12):
        a = math.radians(i * 30)
        d.polygon([(cx + r * 1.05 * math.cos(a - 0.13), cy + r * 1.05 * math.sin(a - 0.13)), (cx + r * 1.4 * math.cos(a), cy + r * 1.4 * math.sin(a)),
                   (cx + r * 1.05 * math.cos(a + 0.13), cy + r * 1.05 * math.sin(a + 0.13))], fill=K(COL["orange"]))
    d.ellipse([cx - r, cy - r, cx + r, cy + r], fill=K(COL["yellow"]), outline=K((245, 175, 30)), width=max(2, int(r * 0.05)))
    if face:
        _eyes(d, cx, cy - r * 0.12, r, dx=0.32, s=0.15)
        _cheeks(d, cx, cy + r * 0.2, r, dx=0.55)
        d.arc([cx - r * 0.3, cy - r * 0.05, cx + r * 0.3, cy + r * 0.45], 20, 160, fill=COL["dark"], width=max(2, int(r * 0.07)))

def wx_draw(d, kind, c, r, W, C, K):
    lw = max(2, int(W * 0.012)); dk = K(COL["dark"])
    if kind == "solcara":   # sol con carita
        _sun_at(d, c, c, r * 0.85, K)
    elif kind == "solnube":   # sol que se esconde detrás de una nube
        _sun_at(d, c + r * 0.38, c - r * 0.38, r * 0.58, K)
        _cloud_at(d, c - r * 0.12, c + r * 0.35, r * 0.95, K((150, 160, 185)))
        _cloud_at(d, c - r * 0.18, c + r * 0.3, r * 0.9, K((235, 238, 248)))
    elif kind == "nubegris":   # nube gris con carita (para contar)
        _cloud_at(d, c, c + r * 0.08, r * 1.12, K((120, 130, 160)))
        _cloud_at(d, c - r * 0.04, c + r * 0.02, r * 1.06, K((185, 192, 215)))
        _eyes(d, c, c + r * 0.05, r * 0.9, dx=0.3, s=0.14)
        _cheeks(d, c, c + r * 0.3, r * 0.9, dx=0.52)
        d.arc([c - r * 0.2, c + r * 0.12, c + r * 0.2, c + r * 0.42], 20, 160, fill=COL["dark"], width=max(2, int(r * 0.06)))
    elif kind == "lluvia":   # nube con gotas que caen
        _cloud_at(d, c, c - r * 0.38, r * 1.02, K((170, 180, 205)))
        _cloud_at(d, c - r * 0.04, c - r * 0.43, r * 0.98, K((232, 236, 248)))
        for (x, y) in ((-0.62, 0.62), (-0.15, 0.95), (0.35, 0.62), (0.8, 0.95)):
            _drop_at(d, c + r * x, c + r * y, r * 0.13, K((70, 150, 245)))
    elif kind == "copo":   # copo de nieve con carita
        col = K((95, 175, 250)); wl = int(W * 0.04)
        for i in range(6):
            a = math.radians(i * 60 - 90); ca, sa = math.cos(a), math.sin(a)
            d.line([(c, c), (c + r * 1.2 * ca, c + r * 1.2 * sa)], fill=col, width=wl)
            d.ellipse([c + r * 1.2 * ca - wl * 0.7, c + r * 1.2 * sa - wl * 0.7, c + r * 1.2 * ca + wl * 0.7, c + r * 1.2 * sa + wl * 0.7], fill=col)
            for k, ln in ((0.62, 0.34), (0.92, 0.24)):
                bx, by = c + r * k * ca, c + r * k * sa
                for sg in (-1, 1):
                    b2 = a + sg * math.radians(48)
                    d.line([(bx, by), (bx + r * ln * math.cos(b2), by + r * ln * math.sin(b2))], fill=col, width=int(wl * 0.75))
        d.ellipse([c - r * 0.42, c - r * 0.42, c + r * 0.42, c + r * 0.42], fill=K((255, 255, 255)), outline=col, width=lw * 2)
        _eyes(d, c, c - r * 0.07, r * 0.42, dx=0.36, s=0.2)
        d.arc([c - r * 0.14, c - r * 0.02, c + r * 0.14, c + r * 0.22], 20, 160, fill=COL["dark"], width=max(2, int(r * 0.035)))
    elif kind == "muneco":   # muñeco de nieve
        wh = K((252, 253, 255)); ol = K((165, 200, 238))
        for (x, y) in ((-0.55, 0.38), (0.55, 0.38)):
            d.line([(c + r * x * 1.0, c + r * y), (c + r * x * 2.0, c + r * (y - 0.42))], fill=K(COL["brown"]), width=int(W * 0.022))
        d.ellipse([c - r * 0.66, c + r * 0.0, c + r * 0.66, c + r * 1.3], fill=wh, outline=ol, width=lw * 2)
        d.ellipse([c - r * 0.46, c - r * 0.78, c + r * 0.46, c + r * 0.12], fill=wh, outline=ol, width=lw * 2)
        d.rounded_rectangle([c - r * 0.5, c + r * 0.0, c + r * 0.5, c + r * 0.17], radius=int(r * 0.08), fill=K(COL["red"]))
        d.rounded_rectangle([c + r * 0.12, c + r * 0.05, c + r * 0.34, c + r * 0.62], radius=int(r * 0.07), fill=K(COL["red"]))
        for yy in (0.25, 0.45): d.rectangle([c + r * 0.12, c + r * yy, c + r * 0.34, c + r * (yy + 0.06)], fill=K((255, 255, 255)))
        d.rounded_rectangle([c - r * 0.5, c - r * 0.82, c + r * 0.5, c - r * 0.7], radius=int(r * 0.04), fill=K((60, 60, 85)))
        d.rectangle([c - r * 0.3, c - r * 1.3, c + r * 0.3, c - r * 0.76], fill=K((60, 60, 85)))
        d.rectangle([c - r * 0.3, c - r * 0.95, c + r * 0.3, c - r * 0.85], fill=K(COL["red"]))
        for ex in (-0.16, 0.16): d.ellipse([c + r * ex - r * 0.065, c - r * 0.5, c + r * ex + r * 0.065, c - r * 0.37], fill=dk)
        d.polygon([(c - r * 0.02, c - r * 0.33), (c + r * 0.42, c - r * 0.25), (c - r * 0.02, c - r * 0.2)], fill=K(COL["orange"]))
        for k in range(5):
            a = math.radians(30 + k * 30); d.ellipse([c + r * 0.22 * math.cos(a) - r * 0.03, c - r * 0.2 + r * 0.12 * math.sin(a) - r * 0.03,
                                                     c + r * 0.22 * math.cos(a) + r * 0.03, c - r * 0.2 + r * 0.12 * math.sin(a) + r * 0.03], fill=dk)
        for yy in (0.45, 0.72, 0.99): d.ellipse([c - r * 0.07, c + r * yy - r * 0.07, c + r * 0.07, c + r * yy + r * 0.07], fill=dk)
    elif kind == "paraguas":   # paraguas de colores
        R = r * 1.15; y0 = c - r * 0.05
        cols = [COL["red"], COL["yellow"], COL["blue"], COL["green"], COL["orange"], COL["purple"]]
        for k in range(6):
            d.pieslice([c - R, y0 - R, c + R, y0 + R], 180 + k * 30, 180 + (k + 1) * 30, fill=K(cols[k]))
        for k in range(3):
            x = c + (k - 1) * R * 2 / 3
            d.ellipse([x - R / 3, y0 - r * 0.14, x + R / 3, y0 + r * 0.14], fill=(0, 0, 0, 0))
        d.ellipse([c - r * 0.07, y0 - R - r * 0.14, c + r * 0.07, y0 - R + r * 0.02], fill=K((90, 70, 60)))
        d.line([(c, y0 - r * 0.1), (c, c + r * 1.0)], fill=K((90, 70, 60)), width=int(W * 0.03))
        d.arc([c - r * 0.32, c + r * 0.84, c + r * 0.02, c + r * 1.18], 0, 180, fill=K((90, 70, 60)), width=int(W * 0.03))
    elif kind == "botas":   # botas de lluvia
        col = C("yellow"); dark = K((215, 150, 25))
        for x in (c - r * 0.78, c + r * 0.12):
            yo = -r * 0.08 if x < c else 0
            d.rounded_rectangle([x - r * 0.3, c - r * 0.9 + yo, x + r * 0.24, c + r * 0.7 + yo], radius=int(r * 0.12), fill=col, outline=dark, width=lw)
            d.rounded_rectangle([x - r * 0.3, c + r * 0.32 + yo, x + r * 0.66, c + r * 0.86 + yo], radius=int(r * 0.26), fill=col, outline=dark, width=lw)
            d.rectangle([x - r * 0.26, c + r * 0.3 + yo, x + r * 0.2, c + r * 0.5 + yo], fill=col)
            d.rounded_rectangle([x - r * 0.33, c + r * 0.78 + yo, x + r * 0.68, c + r * 0.98 + yo], radius=int(r * 0.08), fill=dark)
            d.rounded_rectangle([x - r * 0.37, c - r * 1.02 + yo, x + r * 0.31, c - r * 0.8 + yo], radius=int(r * 0.08), fill=dark)
            d.line([(x - r * 0.15, c - r * 0.65 + yo), (x - r * 0.15, c + r * 0.1 + yo)], fill=(255, 255, 255, 200), width=int(W * 0.018))
    elif kind == "bufanda":   # bufanda a rayas
        col = C("red"); lt = K((255, 255, 255))
        d.ellipse([c - r * 0.9, c - r * 0.85, c + r * 0.9, c + r * 0.15], outline=col, width=int(r * 0.34))
        d.arc([c - r * 0.75, c - r * 0.7, c + r * 0.75, c + r * 0.0], 20, 160, fill=lt, width=int(r * 0.07))
        for (x0, x1, y0, y1) in ((0.12, 0.48, -0.05, 1.12), (0.45, 0.8, -0.1, 0.98)):
            d.rounded_rectangle([c + r * x0, c + r * y0, c + r * x1, c + r * y1], radius=int(r * 0.06), fill=col)
            for yy in (0.32, 0.6): d.rectangle([c + r * x0, c + r * (y0 + yy), c + r * x1, c + r * (y0 + yy + 0.1)], fill=lt)
            for k in range(4):
                fx = c + r * (x0 + 0.05 + k * (x1 - x0 - 0.1) / 3)
                d.line([(fx, c + r * y1), (fx, c + r * (y1 + 0.18))], fill=col, width=int(W * 0.012))
    elif kind == "gafas":   # gafas de sol
        fr = C("pink"); lens = K((45, 45, 75))
        for sx in (-1, 1):
            x = c + sx * r * 0.58
            d.rounded_rectangle([x - r * 0.52, c - r * 0.42, x + r * 0.52, c + r * 0.42], radius=int(r * 0.3), fill=fr)
            d.rounded_rectangle([x - r * 0.4, c - r * 0.3, x + r * 0.4, c + r * 0.3], radius=int(r * 0.22), fill=lens)
            d.line([(x - r * 0.22, c + r * 0.05), (x + r * 0.0, c - r * 0.18)], fill=(255, 255, 255, 210), width=int(W * 0.02))
            d.line([(x + sx * r * 0.5, c - r * 0.2), (x + sx * r * 0.78, c - r * 0.42)], fill=fr, width=int(W * 0.028))
        d.arc([c - r * 0.18, c - r * 0.3, c + r * 0.18, c + r * 0.05], 200, 340, fill=fr, width=int(W * 0.03))
    elif kind == "sombrero":   # sombrero para el sol
        straw = K((246, 208, 120)); sd = K((214, 168, 82))
        d.ellipse([c - r * 1.3, c - r * 0.3, c + r * 1.3, c + r * 0.42], fill=straw, outline=sd, width=lw)
        d.pieslice([c - r * 0.66, c - r * 0.85, c + r * 0.66, c + r * 0.75], 180, 360, fill=straw, outline=sd, width=lw)
        d.rectangle([c - r * 0.66, c - r * 0.3, c + r * 0.66, c - r * 0.05], fill=C("red"))
        for k in range(5):
            a = math.radians(k * 72); fx, fy = c + r * 0.42 + r * 0.12 * math.cos(a), c - r * 0.2 + r * 0.12 * math.sin(a)
            d.ellipse([fx - r * 0.1, fy - r * 0.1, fx + r * 0.1, fy + r * 0.1], fill=K(COL["pink"]))
        d.ellipse([c + r * 0.36, c - r * 0.26, c + r * 0.48, c - r * 0.14], fill=K(COL["yellow"]))
    elif kind == "viento":   # ráfagas de viento con rulitos
        for (y0, xa, xb, rc) in ((-0.55, -1.2, 0.55, 0.3), (0.05, -1.25, 0.85, 0.36), (0.62, -1.05, 0.25, 0.26)):
            pts = [(c + r * (xa + (xb - xa) * k / 10), c + r * y0) for k in range(11)]
            cx2, cy2 = c + r * xb, c + r * (y0 - rc)
            for k in range(1, 30):
                th = math.radians(90 - k * 9.5); rad = r * rc * (1 - 0.45 * k / 30)
                pts.append((cx2 + rad * math.cos(th), cy2 + rad * math.sin(th)))
            d.line(pts, fill=K((70, 150, 230)), width=int(W * 0.06), joint="curve")
            d.line(pts, fill=K((185, 228, 255)), width=int(W * 0.034), joint="curve")
    elif kind == "gorrolana":   # gorro de lana con pompón
        col = C("blue"); lt = K((255, 255, 255)); dark = tuple(int(v * 0.8) for v in col[:3])
        d.pieslice([c - r * 0.95, c - r * 1.0, c + r * 0.95, c + r * 0.9], 180, 360, fill=col)
        for k in range(-3, 4):
            x = c + k * r * 0.25; top = c - r * 0.05 - math.sqrt(max(0, 1 - (k * 0.25 / 0.95) ** 2)) * r * 0.9
            d.line([(x, top + r * 0.12), (x, c - r * 0.1)], fill=dark, width=int(W * 0.012))
        d.rounded_rectangle([c - r * 1.02, c - r * 0.16, c + r * 1.02, c + r * 0.45], radius=int(r * 0.14), fill=lt)
        for k in range(9):
            x = c - r * 0.85 + k * r * 0.212; d.line([(x, c - r * 0.08), (x, c + r * 0.37)], fill=K((205, 215, 235)), width=int(W * 0.012))
        d.ellipse([c - r * 0.3, c - r * 1.32, c + r * 0.3, c - r * 0.76], fill=lt, outline=K((205, 215, 235)), width=lw)
    elif kind == "arcoiris":   # arcoíris con nubecitas
        cy = c + r * 0.55; R = r * 1.25; bw = r * 0.17
        for k, cn in enumerate(("red", "orange", "yellow", "green", "blue", "purple")):
            Rk = R - k * bw; d.arc([c - Rk, cy - Rk, c + Rk, cy + Rk], 180, 360, fill=K(COL[cn]), width=int(bw) + 2)
        for sx in (-1, 1):
            _cloud_at(d, c + sx * (R - bw * 3), cy + r * 0.1, r * 0.42, K((250, 250, 255)))
    elif kind == "hoja":   # hoja de otoño
        col = C("orange"); dark = tuple(int(v * 0.75) for v in col[:3])
        pts = []
        for k in range(32):
            th = 2 * math.pi * k / 32; pts.append((c + r * 1.1 * math.cos(th), c + r * 0.62 * math.sin(th) * (1 - 0.55 * math.cos(th) ** 2) ** 0.5 * abs(math.sin(th)) ** 0.2))
        d.polygon(pts, fill=col)
        d.line([(c - r * 1.25, c + r * 0.05), (c + r * 1.05, c)], fill=dark, width=int(W * 0.018))
        for k in (-0.5, 0.0, 0.5):
            d.line([(c + r * k, c), (c + r * (k + 0.35), c - r * 0.38)], fill=dark, width=int(W * 0.012))
            d.line([(c + r * k, c), (c + r * (k + 0.35), c + r * 0.38)], fill=dark, width=int(W * 0.012))

SEA_SPRITES = ("pulpo", "ballena", "cangrejo", "medusa", "caballito", "delfin", "concha", "alga")
SEA_COL = {"pulpo": "purple", "ballena": "blue", "cangrejo": "red", "medusa": "pink", "caballito": "orange", "delfin": "cyan",
           "pez": "orange", "estrellamar": "orange", "concha": "pink", "alga": "green"}

def _eye1(d, x, y, ew):
    """Un ojo de perfil (animales vistos de lado)."""
    d.ellipse([x - ew, y - ew * 1.2, x + ew, y + ew * 1.2], fill=(255, 255, 255), outline=COL["dark"], width=max(1, int(ew * 0.18)))
    d.ellipse([x - ew * 0.62, y - ew * 0.55, x + ew * 0.62, y + ew * 0.85], fill=COL["dark"])
    d.ellipse([x - ew * 0.3, y - ew * 0.45, x + ew * 0.08, y - ew * 0.05], fill=(255, 255, 255))

def _lighter(rgb, k=0.45):
    return tuple(int(v + (255 - v) * k) for v in rgb[:3])

def _taper(d, pts, w0, w1, col):
    """Línea gruesa que se va afinando (tentáculos, colas)."""
    n = len(pts) - 1
    for j in range(n):
        w = w0 + (w1 - w0) * j / max(1, n - 1)
        d.line([pts[j], pts[j + 1]], fill=col, width=max(2, int(w)))
        d.ellipse([pts[j][0] - w / 2, pts[j][1] - w / 2, pts[j][0] + w / 2, pts[j][1] + w / 2], fill=col)
    x, y = pts[-1]; w = w1
    d.ellipse([x - w / 2, y - w / 2, x + w / 2, y + w / 2], fill=col)

def sea_draw(d, kind, c, r, W, C, K):
    lw = max(2, int(W * 0.012)); dk = COL["dark"]
    def smile(x, y, w, h=None):
        h = h or w * 0.6
        d.arc([x - w, y - h, x + w, y + h], 20, 160, fill=dk, width=lw)
    if kind == "pulpo":   # pulpo con ocho brazos que se enrulan
        body = C("purple"); lt = K(_lighter(body, 0.5))
        for i in range(8):
            fx = (i - 3.5) / 3.5; x0 = c + fx * r * 0.55; y0 = c + r * 0.05
            pts = []
            for j in range(15):
                s = j / 14
                x = x0 + fx * r * 0.62 * s + math.sin(s * math.pi * 1.7 + i * 1.3) * r * 0.13 * s
                y = y0 + s * r * (1.02 - 0.3 * abs(fx))
                pts.append((x, y))
            _taper(d, pts, r * 0.26, r * 0.09, body)
            for j in (5, 8, 11):
                x, y = pts[j]; rr = r * (0.05 - 0.01 * (j - 5) / 3)
                d.ellipse([x - rr, y - rr, x + rr, y + rr], fill=lt)
        d.ellipse([c - r * 0.8, c - r * 1.15, c + r * 0.8, c + r * 0.38], fill=body)
        d.ellipse([c - r * 0.5, c - r * 1.02, c - r * 0.18, c - r * 0.78], fill=(255, 255, 255, 110))
        for (x, y, rr) in ((0.42, -0.85, 0.07), (0.55, -0.62, 0.05), (-0.6, -0.55, 0.05)):
            d.ellipse([c + r * x - r * rr, c + r * y - r * rr, c + r * x + r * rr, c + r * y + r * rr], fill=lt)
        _eyes(d, c, c - r * 0.42, r, dx=0.3, s=0.17)
        _cheeks(d, c, c - r * 0.12, r, 0.52)
        smile(c, c - r * 0.14, r * 0.2)
    elif kind == "ballena":   # ballena azul de lado, echando agua por arriba
        body = C("blue"); belly = K((205, 228, 255)); lt = K((150, 205, 255))
        d.polygon([(c + r * 0.62, c - r * 0.02), (c + r * 0.72, c + r * 0.5), (c + r * 1.12, c - r * 0.22)], fill=body)
        d.polygon([(c + r * 1.08, c - r * 0.18), (c + r * 0.82, c - r * 0.72), (c + r * 1.1, c - r * 0.48), (c + r * 1.36, c - r * 0.66)], fill=body)
        d.ellipse([c - r * 1.25, c - r * 0.58, c + r * 0.95, c + r * 0.76], fill=body)
        d.chord([c - r * 1.15, c - r * 0.05, c + r * 0.72, c + r * 0.72], 0, 180, fill=belly)
        for k in range(4):
            x = c - r * 0.75 + k * r * 0.33
            d.line([(x, c + r * 0.42), (x + r * 0.12, c + r * 0.66)], fill=lt, width=max(2, int(W * 0.012)))
        d.polygon(_ell_pts(c - r * 0.05, c + r * 0.45, r * 0.3, r * 0.12, 30), fill=K((45, 95, 200)))
        _eye1(d, c - r * 0.72, c - r * 0.08, r * 0.15)
        d.arc([c - r * 1.22, c - r * 0.1, c - r * 0.55, c + r * 0.3], 25, 120, fill=dk, width=lw)
        d.ellipse([c - r * 0.7, c + r * 0.12, c - r * 0.46, c + r * 0.26], fill=(255, 150, 170, 190))
        sp = K((140, 210, 255))
        d.line([(c - r * 0.42, c - r * 0.55), (c - r * 0.42, c - r * 0.98)], fill=sp, width=int(r * 0.12))
        for (x, y, rr) in ((-0.72, -1.08, 0.11), (-0.12, -1.08, 0.11), (-0.42, -1.22, 0.12), (-0.9, -0.9, 0.08), (0.06, -0.9, 0.08)):
            d.ellipse([c + r * x - r * rr, c + r * y - r * rr * 1.25, c + r * x + r * rr, c + r * y + r * rr * 1.25], fill=sp)
    elif kind == "cangrejo":   # cangrejo rojo con pinzas
        body = C("red"); lt = K(_lighter(body, 0.4)); lg = max(3, int(r * 0.09))
        for sx in (-1, 1):
            for k in range(3):
                x0, y0 = c + sx * r * 0.55, c + r * (0.12 + k * 0.12)
                x1, y1 = c + sx * r * (1.0 + 0.05 * k), c + r * (0.3 + k * 0.17)
                d.line([(x0, y0), (x1, y1), (x1 + sx * r * 0.08, y1 + r * 0.28)], fill=body, width=lg, joint="curve")
            d.line([(c + sx * r * 0.55, c - r * 0.05), (c + sx * r * 0.9, c - r * 0.5)], fill=body, width=int(r * 0.13))
            bx, by, cr = c + sx * r * 0.98, c - r * 0.76, r * 0.3
            if sx > 0: d.pieslice([bx - cr, by - cr, bx + cr, by + cr], 325, 275, fill=body)
            else: d.pieslice([bx - cr, by - cr, bx + cr, by + cr], 265, 215, fill=body)
            d.line([(c + sx * r * 0.22, c - r * 0.3), (c + sx * r * 0.3, c - r * 0.62)], fill=body, width=int(r * 0.07))
        d.ellipse([c - r * 0.78, c - r * 0.42, c + r * 0.78, c + r * 0.52], fill=body)
        d.ellipse([c - r * 0.5, c - r * 0.32, c - r * 0.15, c - r * 0.12], fill=(255, 255, 255, 100))
        for sx in (-1, 1):
            x, y, ew = c + sx * r * 0.3, c - r * 0.72, r * 0.16
            d.ellipse([x - ew, y - ew * 1.15, x + ew, y + ew * 1.15], fill=(255, 255, 255), outline=dk, width=max(1, int(ew * 0.18)))
            d.ellipse([x - ew * 0.55, y - ew * 0.45, x + ew * 0.55, y + ew * 0.8], fill=dk)
            d.ellipse([x - ew * 0.3, y - ew * 0.4, x + ew * 0.05, y - ew * 0.05], fill=(255, 255, 255))
        _cheeks(d, c, c + r * 0.08, r, 0.48)
        smile(c, c + r * 0.02, r * 0.22)
        for x in (-0.55, 0.55):
            d.ellipse([c + r * x - r * 0.05, c + r * 0.3 - r * 0.05, c + r * x + r * 0.05, c + r * 0.3 + r * 0.05], fill=lt)
    elif kind == "medusa":   # medusa rosada que flota
        body = C("pink"); lt = K(_lighter(body, 0.5)); tn = K(_lighter(body, 0.25))
        for i in range(6):
            fx = (i - 2.5) / 2.5; x0 = c + fx * r * 0.55
            pts = [(x0 + math.sin(s * math.pi * 2.4 + i) * r * 0.09, c - r * 0.1 + s * r * (1.25 - 0.25 * abs(fx))) for s in [j / 12 for j in range(13)]]
            _taper(d, pts, r * 0.09, r * 0.05, tn if i % 2 else lt)
        d.chord([c - r * 0.92, c - r * 1.0, c + r * 0.92, c + r * 0.7], 180, 360, fill=body)
        for k in range(6):
            x = c - r * 0.77 + k * r * 0.308
            d.ellipse([x - r * 0.16, c - r * 0.3, x + r * 0.16, c - r * 0.02], fill=body)
        d.ellipse([c - r * 0.55, c - r * 0.88, c - r * 0.22, c - r * 0.66], fill=(255, 255, 255, 120))
        for (x, y, rr) in ((0.5, -0.75, 0.07), (0.62, -0.5, 0.05), (0.25, -0.88, 0.04)):
            d.ellipse([c + r * x - r * rr, c + r * y - r * rr, c + r * x + r * rr, c + r * y + r * rr], fill=lt)
        _eyes(d, c, c - r * 0.52, r, dx=0.3, s=0.15)
        _cheeks(d, c, c - r * 0.3, r, 0.52)
        smile(c, c - r * 0.3, r * 0.18)
    elif kind == "caballito":   # caballito de mar con la cola enrulada
        body = C("orange"); lt = K(_lighter(body, 0.45)); fin = K((255, 225, 120))
        d.polygon(_ell_pts(c + r * 0.38, c - r * 0.05, r * 0.26, r * 0.13, 70), fill=fin)
        ctrl = [(0.0, -0.32, 0.34), (0.1, 0.0, 0.31), (0.12, 0.3, 0.26), (0.02, 0.56, 0.2), (-0.14, 0.74, 0.15),
                (-0.32, 0.78, 0.12), (-0.44, 0.66, 0.1), (-0.42, 0.52, 0.08), (-0.32, 0.48, 0.065)]
        for k in range(len(ctrl) - 1):
            (x0, y0, r0), (x1, y1, r1) = ctrl[k], ctrl[k + 1]
            for s in range(8):
                u = s / 8; x, y, rr = x0 + (x1 - x0) * u, y0 + (y1 - y0) * u, r0 + (r1 - r0) * u
                d.ellipse([c + r * (x - rr), c + r * (y - rr), c + r * (x + rr), c + r * (y + rr)], fill=body)
        for k in range(5):   # pancita a rayitas
            y = c + r * (-0.28 + k * 0.17); x = c - r * (0.2 - 0.02 * k)
            d.arc([x - r * 0.12, y - r * 0.06, x + r * 0.12, y + r * 0.06], 200, 340, fill=lt, width=max(2, int(W * 0.012)))
        hx, hy = c - r * 0.05, c - r * 0.72
        for k in range(3):   # corona
            x = hx - r * 0.12 + k * r * 0.14
            d.polygon([(x - r * 0.07, hy - r * 0.24), (x + r * 0.07, hy - r * 0.24), (x + r * 0.02, hy - r * 0.48)], fill=body)
        d.polygon([(hx - r * 0.2, hy - r * 0.08), (hx - r * 0.82, hy + r * 0.02), (hx - r * 0.82, hy + r * 0.24), (hx - r * 0.15, hy + r * 0.24)], fill=body)
        d.ellipse([hx - r * 0.92, hy - r * 0.0, hx - r * 0.72, hy + r * 0.26], fill=body)
        d.ellipse([hx - r * 0.36, hy - r * 0.34, hx + r * 0.36, hy + r * 0.34], fill=body)
        _eye1(d, hx + r * 0.02, hy - r * 0.04, r * 0.13)
        d.ellipse([hx - r * 0.28, hy + r * 0.1, hx - r * 0.08, hy + r * 0.22], fill=(255, 150, 170, 190))
        d.arc([hx - r * 0.86, hy + r * 0.06, hx - r * 0.7, hy + r * 0.22], 300, 60, fill=dk, width=lw)
    elif kind == "delfin":   # delfín que sonríe
        body = C("cyan"); body = K((128, 148, 182)) if body == COL["cyan"] else body; belly = K((215, 236, 255))
        d.polygon([(c + r * 0.78, c - r * 0.1), (c + r * 1.1, c - r * 0.62), (c + r * 1.0, c - r * 0.2), (c + r * 1.34, c - r * 0.05)], fill=body)
        d.polygon([(c - r * 0.05, c - r * 0.36), (c + r * 0.3, c - r * 0.86), (c + r * 0.42, c - r * 0.3)], fill=body)
        d.polygon(_ell_pts(c, c, r * 0.98, r * 0.42, -10), fill=body)
        d.polygon(_ell_pts(c - r * 0.95, c + r * 0.2, r * 0.32, r * 0.13, -4), fill=body)
        d.polygon(_ell_pts(c - r * 0.2, c + r * 0.2, r * 0.72, r * 0.17, -8), fill=belly)
        d.polygon(_ell_pts(c - r * 0.0, c + r * 0.4, r * 0.28, r * 0.1, 35), fill=K((70, 135, 205)))
        _eye1(d, c - r * 0.58, c - r * 0.06, r * 0.13)
        d.arc([c - r * 1.2, c + r * 0.04, c - r * 0.6, c + r * 0.34], 20, 110, fill=dk, width=lw)
        d.ellipse([c - r * 0.6, c + r * 0.08, c - r * 0.38, c + r * 0.2], fill=(255, 150, 170, 190))
        d.ellipse([c - r * 0.2, c - r * 0.42, c + r * 0.0, c - r * 0.34], fill=belly)
    elif kind == "concha":   # concha de mar en abanico
        body = C("pink"); lt = K(_lighter(body, 0.45)); dkc = K(tuple(int(v * 0.8) for v in body[:3]))
        d.pieslice([c - r * 1.0, c - r * 0.9, c + r * 1.0, c + r * 1.1], 180, 360, fill=body)
        d.polygon([(c - r * 0.3, c + r * 0.1), (c + r * 0.3, c + r * 0.1), (c + r * 0.18, c + r * 0.45), (c - r * 0.18, c + r * 0.45)], fill=body)
        for k in range(7):
            a = math.radians(180 + 15 + k * 25)
            d.line([(c, c + r * 0.25), (c + r * 0.92 * math.cos(a), c + r * 0.1 + r * 0.92 * math.sin(a))], fill=dkc, width=max(2, int(W * 0.014)))
        for k in range(8):
            a = math.radians(180 + k * 22.5 + 11)
            x, y = c + r * 0.95 * math.cos(a), c + r * 0.1 + r * 0.95 * math.sin(a)
            d.ellipse([x - r * 0.12, y - r * 0.12, x + r * 0.12, y + r * 0.12], fill=body)
        d.ellipse([c - r * 0.55, c - r * 0.55, c - r * 0.3, c - r * 0.35], fill=(255, 255, 255, 120))
    elif kind == "alga":   # alga verde
        body = C("green")
        for k, (x0, h, ph) in enumerate(((-0.35, 1.9, 0), (0.0, 2.3, 1.2), (0.35, 1.7, 2.1))):
            pts = [(c + r * (x0 + 0.16 * math.sin(s * 5 + ph)), c + r * 1.2 - s * r * h) for s in [j / 14 for j in range(15)]]
            _taper(d, pts, r * 0.22, r * 0.08, K(tuple(int(v * (0.8 + 0.1 * k)) for v in body[:3])))

# ---------- fin animales del mar ----------

# ---------- Navidad (episodio del árbol) ----------
MULTI = {"corazon", "bolita"}   # en "count"/"quiz" cada uno sale de un color distinto
NAV_SPRITES = {"bolita", "baston", "campana", "lazo", "arbolnav", "galletita", "cajab", "cajat", "luces"}
def _darker(rgb, k=0.8): return tuple(int(v * k) for v in rgb[:3])
def _bell_shape(c, r, n=24):
    """Contorno de campana."""
    L_, R_ = [], []
    for j in range(n + 1):
        u = j / n; w = 0.34 + 0.16 * u + 0.42 * u ** 4 if u > 0.18 else 0.40 * math.sin(math.pi / 2 * (u / 0.18)) ** 0.6 if u > 0 else 0.0
        y = c - r * 0.72 + u * r * 1.42
        L_.append((c - r * w, y)); R_.append((c + r * w, y))
    return L_ + R_[::-1]
def bow_draw(d, x, y, s, col):
    """Moño de cinta centrado en (x, y)."""
    dk = _darker(col, 0.78); lt = _lighter(col, 0.25)
    for sx in (-1, 1):   # colitas
        d.polygon([(x, y), (x + sx * s * 0.62, y + s * 0.95), (x + sx * s * 0.36, y + s * 0.82), (x + sx * s * 0.16, y + s * 1.0)], fill=dk)
    for sx in (-1, 1):   # lazadas
        d.polygon([(x, y), (x + sx * s * 0.55, y - s * 0.5), (x + sx * s * 0.95, y - s * 0.3), (x + sx * s * 0.95, y + s * 0.3), (x + sx * s * 0.55, y + s * 0.42)], fill=col)
        d.ellipse([x + sx * s * 0.78 - s * 0.26, y - s * 0.46, x + sx * s * 0.78 + s * 0.26, y + s * 0.42], fill=col)
        d.ellipse([x + sx * s * 0.62 - s * 0.2, y - s * 0.17, x + sx * s * 0.62 + s * 0.2, y + s * 0.17], fill=dk)
    d.ellipse([x - s * 0.25, y - s * 0.25, x + s * 0.25, y + s * 0.25], fill=lt)

TREE_TIERS = ((0.0, 0.34, 0.50), (0.17, 0.62, 0.76), (0.38, 0.94, 1.0))   # (punta, base, medio ancho) en fracción del alto
def tree_body(d, cx, top, h, hw, sc=1.0):
    """Pino: tronco, maceta y tres pisos de ramas con borde ondulado."""
    g = [(48, 150, 84), (40, 134, 74), (33, 118, 66)]
    d.rectangle([cx - hw * 0.14, top + h * 0.9, cx + hw * 0.14, top + h * 1.04], fill=(130, 84, 48))
    d.polygon([(cx - hw * 0.34, top + h * 1.02), (cx + hw * 0.34, top + h * 1.02), (cx + hw * 0.26, top + h * 1.17), (cx - hw * 0.26, top + h * 1.17)], fill=(214, 70, 66))
    d.rounded_rectangle([cx - hw * 0.39, top + h * 0.995, cx + hw * 0.39, top + h * 1.05], radius=int(h * 0.02), fill=(236, 96, 86))
    for k in (2, 1, 0):
        a, b_, w = TREE_TIERS[k]; y0, y1, ww = top + h * a, top + h * b_, hw * w; n = (5, 6, 7)[k]
        if k < 2: d.polygon([(cx, y0 + h * 0.06), (cx + ww * 0.97, y1 + h * 0.035), (cx - ww * 0.97, y1 + h * 0.035)], fill=_darker(g[2], 0.78))
        d.polygon([(cx, y0), (cx + ww, y1), (cx - ww, y1)], fill=g[k])
        rr = ww / n
        for j in range(n):
            x = cx - ww + rr * (2 * j + 1); d.ellipse([x - rr, y1 - rr * 0.75, x + rr, y1 + rr * 0.75], fill=g[k])
        d.polygon([(cx - ww * 0.02, y0 + h * 0.03), (cx - ww * 0.62, y1 - h * 0.05), (cx - ww * 0.44, y1 - h * 0.05)], fill=_lighter(g[k], 0.16))

def nav_draw(d, kind, c, r, W, C, K):
    lw = max(2, int(W * 0.012))
    if kind == "bolita":   # bolita del árbol
        col = C("red")
        d.arc([c - r * 0.16, c - r * 1.28, c + r * 0.16, c - r * 0.94], 150, 390, fill=K((190, 150, 50)), width=max(2, int(W * 0.018)))
        d.ellipse([c - r * 0.98, c - r * 0.82, c + r * 0.98, c + r * 1.14], fill=col)
        d.rounded_rectangle([c - r * 0.25, c - r * 1.02, c + r * 0.25, c - r * 0.72], radius=int(r * 0.07), fill=K((250, 205, 80)))
        for j in range(3):
            x = c - r * 0.16 + j * r * 0.16; d.line([(x, c - r * 0.98), (x, c - r * 0.76)], fill=K((205, 155, 45)), width=lw)
        lt = _lighter(col, 0.55)
        pts = [(c - r * 0.93 + j * r * 0.155, c + r * 0.2 + (r * 0.13 if j % 2 else -r * 0.13)) for j in range(13)]
        d.line(pts, fill=lt, width=max(2, int(W * 0.028)), joint="curve")
        d.ellipse([c - r * 0.62, c - r * 0.5, c - r * 0.28, c - r * 0.12], fill=(255, 255, 255, 185))
    elif kind == "baston":   # bastón de caramelo a rayas
        a = C("red"); th = r * 0.42; pts = []
        for j in range(40): pts.append((c + r * 0.42, c + r * 1.2 - j / 39 * r * 1.55))
        for j in range(1, 61):
            an = math.radians(-j * 3.3); pts.append((c + r * 0.42 - r * 0.46 + r * 0.46 * math.cos(an), c - r * 0.35 + r * 0.46 * math.sin(an)))
        def band(w, colf):
            tot = 0.0
            for j, (x, y) in enumerate(pts):
                if j: tot += math.hypot(x - pts[j - 1][0], y - pts[j - 1][1])
                d.ellipse([x - w / 2, y - w / 2, x + w / 2, y + w / 2], fill=colf(tot))
        band(th * 1.16, lambda q: _darker(a, 0.72)); band(th, lambda q: a if int(q / (r * 0.27)) % 2 == 0 else (255, 255, 255))
    elif kind == "campana":   # campana dorada con moño
        g = C("yellow")
        d.ellipse([c - r * 0.2, c + r * 0.6, c + r * 0.2, c + r * 1.0], fill=K((196, 138, 34)))
        d.polygon(_bell_shape(c, r), fill=g)
        d.rounded_rectangle([c - r * 0.98, c + r * 0.56, c + r * 0.98, c + r * 0.8], radius=int(r * 0.12), fill=_lighter(g, 0.3))
        d.polygon([(c - r * 0.28, c - r * 0.35), (c - r * 0.12, c - r * 0.35), (c - r * 0.22, c + r * 0.4), (c - r * 0.42, c + r * 0.4)], fill=(255, 255, 255, 130))
        bow_draw(d, c, c - r * 0.72, r * 0.5, K((232, 62, 72)))
    elif kind == "lazo":
        bow_draw(d, c, c - r * 0.1, r * 1.1, C("red"))
    elif kind == "galletita":   # galletita de estrella con glaseado
        d.polygon(star_pts(c, c + r * 0.06, r * 1.22, r * 0.68), fill=K((205, 142, 72)))
        d.line(star_pts(c, c + r * 0.06, r * 1.22, r * 0.68) + [star_pts(c, c + r * 0.06, r * 1.22, r * 0.68)[0]], fill=K((205, 142, 72)), width=int(r * 0.22), joint="curve")
        d.polygon(star_pts(c, c + r * 0.06, r * 0.98, r * 0.54), fill=(255, 250, 240))
        for (x, y, cn) in ((0, -0.5, "red"), (0.45, -0.1, "green"), (-0.45, -0.1, "blue"), (0.28, 0.48, "orange"), (-0.28, 0.48, "pink"), (0, 0.08, "yellow")):
            d.ellipse([c + r * x - r * 0.09, c + r * y - r * 0.09, c + r * x + r * 0.09, c + r * y + r * 0.09], fill=K(COL[cn]))
    elif kind == "cajab":   # regalo: caja sin tapa
        col = C("red"); rb = K((255, 225, 110)) if col != COL["yellow"] else K((232, 62, 72))
        d.rounded_rectangle([c - r * 1.0, c - r * 0.8, c + r * 1.0, c + r * 0.95], radius=int(r * 0.08), fill=col)
        for j in range(3):
            for i in range(4):
                x, y = c - r * 0.75 + i * r * 0.5 + (j % 2) * r * 0.05, c - r * 0.45 + j * r * 0.5
                d.ellipse([x - r * 0.07, y - r * 0.07, x + r * 0.07, y + r * 0.07], fill=_lighter(col, 0.35))
        d.rectangle([c - r * 0.17, c - r * 0.8, c + r * 0.17, c + r * 0.95], fill=rb)
    elif kind == "cajat":   # regalo: tapa con moño
        col = C("red"); rb = K((255, 225, 110)) if col != COL["yellow"] else K((232, 62, 72))
        d.rounded_rectangle([c - r * 1.12, c + r * 0.1, c + r * 1.12, c + r * 0.52], radius=int(r * 0.08), fill=_darker(col, 0.86))
        d.rectangle([c - r * 0.17, c + r * 0.1, c + r * 0.17, c + r * 0.52], fill=rb)
        bow_draw(d, c, c - r * 0.12, r * 0.62, rb)
    elif kind == "arbolnav":   # arbolito ya decorado (carteles y miniatura)
        tp, h, hw = c - r * 0.98, r * 1.95, r * 0.98
        tree_body(d, c, tp, h, hw)
        for (x, y, cn) in ((-0.12, 0.27, "red"), (0.16, 0.36, "yellow"), (-0.3, 0.53, "cyan"), (0.06, 0.52, "pink"), (0.36, 0.6, "orange"), (-0.56, 0.84, "purple"), (-0.16, 0.76, "yellow"), (0.22, 0.8, "red"), (0.62, 0.86, "cyan")):
            x, y, q = c + hw * x, tp + h * y, r * 0.11; d.ellipse([x - q, y - q, x + q, y + q], fill=K(COL[cn])); d.ellipse([x - q * 0.6, y - q * 0.6, x - q * 0.1, y - q * 0.1], fill=(255, 255, 255, 200))
        d.polygon(star_pts(c, tp - r * 0.02, r * 0.36, r * 0.16), fill=K((255, 215, 60)))
    elif kind == "luces":   # guirnalda de lucecitas
        pts = [(c - r * 1.2 + j * r * 0.12, c - r * 0.25 + r * 0.42 * math.sin(j / 20 * math.pi)) for j in range(21)]
        d.line(pts, fill=K((40, 110, 70)), width=max(3, int(W * 0.018)), joint="curve")
        for j, cn in enumerate(("red", "yellow", "cyan", "pink", "orange")):
            x, y = pts[2 + j * 4]; d.ellipse([x - r * 0.22, y + r * 0.1, x + r * 0.22, y + r * 0.66], fill=K(COL[cn])); d.rectangle([x - r * 0.1, y - r * 0.02, x + r * 0.1, y + r * 0.17], fill=K((40, 110, 70)))
            d.ellipse([x - r * 0.12, y + r * 0.2, x - r * 0.02, y + r * 0.4], fill=(255, 255, 255, 200))

_navbg = {}
def sala_static(W, H):
    """Sala de casa por la noche: pared, ventana con estrellas, piso de madera y alfombra."""
    if (W, H) in _navbg: return _navbg[(W, H)]
    S = 2; im = Image.new("RGBA", (W * S, H * S), (250, 214, 170, 255)); d = ImageDraw.Draw(im)
    fy = H * S * (0.735 if W > H else 0.79); u = S * (1.0 if W > H else 0.9)
    for k, x in enumerate(range(0, W * S, int(60 * S))):
        if k % 2 == 0: d.rectangle([x, 0, x + 60 * S, fy], fill=(252, 222, 182, 255))
    d.rectangle([0, fy - 26 * S, W * S, fy], fill=(255, 246, 230, 255))
    for j in range(8):   # tablas del piso
        y = fy + (H * S - fy) * j / 8; d.rectangle([0, y, W * S, y + (H * S - fy) / 8], fill=((196, 136, 84, 255), (186, 126, 76, 255))[j % 2])
        for x in range(0, W * S, int(420 * S)): d.line([(x + (j % 2) * 210 * S, y), (x + (j % 2) * 210 * S, y + (H * S - fy) / 8)], fill=(168, 112, 66, 255), width=3 * S)
    rx = W * S * (0.53 if W > H else 0.5); ry = fy + (H * S - fy) * 0.5   # alfombra
    for q, col in ((1.0, (206, 62, 70)), (0.86, (255, 236, 205)), (0.78, (222, 84, 84))):
        d.ellipse([rx - 560 * u * q, ry - 100 * u * q, rx + 560 * u * q, ry + 100 * u * q], fill=col + (255,))
    wx, wy, ww, wh = 110 * u, 210 * u, 310 * u, 340 * u   # ventana
    if W < H: wx, wy = 60 * u, 620 * u
    d.rounded_rectangle([wx - 18 * u, wy - 18 * u, wx + ww + 18 * u, wy + wh + 18 * u], radius=int(16 * u), fill=(255, 250, 240, 255))
    for j in range(int(wh)): 
        f = j / wh; d.line([(wx, wy + j), (wx + ww, wy + j)], fill=(int(30 + 40 * f), int(40 + 50 * f), int(105 + 60 * f), 255))
    rnd = random.Random(3)
    for _ in range(26):
        x, y, q = wx + rnd.uniform(12, ww / u - 12) * u, wy + rnd.uniform(10, wh / u - 60) * u, rnd.uniform(2, 5) * u; d.polygon(star_pts(x, y, q * 1.6, q * 0.6, n=4), fill=(255, 244, 190, 255))
    d.ellipse([wx + 200 * u, wy + 40 * u, wx + 270 * u, wy + 110 * u], fill=(255, 246, 205, 255))
    d.ellipse([wx - 60 * u, wy + wh - 55 * u, wx + ww * 0.75, wy + wh + 130 * u], fill=(38, 84, 84, 255)); d.rectangle([wx - 60 * u, wy + wh + 18 * u, wx + ww + 60 * u, wy + wh + 140 * u], fill=(252, 220, 180, 255))
    d.rectangle([wx - 70 * u, wy + wh - 60 * u, wx - 18 * u, wy + wh + 30 * u], fill=(252, 222, 182, 255))
    d.rectangle([wx + ww / 2 - 6 * u, wy, wx + ww / 2 + 6 * u, wy + wh], fill=(255, 250, 240, 255)); d.rectangle([wx, wy + wh / 2 - 6 * u, wx + ww, wy + wh / 2 + 6 * u], fill=(255, 250, 240, 255))
    d.rounded_rectangle([wx - 34 * u, wy + wh + 4 * u, wx + ww + 34 * u, wy + wh + 34 * u], radius=int(10 * u), fill=(255, 250, 240, 255))
    for sx, x0 in ((1, wx - 34 * u), (-1, wx + ww + 34 * u)):   # cortinas
        d.polygon([(x0, wy - 30 * u), (x0 + sx * 110 * u, wy - 30 * u), (x0 + sx * 46 * u, wy + 190 * u), (x0 + sx * 60 * u, wy + wh + 2 * u), (x0, wy + wh + 2 * u)], fill=(214, 72, 78, 255))
    d.rounded_rectangle([wx - 54 * u, wy - 44 * u, wx + ww + 54 * u, wy - 24 * u], radius=int(10 * u), fill=(160, 100, 60, 255))
    if W > H:   # cuadro con un corazón
        x0, y0 = 1585 * S, 170 * S
        d.rounded_rectangle([x0, y0, x0 + 210 * S, y0 + 170 * S], radius=10 * S, fill=(160, 100, 60, 255)); d.rectangle([x0 + 16 * S, y0 + 16 * S, x0 + 194 * S, y0 + 154 * S], fill=(255, 250, 238, 255))
        heart(d, x0 + 105 * S, y0 + 84 * S, 44 * S, (240, 90, 100, 255))
    _navbg[(W, H)] = im.resize((W, H), Image.LANCZOS).convert("RGBA")
    return _navbg[(W, H)]

def bulbs_row(im, L, t, y0, sag, n, on=1.0, k_=1.0):
    """Guirnalda con lucecitas que titilan, de lado a lado de la pantalla."""
    d = ImageDraw.Draw(im); W = L.W; m = max(3, n // 5)
    f = lambda x: y0 + sag * math.sin(((x / W * m) % 1) * math.pi)
    d.line([(x, f(x)) for x in range(0, W + 20, 12)], fill=(36, 120, 70), width=9)
    gl = Image.new("RGBA", (W, int(y0 + sag + 110)), (0, 0, 0, 0)); gd = ImageDraw.Draw(gl)
    for j in range(n):
        x = (j + 0.5) * W / n; y = f(x) + 6; col = RAINBOW[(j * 3) % 8]; a = 0.5 + 0.5 * math.sin(t * 3 + j * 2.1)
        gd.ellipse([x - 34, y - 14, x + 34, y + 54], fill=col + (int(70 * a),))
        gd.ellipse([x - 13, y, x + 13, y + 36], fill=_lighter(col, 0.35 * a) + (255,)); gd.rectangle([x - 7, y - 6, x + 7, y + 5], fill=(36, 100, 60, 255))
    im.alpha_composite(gl)

def nav_bg(im, scen, L, t, b):
    """Fondos: sala (casa) y noche (afuera, con estrellas)."""
    if b["bg"] == "sala":
        im = sala_static(L.W, L.H).copy(); bulbs_row(im, L, t, 8, 26, 20 if not L.v else 12); return im
    im = scen.frame(t, 1.0); im.alpha_composite(Image.new("RGBA", im.size, (14, 16, 70, 70))); d = ImageDraw.Draw(im); rnd = random.Random(8)
    for j in range(70):
        x, y = rnd.uniform(0, L.W), rnd.uniform(0, L.H * 0.6); q = rnd.uniform(4, 11) * (0.65 + 0.35 * math.sin(t * 2.4 + j)); d.polygon(star_pts(x, y, q * 1.5, q * 0.5, n=4), fill=(255, 246, 190))
    bulbs_row(im, L, t, 8, 30, 20 if not L.v else 12)
    return im

# posiciones de los adornos en el árbol: (dx, y) respecto de TREE_C
TREE_X, TREE_TOP, TREE_H, TREE_HW = 1010, 268, 440, 290
def _ts(u, y): return (TREE_X + u, y)
TREE_SLOTS = {"bolitas": [(-38, 398), (112, 538), (-64, 520), (-172, 668), (64, 660)], "campanas": [(46, 428), (-132, 552), (172, 672)],
              "bastones": [(22, 530), (-56, 664)], "coco": [(6, 602)]}
TREE_ITEM = {"bolitas": ("bolita", 88), "campanas": ("campana", 96), "bastones": ("baston", 96), "coco": ("bolita", 88)}
TREE_COLS = ["red", "yellow", "cyan", "pink", "purple"]
TREE_LIGHTS = []
for (ya, wa, n_) in ((362, 74, 5), (462, 150, 8), (592, 212, 10), (706, 250, 11)):
    for j_ in range(n_):
        v_ = -1 + 2 * j_ / (n_ - 1); TREE_LIGHTS.append((v_ * wa, ya + 26 * (1 - v_ * v_) - 12, len(TREE_LIGHTS)))
_treec = {}
def tree_img():
    if "t" not in _treec:
        S = 3; W_, H_ = 700, 640; im = Image.new("RGBA", (W_ * S, H_ * S), (0, 0, 0, 0)); tree_body(ImageDraw.Draw(im), W_ * S / 2, 40 * S, TREE_H * S, TREE_HW * S)
        _treec["t"] = im.resize((W_, H_), Image.LANCZOS)
    return _treec["t"]
def draw_tree(im, L, t, have, new, pops, lights_on, star_t, dx=0, dy=0):
    """Árbol con los grupos ya puestos (have), el grupo nuevo (new: cada pop vuela a su lugar), luces y estrella."""
    ox, oy = TREE_X + dx, dy
    if lights_on is not None:   # resplandor detrás del árbol
        a = clamp((t - lights_on) / 0.8); gl = Image.new("RGBA", (L.W, L.H), (0, 0, 0, 0)); gd = ImageDraw.Draw(gl)
        for q in range(6): rr = 200 + q * 48 + 8 * math.sin(t * 2); gd.ellipse([ox - rr, 500 + oy - rr * 0.95, ox + rr, 500 + oy + rr * 0.95], fill=(255, 240, 160, int(20 * a)))
        im.alpha_composite(gl)
    tr = tree_img(); im.alpha_composite(tr, (int(ox - tr.width / 2), int(TREE_TOP - 40 + oy)))
    d = ImageDraw.Draw(im)
    if "luces" in have or new == "luces":
        for j, (x, y, i) in enumerate(TREE_LIGHTS):
            x, y = ox + x, y + oy; col = RAINBOW[(i * 3) % 8]
            if lights_on is None: d.ellipse([x - 8, y - 9, x + 8, y + 11], fill=(150, 160, 160), outline=(90, 100, 100), width=2)
            else:
                a = 0.5 + 0.5 * math.sin(t * 4 + i * 1.9); q = 9 + 4 * a
                d.ellipse([x - q - 4, y - q - 4, x + q + 4, y + q + 4], fill=_lighter(col, 0.15)); d.ellipse([x - q, y - q, x + q, y + q], fill=_lighter(col, 0.45 + 0.45 * a))
    for g, slots in TREE_SLOTS.items():
        sk, sz = TREE_ITEM[g]
        for i, (x, y) in enumerate(slots, 1):
            col = COL[TREE_COLS[i - 1]] if g == "bolitas" else COL["blue"] if g == "coco" else None; tx, ty = ox + x, y + oy
            if g in have: paste_c(im, sprite(sk, sz, col), tx, ty, 1.0, math.sin(t * 2 + i + x) * 4)
            elif g == new and i in pops and t >= pops[i]:
                p = ease((t - pops[i]) / 0.8); sx, sy = 1500, 420
                paste_c(im, sprite(sk, sz, col), sx + (tx - sx) * p, sy + (ty - sy) * p - math.sin(math.pi * p) * 150, 1 + 0.9 * (1 - p) + 0.12 * math.sin(clamp((t - pops[i] - 0.8) / 0.3) * math.pi), math.sin(t * 2 + i + x) * 4)
    if "estrella" in have or star_t is not None:
        p = 1.0 if star_t is None else ease((t - star_t) / 1.6); tx, ty = ox, TREE_TOP - 8 + oy; sx, sy = 1560, 430
        x, y = sx + (tx - sx) * p, sy + (ty - sy) * p - math.sin(math.pi * p) * 120
        if p >= 1:
            for j in range(8):
                a = math.radians(j * 45 + t * 25); r1, r2 = 66, 88 + 10 * math.sin(t * 5 + j); d.line([(x + r1 * math.cos(a), y + r1 * math.sin(a)), (x + r2 * math.cos(a), y + r2 * math.sin(a))], fill=(255, 236, 120), width=7)
        paste_c(im, sprite("estrella", 150, COL["yellow"]), x, y, 1 + 0.5 * (1 - p), math.sin(t * 2) * 5 + (1 - p) * 360)
# ---------- fin Navidad ----------

# ---------- instrumentos musicales ----------
import instr as INS
INSTR_SPRITES = ("tambornp", "tamborc", "palillo", "maracas", "maraca", "guitarra", "piano", "trompeta", "flauta", "xilofono", "xilofonosp", "mazo", "triangulom", "nota", "mano")
INSTR_COL = {"tambor": "blue", "maracas": "red", "guitarra": "orange", "piano": "purple", "trompeta": "yellow", "flauta": "green", "xilofono": "pink", "triangulom": "cyan"}
XB = [(-1.17 + k * 0.334, 0.98 - k * 0.062) for k in range(8)]   # barras del xilófono: (x, medio alto)
XCOL = ("red", "orange", "yellow", "green", "cyan", "blue", "purple", "pink")
PKX = [-1.08 + k * 0.27 for k in range(9)]   # bordes de las teclas blancas del piano
PKY = (0.12, 0.86)
def _maraca(d, K, fx, fy, r, ang, col):
    """Maraca con el mango hacia abajo, girada ang grados alrededor de (fx, fy) = centro de la cabeza."""
    a = math.radians(ang); ca, sa = math.cos(a), math.sin(a)
    def R(x, y): return (fx + r * (x * ca - y * sa), fy + r * (x * sa + y * ca))
    dcol = _darker(col, 0.78)
    d.line([R(0, 0.5), R(0, 1.66)], fill=K((170, 110, 60)), width=int(r * 0.2))
    x, y = R(0, 1.66); d.ellipse([x - r * 0.15, y - r * 0.15, x + r * 0.15, y + r * 0.15], fill=K((140, 88, 46)))
    d.polygon([R(0.62 * math.cos(k * math.pi / 24), 0.78 * math.sin(k * math.pi / 24)) for k in range(48)], fill=col, outline=dcol)
    d.polygon([R(-0.6, 0.12), R(0.6, 0.12), R(0.5, 0.42), R(-0.5, 0.42)], fill=K((255, 255, 255)))
    zz = [R(-0.55 + k * 0.1375, 0.18 if k % 2 else 0.36) for k in range(9)]
    d.line(zz, fill=K((60, 120, 240)), width=int(r * 0.07), joint="curve")
    for sx in (-1, 1):
        x, y = R(sx * 0.24, -0.16); e = r * 0.13
        d.ellipse([x - e, y - e * 1.2, x + e, y + e * 1.2], fill=(255, 255, 255)); d.ellipse([x - e * .6, y - e * .5, x + e * .6, y + e * .8], fill=COL["dark"])
    d.line([R(-0.1, 0.0), R(0, 0.05), R(0.1, 0.0)], fill=COL["dark"], width=max(2, int(r * 0.04)), joint="curve")
    d.line([R(-0.38, -0.42), R(-0.2, -0.6)], fill=(255, 255, 255, 190), width=int(r * 0.08))
def instr_sprite_draw(im, d, kind, c, r, W, C, K):
    lw = max(2, int(W * 0.012)); dk = COL["dark"]
    if kind in ("tambornp", "tamborc"):   # tambor con carita (np: sin palillos, se animan aparte)
        col = C("blue"); top = K((250, 244, 226)); ye = K((255, 211, 51))
        d.rectangle([c - r * 1.05, c - r * 0.3, c + r * 1.05, c + r * 0.85], fill=col); d.ellipse([c - r * 1.05, c + r * 0.5, c + r * 1.05, c + r * 1.2], fill=col)
        d.arc([c - r * 1.05, c + r * 0.42, c + r * 1.05, c + r * 1.12], 0, 180, fill=ye, width=int(r * 0.13))
        def eb(x): return 0.32 * math.sqrt(max(0, 1 - (x / 1.05) ** 2))   # curva del borde
        for k in range(6):
            xs = [-0.99 + k * 0.33 + q * 0.165 for q in range(3)]
            d.line([(c + r * xs[0], c + r * (-0.25 + eb(xs[0]))), (c + r * xs[1], c + r * (0.68 + eb(xs[1]))), (c + r * xs[2], c + r * (-0.25 + eb(xs[2])))], fill=K((255, 255, 255)), width=lw * 2)
        d.ellipse([c - r * 1.05, c - r * 0.68, c + r * 1.05, c + r * 0.08], fill=ye)
        d.ellipse([c - r * 0.95, c - r * 0.65, c + r * 0.95, c - r * 0.02], fill=top)
        _eyes(d, c, c + r * 0.36, r * 0.95, dx=0.3, s=0.15); d.arc([c - r * 0.18, c + r * 0.42, c + r * 0.18, c + r * 0.7], 15, 165, fill=dk, width=lw)
        if kind == "tamborc":
            for sx in (-1, 1):
                d.line([(c + sx * r * .28, c - r * .4), (c + sx * r * 1.2, c - r * 1.22)], fill=K((170, 110, 60)), width=int(r * .1)); d.ellipse([c + sx * r * .28 - r * .14, c - r * .53, c + sx * r * .28 + r * .14, c - r * .25], fill=K((240, 70, 70)))
    elif kind == "palillo":   # palillo vertical con la bolita abajo
        d.line([(c, c - r * 1.1), (c, c + r * 0.9)], fill=K((170, 110, 60)), width=int(W * 0.06))
        d.ellipse([c - r * 0.28, c + r * 0.62, c + r * 0.28, c + r * 1.18], fill=K((240, 70, 70)))
    elif kind == "mazo":   # baqueta del xilófono, bolita abajo
        d.line([(c, c - r * 1.2), (c, c + r * 0.9)], fill=K((170, 110, 60)), width=int(W * 0.05))
        d.ellipse([c - r * 0.3, c + r * 0.6, c + r * 0.3, c + r * 1.2], fill=K((70, 70, 95))); d.ellipse([c - r * 0.16, c + r * 0.7, c, c + r * 0.86], fill=(255, 255, 255, 160))
    elif kind == "maraca": _maraca(d, K, c, c - r * 0.5, r * 1.0, 0, C("red"))
    elif kind == "maracas":
        _maraca(d, K, c + r * 0.62, c - r * 0.5, r * 0.9, 24, K(COL["green"]) if C("red") == COL["red"] else C("red")); _maraca(d, K, c - r * 0.62, c - r * 0.5, r * 0.9, -24, C("red"))
    elif kind == "guitarra":
        tmp = Image.new("RGBA", im.size, (0, 0, 0, 0)); e = ImageDraw.Draw(tmp); wood = C("orange"); dw = _darker(wood, 0.78); y0 = c + r * 0.55
        e.rounded_rectangle([c - r * 0.13, c - r * 1.15, c + r * 0.13, c + r * 0.3], radius=int(r * 0.04), fill=K((130, 80, 45)))
        e.rounded_rectangle([c - r * 0.2, c - r * 1.5, c + r * 0.2, c - r * 1.08], radius=int(r * 0.07), fill=K((105, 62, 35)))
        for sx in (-1, 1):
            for k in range(3): x, y = c + sx * r * 0.25, c - r * (1.42 - k * 0.13); e.ellipse([x - r * .06, y - r * .05, x + r * .06, y + r * .05], fill=K((250, 244, 226)))
        for k in range(6): yy = c - r * (1.0 - k * 0.17); e.line([(c - r * .13, yy), (c + r * .13, yy)], fill=K((220, 200, 160)), width=lw)
        for g, col in ((0.06, dw), (0.0, wood)):
            e.ellipse([c - r * (0.56 + g), y0 - r * (0.78 + g), c + r * (0.56 + g), y0 + r * (0.12 + g)], fill=col)
            e.ellipse([c - r * (0.78 + g), y0 - r * (0.22 + g), c + r * (0.78 + g), y0 + r * (0.92 + g)], fill=col)
        e.ellipse([c - r * .27, y0 - r * .47, c + r * .27, y0 + r * .07], fill=K((250, 225, 150))); e.ellipse([c - r * .2, y0 - r * .4, c + r * .2, y0], fill=K((90, 52, 30)))
        e.rounded_rectangle([c - r * .28, y0 + r * .42, c + r * .28, y0 + r * .53], radius=int(r * .04), fill=K((105, 62, 35)))
        for k in range(6): x = c + r * (-0.1 + k * 0.04); e.line([(x, c - r * 1.1), (x, y0 + r * .45)], fill=K((255, 252, 240)), width=max(1, int(lw * 0.55)))
        for sx in (-1, 1):
            x, y, q = c + sx * r * 0.44, y0 + r * 0.26, r * 0.14
            e.ellipse([x - q, y - q * 1.2, x + q, y + q * 1.2], fill=(255, 255, 255), outline=dk, width=max(1, int(q * .18))); e.ellipse([x - q * .6, y - q * .5, x + q * .6, y + q * .85], fill=dk); e.ellipse([x - q * .3, y - q * .45, x + q * .08, y - q * .05], fill=(255, 255, 255))
        e.arc([c - r * .25, y0 + r * .46, c + r * .25, y0 + r * .8], 15, 165, fill=dk, width=lw)
        im.alpha_composite(tmp.rotate(-28, resample=Image.BICUBIC, center=(c, c)))
    elif kind == "piano":
        col = C("purple"); dc = _darker(col, 0.8)
        for sx in (-1, 1): d.rounded_rectangle([c + sx * r * 1.0 - r * .11, c + r * .8, c + sx * r * 1.0 + r * .11, c + r * 1.25], radius=int(r * .05), fill=dc)
        d.rounded_rectangle([c - r * 1.25, c - r * .98, c + r * 1.25, c + r * 1.02], radius=int(r * .16), fill=col, outline=dc, width=lw * 2)
        d.rounded_rectangle([c - r * 1.34, c - r * 1.08, c + r * 1.34, c - r * .86], radius=int(r * .1), fill=dc)
        d.rounded_rectangle([c - r * 1.16, c + r * .04, c + r * 1.16, c + r * .94], radius=int(r * .05), fill=K((60, 50, 85)))
        for k in range(8): d.rounded_rectangle([c + r * PKX[k] + lw * .4, c + r * PKY[0], c + r * PKX[k + 1] - lw * .4, c + r * PKY[1]], radius=int(r * .035), fill=K((255, 255, 250)))
        for k in (0, 1, 3, 4, 5): x = c + r * PKX[k + 1]; d.rounded_rectangle([x - r * .075, c + r * PKY[0], x + r * .075, c + r * .55], radius=int(r * .025), fill=dk)
        _eyes(d, c, c - r * .52, r, dx=0.34, s=0.17); _cheeks(d, c, c - r * .3, r, 0.62); d.arc([c - r * .2, c - r * .5, c + r * .2, c - r * .18], 15, 165, fill=dk, width=lw)
    elif kind == "trompeta":
        g = C("yellow") if C("yellow") != COL["yellow"] else K((255, 196, 40)); dg = _darker(g, 0.8); hi = _lighter(g, 0.5); y = c - r * .12; tw = int(r * .2)
        tmp = Image.new("RGBA", im.size, (0, 0, 0, 0)); e = ImageDraw.Draw(tmp)
        for w_, col in ((tw + lw * 2, dg), (tw, g)):   # vuelta del tubo
            o_ = (w_ - tw) / 2; e.rounded_rectangle([c - r * .72 - o_, y - tw / 2 - o_, c + r * .42 + o_, y + r * .62 + o_], radius=int(r * .3 + o_), outline=col, width=w_)
        e.rectangle([c - r * 1.2, y - tw / 2 - lw, c + r * .7, y + tw / 2 + lw], fill=dg); e.rectangle([c - r * 1.2, y - tw / 2, c + r * .7, y + tw / 2], fill=g)
        e.polygon([(c - r * 1.2, y - r * .07), (c - r * 1.2, y + r * .07), (c - r * 1.38, y + r * .16), (c - r * 1.38, y - r * .16)], fill=dg)
        up = []; dn = []
        for k in range(21): u = k / 20; h = tw / 2 + r * .5 * u ** 2.6; up.append((c + r * (.55 + .72 * u), y - h)); dn.append((c + r * (.55 + .72 * u), y + h))
        e.polygon(up + dn[::-1], fill=g); e.line(up, fill=dg, width=lw); e.line(dn, fill=dg, width=lw)
        e.ellipse([c + r * 1.12, y - r * .62, c + r * 1.4, y + r * .62], fill=dg); e.ellipse([c + r * 1.17, y - r * .55, c + r * 1.37, y + r * .55], fill=K((190, 120, 30)))
        for k, cn in enumerate(("red", "green", "blue")):   # pistones
            x = c + r * (-.46 + k * .3); e.rounded_rectangle([x - r * .11, y - r * .2, x + r * .11, y + r * .6], radius=int(r * .05), fill=hi, outline=dg, width=lw)
            e.rectangle([x - r * .035, y - r * .42, x + r * .035, y - r * .2], fill=dg); e.ellipse([x - r * .13, y - r * .54, x + r * .13, y - r * .36], fill=K(COL[cn]))
        e.line([(c - r * 1.1, y - tw * .2), (c - r * .65, y - tw * .2)], fill=(255, 255, 255, 190), width=lw)
        im.alpha_composite(tmp.rotate(10, resample=Image.BICUBIC, center=(c, c)))
    elif kind == "flauta":   # flauta dulce
        tmp = Image.new("RGBA", im.size, (0, 0, 0, 0)); e = ImageDraw.Draw(tmp); col = C("green"); dc = _darker(col, 0.75); wh = K((255, 250, 232))
        e.polygon([(c - r * .1, c - r * 1.62), (c + r * .12, c - r * 1.62), (c + r * .2, c - r * 1.05), (c - r * .2, c - r * 1.05)], fill=wh)
        e.rounded_rectangle([c - r * .22, c - r * 1.15, c + r * .22, c + r * 1.25], radius=int(r * .1), fill=col, outline=dc, width=lw)
        for yy in (-.82, .95): e.rounded_rectangle([c - r * .27, c + r * yy, c + r * .27, c + r * (yy + .17)], radius=int(r * .05), fill=wh)
        e.polygon([(c - r * .19, c + r * 1.2), (c + r * .19, c + r * 1.2), (c + r * .32, c + r * 1.55), (c - r * .32, c + r * 1.55)], fill=col); e.rounded_rectangle([c - r * .35, c + r * 1.48, c + r * .35, c + r * 1.62], radius=int(r * .05), fill=wh)
        e.rectangle([c - r * .1, c - r * 1.1, c + r * .1, c - r * .95], fill=dk)
        for k in range(6): yy = c + r * (-.45 + k * .24); e.ellipse([c - r * .085, yy - r * .085, c + r * .085, yy + r * .085], fill=dk)
        e.line([(c - r * .14, c - r * .6), (c - r * .14, c + r * .85)], fill=(255, 255, 255, 130), width=lw)
        tmp = tmp.resize((int(W * 1.2), int(W * 0.98)), Image.LANCZOS).rotate(42, resample=Image.BICUBIC, expand=True)   # más gordita
        ox, oy = (tmp.width - W) // 2, (tmp.height - W) // 2; im.alpha_composite(tmp.crop((ox, oy, ox + W, oy + W)))
    elif kind in ("xilofono", "xilofonosp"):
        for sy in (-1, 1): d.line([(c - r * 1.32, c + sy * r * .62), (c + r * 1.32, c + sy * r * .3)], fill=K((150, 95, 50)), width=int(r * .15))
        for k, (x, h) in enumerate(XB):
            col = K(COL[XCOL[k]]); d.rounded_rectangle([c + r * (x - .145), c - r * h, c + r * (x + .145), c + r * h], radius=int(r * .07), fill=col, outline=_darker(col, .8), width=lw)
            for sy in (-1, 1): yy = c + sy * r * (.62 - .32 * (k + .5) / 8); d.ellipse([c + r * x - r * .045, yy - r * .045, c + r * x + r * .045, yy + r * .045], fill=(255, 255, 255))
        if kind == "xilofono":
            for x0, x1 in ((-.85, .15), (.95, -.1)):
                d.line([(c + r * x0, c + r * 1.25), (c + r * x1, c + r * .05)], fill=K((170, 110, 60)), width=int(r * .09)); q = r * .16
                d.ellipse([c + r * x1 - q, c + r * .05 - q, c + r * x1 + q, c + r * .05 + q], fill=K((70, 70, 95)))
    elif kind == "triangulom":   # triángulo musical con su varilla
        st = K((120, 200, 235)); ds = _darker(st, .72); P3 = [(c + r * .62, c + r * .95), (c - r * .98, c + r * .95), (c, c - r * .72), (c + r * .98, c + r * .8)]
        d.line([(c, c - r * 1.35), (c, c - r * .72)], fill=K((240, 70, 70)), width=int(r * .07)); d.ellipse([c - r * .16, c - r * 1.5, c + r * .16, c - r * 1.2], outline=K((240, 70, 70)), width=int(r * .07))
        for w_, col in ((r * .25, ds), (r * .17, st)):
            d.line(P3, fill=col, width=int(w_))
            for x, y in P3: d.ellipse([x - w_ / 2, y - w_ / 2, x + w_ / 2, y + w_ / 2], fill=col)
        d.line([(c - r * .8, c + r * .9), (c - r * .05, c - r * .42)], fill=(255, 255, 255, 170), width=int(r * .04))
        _eyes(d, c, c + r * .3, r * .9, dx=0.26, s=0.15); d.arc([c - r * .17, c + r * .36, c + r * .17, c + r * .62], 15, 165, fill=dk, width=lw)
    elif kind == "nota":
        col = C("purple")
        for x in (-.72, .58): d.ellipse([c + r * (x - .42), c + r * .5, c + r * (x + .36), c + r * 1.1], fill=col)
        for x in (-.46, .84): d.rectangle([c + r * (x - .02), c - r * .95, c + r * (x + .13), c + r * .8], fill=col)
        d.polygon([(c - r * .48, c - r * .95), (c + r * .97, c - r * 1.2), (c + r * .97, c - r * .78), (c - r * .48, c - r * .53)], fill=col)
    elif kind == "mano":   # manito abierta
        col = K((255, 205, 90)); ol = K((215, 150, 40))
        for g, q in ((r * .06, ol), (0, col)):
            for x, y, ww in ((-.48, -.75, .2), (-.14, -1.02, .2), (.2, -.98, .2), (.52, -.68, .19)): d.line([(c + r * x * .9, c + r * .2), (c + r * x * 1.1, c + r * y)], fill=q, width=int(r * ww * 1.35 + 2 * g)); d.ellipse([c + r * x * 1.1 - r * ww * .67 - g, c + r * y - r * ww * .67 - g, c + r * x * 1.1 + r * ww * .67 + g, c + r * y + r * ww * .67 + g], fill=q)
            d.line([(c - r * .3, c + r * .6), (c - r * .98, c + r * .05)], fill=q, width=int(r * .3 + 2 * g)); d.ellipse([c - r * .98 - r * .15 - g, c + r * .05 - r * .15 - g, c - r * .98 + r * .15 + g, c + r * .05 + r * .15 + g], fill=q)
            d.rounded_rectangle([c - r * .62 - g, c - r * .1 - g, c + r * .66 + g, c + r * 1.0 + g], radius=int(r * .4), fill=q)

def play_notes(b, t, kinds=None):
    """Notas absolutas ya programadas en el bloque (acciones play) -> [(t0, midi, dur, fuerza, instrumento)]."""
    if "_pn" not in b:
        b["_pn"] = [(t0 + x, m, dd, v * g, k) for t0, k, ph, g in b.get("plays", []) for x, m, dd, v in INS.phrase(k, ph)]
    return [n for n in b["_pn"] if kinds is None or n[4] in kinds]
def live_instr(im, kind, cx, cy, sz, t, notes_, alpha=1.0, fly=True, seed=0):
    """Dibuja el instrumento y lo anima con sus notas (palillos, teclas, barras, sacudidas, notitas que vuelan)."""
    u = sz * 0.36; past = [n for n in notes_ if n[0] <= t]; nxt = [n for n in notes_ if n[0] > t]
    last = past[-1] if past else None; dt = t - last[0] if last else 9.0; to = nxt[0][0] - t if nxt else 9.0; amp = last[3] if last else 1.0
    hit = math.exp(-dt / 0.12) * amp if last else 0.0; idx = len(past); bob = math.sin(t * 2.4 + seed) * sz * 0.012
    playing = dt < 0.7 or to < 0.5
    if kind == "tambor":
        paste_c(im, sprite("tambornp", sz), cx, cy + bob + hit * sz * .012, 1 + .035 * hit, 0, alpha)
        st = int(sz * .62)
        for s_ in (-1, 1):
            turn = (idx % 2 == 0) == (s_ < 0)   # a qué mano le toca el próximo golpe
            lastm = (idx % 2 == 1) == (s_ < 0)
            lift = 1.0 if not playing else clamp(to / 0.16) if turn else clamp(dt / 0.2) if lastm else 1.0
            tipx, tipy = cx + s_ * u * (.34 + .2 * lift), cy + bob - u * (.42 + .62 * lift); hx, hy = cx + s_ * u * 1.45, cy + bob - u * (1.25 + .25 * lift)
            ang = math.degrees(math.atan2(tipx - hx, tipy - hy)); ln = st * .36 * 2.1; k_ = math.hypot(tipx - hx, tipy - hy) or 1
            mx, my = tipx + (hx - tipx) / k_ * ln / 2, tipy + (hy - tipy) / k_ * ln / 2
            paste_c(im, sprite("palillo", st), mx, my, 1, ang, alpha)
    elif kind == "maracas":
        for s_ in (-1, 1):
            sh = math.sin(dt * 38) * 13 * math.exp(-dt / .14) if last else 0
            paste_c(im, sprite("maraca", int(sz * .9), color=None if s_ < 0 else COL["green"]), cx + s_ * u * .68, cy + bob + (abs(sh) * -.6 if playing else 0), 1, -s_ * 20 * -1 * -1 + sh * s_, alpha)
    elif kind == "xilofono":
        paste_c(im, sprite("xilofonosp", sz), cx, cy + bob, 1, 0, alpha); d = ImageDraw.Draw(im)
        def bi(m): return INS.SCALE.index(m) if m in INS.SCALE else 7
        if last and dt < .35:
            k = bi(last[1]); x, h = XB[k]; a = int(190 * (1 - dt / .35)); ov = Image.new("RGBA", (int(u * .3), int(u * 2 * h)), (255, 255, 255, a)); im.alpha_composite(ov, (int(cx + u * (x - .15)), int(cy + bob - u * h)))
        tgt = nxt[0] if (nxt and to < .22) else last if (last and dt < 1.2) else None
        kx = XB[bi(tgt[1])][0] if tgt else .9
        if last and nxt and to < .22: kx0 = XB[bi(last[1])][0]; kx = kx0 + (kx - kx0) * ease(1 - to / .22)
        lift = min(clamp(dt / .12), clamp(to / .1)) if tgt else 1.0
        ms = int(sz * .5); paste_c(im, sprite("mazo", ms), cx + u * kx + ms * .12, cy + bob - ms * .40 - u * .22 * lift + u * .1, 1, -16, alpha)
    elif kind == "piano":
        paste_c(im, sprite("piano", sz), cx, cy + bob, 1 + .015 * hit, 0, alpha)
        for n in past[-5:]:
            if t - n[0] < max(.22, n[2] * .8):
                m = n[1]
                while m < 72: m += 12
                while m > 84: m -= 12
                k = INS.SCALE.index(m) if m in INS.SCALE else min(range(8), key=lambda q: abs(INS.SCALE[q] - m))
                kw, kh = int(u * .24), int(u * (PKY[1] - .58)); ov = Image.new("RGBA", (max(1, kw), max(1, kh)), RAINBOW[k] + (int(255 * alpha),))
                im.alpha_composite(ov, (int(cx + u * (PKX[k] + .015)), int(cy + bob + u * .57)))
    elif kind == "trompeta":
        bl = 0.0
        if last and dt < last[2] + .05: bl = 1.0
        paste_c(im, sprite("trompeta", sz), cx - u * .05 * hit, cy + bob, 1 + .05 * bl * (1 + .4 * math.sin(t * 30)) * .6, 6 * bl * math.sin(t * 7), alpha)
        if bl and fly:
            d = ImageDraw.Draw(im)
            for k in range(3):
                ph = (dt * 2.2 + k / 3) % 1; R_ = u * (.25 + .6 * ph); bx, by = cx + u * 1.35, cy + bob - u * .32
                d.arc([bx - R_, by - R_, bx + R_, by + R_], -42, 32, fill=(255, 255, 255), width=max(2, int(sz * .016 * (1 - ph) + 2)))
    elif kind == "guitarra":
        vib = math.sin(dt * 60) * 2.2 * math.exp(-dt / .25) if last else 0
        paste_c(im, sprite("guitarra", sz), cx + vib, cy + bob, 1 + .03 * hit, vib * .8, alpha)
    elif kind == "flauta":
        bl = 1.0 if last and dt < last[2] + .05 else 0.0
        paste_c(im, sprite("flauta", sz), cx, cy + bob - 4 * bl, 1 + .02 * bl, 5 * bl * math.sin(t * 5), alpha)
    elif kind == "triangulom":
        sw = math.sin(dt * 9) * 9 * math.exp(-dt / .8) if last else math.sin(t * 2) * 3
        if last and dt < 1.3 and fly:
            d = ImageDraw.Draw(im)
            for k in range(3):
                q = dt - k * .13
                if 0 < q < 1.0: R_ = u * (.9 + 1.0 * q); d.ellipse([cx - R_, cy + u * .25 - R_, cx + R_, cy + u * .25 + R_], outline=(255, 255, 255), width=max(1, int(9 * (1 - q))))
        paste_c(im, sprite("triangulom", sz), cx, cy + bob, 1, sw, alpha)
        st = int(sz * .5); away = min(clamp(dt / .25), clamp(to / .2)); paste_c(im, sprite("palillo", st, color=None), cx + u * (1.12 + .35 * away), cy + u * (.25 - .12 * away), .9, 62, alpha)
    else: paste_c(im, sprite(kind, sz), cx, cy + bob, 1 + .04 * hit, 0, alpha)
    if fly:
        for j, n in enumerate(notes_):
            q = t - n[0]
            if 0 <= q < 1.25 and n[3] > .3:
                rn = random.Random(j * 13 + seed); x = cx + u * rn.uniform(-1.5, 1.5) + math.sin(q * 5 + j) * 14; y = cy - u * (1.0 + 1.1 * q) + u * rn.uniform(-.1, .4)
                paste_c(im, sprite("nota", max(20, int(sz * .16)), color=RAINBOW[j % 8]), x, y, elastic(q / .3), math.sin(q * 6 + j) * 14, 1 - ease((q - .7) / .55) if q > .7 else 1)

# ---------- comidas y conejo (juego ¿qué come?) ----------
FOOD_SPRITES = ("conejo", "zanahoria", "hueso", "pasto")
def food_sprite_draw(d, kind, c, r, W, C, K):
    lw = max(2, int(W * 0.012)); dk = COL["dark"]
    if kind == "conejo":   # carita de conejo con orejas largas
        fur = K((238, 232, 240)); ol = K((200, 190, 208)); pk = K((255, 170, 195))
        for sx in (-1, 1):
            d.ellipse([c + sx * r * 0.40 - r * 0.25, c - r * 1.36, c + sx * r * 0.40 + r * 0.25, c - r * 0.08], fill=fur, outline=ol, width=lw)
            d.ellipse([c + sx * r * 0.40 - r * 0.13, c - r * 1.18, c + sx * r * 0.40 + r * 0.13, c - r * 0.25], fill=pk)
        d.ellipse([c - r * 0.86, c - r * 0.55, c + r * 0.86, c + r * 1.0], fill=fur, outline=ol, width=lw)
        for sx in (-1, 1):   # mofletes
            d.ellipse([c + sx * r * 0.2 - r * 0.27, c + r * 0.25, c + sx * r * 0.2 + r * 0.27, c + r * 0.7], fill=K((255, 252, 255)))
        d.rounded_rectangle([c - r * 0.13, c + r * 0.55, c + r * 0.13, c + r * 0.84], radius=int(r * 0.05), fill=K((255, 255, 255)), outline=ol, width=lw)
        d.line([(c, c + r * 0.6), (c, c + r * 0.83)], fill=ol, width=max(1, lw // 2))
        d.polygon([(c - r * 0.13, c + r * 0.2), (c + r * 0.13, c + r * 0.2), (c, c + r * 0.35)], fill=K((245, 110, 150)))
        d.arc([c - r * 0.24, c + r * 0.3, c, c + r * 0.58], 0, 180, fill=dk, width=lw)
        d.arc([c, c + r * 0.3, c + r * 0.24, c + r * 0.58], 0, 180, fill=dk, width=lw)
        for sx in (-1, 1):
            for dy in (-0.05, 0.1): d.line([(c + sx * r * 0.45, c + r * (0.42 + dy)), (c + sx * r * 1.05, c + r * (0.36 + dy * 2.2))], fill=K((150, 140, 160)), width=max(1, lw // 2))
        _eyes(d, c, c - r * 0.02, r, dx=0.34, s=0.15); _cheeks(d, c, c + r * 0.28, r, 0.6)
    elif kind == "zanahoria":   # inclinada, con hojas
        def R(x, y):
            a = math.radians(32); return (c + r * (x * math.cos(a) - y * math.sin(a)), c + r * (x * math.sin(a) + y * math.cos(a)))
        for ang, ln in ((-32, 0.62), (0, 0.75), (32, 0.62)):
            a = math.radians(ang); bx, by = 0.0, -0.62; nx, ny = math.sin(a), -math.cos(a)
            pts = []
            for k in range(24):
                th = 2 * math.pi * k / 24; u = (1 + math.cos(th)) / 2 * ln; v = math.sin(th) * 0.15
                pts.append(R(bx + nx * u - ny * v, by + ny * u + nx * v))
            d.polygon(pts, fill=K((90, 190, 80)), outline=K((55, 145, 60)))
        body = []
        for k in range(41):
            u = k / 40; w = 0.43 * (1 - u) ** 0.62 * min(1.0, (u / 0.06) ** 0.5 if u < 0.06 else 1.0)
            body.append((w, -0.7 + 2.0 * u))
        pts = [R(w, y) for w, y in body] + [R(-w, y) for w, y in body[::-1]]
        d.polygon(pts, fill=K((255, 140, 35))); d.line(pts + [pts[0]], fill=K((225, 105, 15)), width=lw, joint="curve")
        for x0, x1, y in ((-0.36, -0.08, -0.3), (0.08, 0.33, -0.05), (-0.27, -0.05, 0.25), (0.02, 0.2, 0.5)):
            d.line([R(x0, y), R(x1, y + 0.04)], fill=K((225, 105, 15)), width=int(lw * 1.6))
        d.line([R(-0.2, -0.5), R(-0.16, -0.1)], fill=K((255, 195, 120)), width=int(r * 0.08))
    elif kind == "hueso":   # hueso de juguete, inclinado
        a = math.radians(-28); ca, sa = math.cos(a), math.sin(a)
        def R(x, y): return (c + r * (x * ca - y * sa), c + r * (x * sa + y * ca))
        for col, g in ((K((165, 130, 90)), 0.06), (K((255, 248, 225)), 0.0)):
            d.polygon([R(-0.8, -0.2 - g), R(0.8, -0.2 - g), R(0.8, 0.2 + g), R(-0.8, 0.2 + g)], fill=col)
            for x in (-0.88, 0.88):
                for y in (-0.25, 0.25):
                    px, py = R(x, y); q = r * (0.31 + g); d.ellipse([px - q, py - q, px + q, py + q], fill=col)
        d.line([R(-0.6, -0.08), R(0.35, -0.08)], fill=K((255, 255, 255)), width=int(r * 0.07))
    elif kind == "pasto":   # montoncito de pasto con una flor
        rn = random.Random(3)
        for row, (col, h0) in enumerate((((60, 150, 60), 1.45), ((84, 182, 72), 1.2), ((120, 210, 90), 0.85))):
            for k in range(11):
                x = -1.0 + k * 0.2 + rn.uniform(-0.05, 0.05); h = h0 * (1 - 0.35 * abs(x)) * rn.uniform(0.82, 1.08); lean = x * 0.35 + rn.uniform(-0.12, 0.12)
                d.polygon([(c + r * (x - 0.13), c + r * 0.85), (c + r * (x + 0.13), c + r * 0.85), (c + r * (x + lean), c + r * (0.85 - h))], fill=K(col))
        d.ellipse([c - r * 1.15, c + r * 0.65, c + r * 1.15, c + r * 1.02], fill=K((84, 182, 72)))
        fx, fy = c + r * 0.45, c + r * 0.22
        for k in range(5):
            a = math.radians(k * 72 - 90); x, y = fx + r * 0.16 * math.cos(a), fy + r * 0.16 * math.sin(a)
            d.ellipse([x - r * 0.12, y - r * 0.12, x + r * 0.12, y + r * 0.12], fill=K((255, 255, 255)))
        d.ellipse([fx - r * 0.1, fy - r * 0.1, fx + r * 0.1, fy + r * 0.1], fill=K((255, 205, 50)))

# ---------- bichitos del jardín (episodio 2026-12-21) ----------
BUG_SPRITES = ("mariquita", "hormiga", "lombriz", "grillo", "luciernaga", "miel")
SPOT_POS = [(-0.45, -0.2), (0.45, -0.2), (-0.6, 0.2), (0.6, 0.2), (-0.3, 0.52), (0.3, 0.52), (-0.2, 0.12), (0.2, 0.12)]   # puntitos de la mariquita (en r)
def _face_small(d, x, y, rr, lw, mirror=1, dark_bg=False):
    """Ojito grande + sonrisa de perfil (bichitos de lado). mirror=-1: mira a la izquierda."""
    ex = x + mirror * rr * 0.28; ey = y - rr * 0.18; ew = rr * 0.36
    d.ellipse([ex - ew, ey - ew * 1.15, ex + ew, ey + ew * 1.15], fill=(255, 255, 255), outline=COL["dark"], width=max(1, int(ew * 0.14)))
    px = ex + mirror * ew * 0.25
    d.ellipse([px - ew * 0.58, ey - ew * 0.5, px + ew * 0.58, ey + ew * 0.8], fill=COL["dark"])
    d.ellipse([px - ew * 0.3, ey - ew * 0.4, px + ew * 0.02, ey - ew * 0.06], fill=(255, 255, 255))
    sx = x + mirror * rr * 0.42; sy = y + rr * 0.3
    d.arc([sx - rr * 0.3, sy - rr * 0.25, sx + rr * 0.3, sy + rr * 0.22], 20, 160, fill=(255, 255, 255) if dark_bg else COL["dark"], width=lw)
    d.ellipse([x - rr * 0.12, y + rr * 0.22, x + rr * 0.16, y + rr * 0.42], fill=(255, 150, 170, 255))

def bug_draw(d, kind, c, r, W, C, K):
    lw = max(2, int(W * 0.012)); dk = K(COL["dark"])
    if kind.startswith("mariquita"):   # mariquita vista desde arriba, cabeza arriba; "mariquita_N" = N puntitos (sin número: 6)
        n = int(kind.split("_")[1]) if "_" in kind else 6
        for sx in (-1, 1):   # patitas y antenas
            for k, yy in enumerate((-0.25, 0.15, 0.5)):
                d.line([(c + sx * r * 0.6, c + r * yy), (c + sx * r * 1.02, c + r * (yy + 0.08 + 0.05 * k))], fill=dk, width=int(lw * 1.6))
            d.line([(c + sx * r * 0.14, c - r * 0.8), (c + sx * r * 0.3, c - r * 1.08)], fill=dk, width=int(lw * 1.4))
            d.ellipse([c + sx * r * 0.3 - r * 0.07, c - r * 1.15, c + sx * r * 0.3 + r * 0.07, c - r * 1.01], fill=dk)
        red = C("red")
        d.ellipse([c - r * 0.86, c - r * 0.68, c + r * 0.86, c + r * 0.92], fill=red, outline=K(_darker(red, 0.75)), width=lw)
        d.line([(c, c - r * 0.5), (c, c + r * 0.9)], fill=dk, width=int(lw * 1.3))
        d.ellipse([c - r * 0.6, c - r * 0.5, c - r * 0.3, c - r * 0.28], fill=(255, 255, 255, 120))
        for (x, y) in SPOT_POS[:n]:
            q = r * 0.12; d.ellipse([c + r * x - q, c + r * y - q, c + r * x + q, c + r * y + q], fill=dk)
        hc = c - r * 0.6; d.ellipse([c - r * 0.44, hc - r * 0.32, c + r * 0.44, hc + r * 0.3], fill=dk)
        for sx in (-1, 1):
            x = c + sx * r * 0.18; ew = r * 0.1
            d.ellipse([x - ew, hc - r * 0.16 - ew, x + ew, hc - r * 0.16 + ew], fill=(255, 255, 255))
            d.ellipse([x - ew * 0.5, hc - r * 0.16 - ew * 0.3, x + ew * 0.5, hc - r * 0.16 + ew * 0.7], fill=dk)
        d.arc([c - r * 0.16, hc - r * 0.08, c + r * 0.16, hc + r * 0.14], 20, 160, fill=(255, 255, 255), width=lw)
    elif kind == "hormiga":   # hormiga de lado mirando a la derecha
        body = K((196, 82, 56)); leg = K((120, 50, 40)); hi = K((236, 130, 100))
        for k, (x0, x1) in enumerate(((-0.02, -0.42), (0.1, 0.06), (0.22, 0.5))):
            kx = c + r * (x0 + x1) / 2; ky = c - r * 0.02
            d.line([(c + r * x0, c + r * 0.12), (kx, ky + r * 0.22), (c + r * x1, c + r * 0.62)], fill=leg, width=int(lw * 1.5), joint="curve")
        d.ellipse([c - r * 0.98, c - r * 0.32, c - r * 0.1, c + r * 0.42], fill=body)
        d.ellipse([c - r * 0.78, c - r * 0.22, c - r * 0.48, c - r * 0.04], fill=hi)
        d.ellipse([c - r * 0.16, c - r * 0.04, c + r * 0.08, c + r * 0.18], fill=body)
        d.ellipse([c - r * 0.02, c - r * 0.16, c + r * 0.38, c + r * 0.2], fill=body)
        hx, hy, hr = c + r * 0.62, c - r * 0.18, r * 0.33
        for ax, ay, bx, by in ((0.6, -0.45, 0.9, -0.95), (0.48, -0.46, 0.42, -0.98)):
            d.line([(c + r * ax, c + r * ay), (c + r * (ax + bx) / 2 + r * 0.08, c + r * (by - 0.1)), (c + r * bx, c + r * by)], fill=leg, width=int(lw * 1.3), joint="curve")
            d.ellipse([c + r * bx - r * 0.06, c + r * by - r * 0.06, c + r * bx + r * 0.06, c + r * by + r * 0.06], fill=leg)
        d.ellipse([hx - hr, hy - hr, hx + hr, hy + hr], fill=body)
        _face_small(d, hx, hy, hr, lw)
    elif kind == "lombriz":   # gusanito rosado que se ondula, cabeza a la derecha
        col = K((255, 140, 168)); ring = K((228, 100, 135))
        pts = [(c + r * (-1.0 + 1.75 * s), c + r * (0.08 + 0.28 * math.sin(s * math.pi * 2.2 + 0.4))) for s in [q / 30 for q in range(31)]]
        _taper(d, pts, r * 0.22, r * 0.36, col)
        for j in range(6, 26, 4):
            (x0, y0), (x1, y1) = pts[j], pts[j + 1]; ang = math.atan2(y1 - y0, x1 - x0) + math.pi / 2
            w = (r * 0.22 + (r * 0.14) * j / 30) * 0.5
            d.line([(x0 - math.cos(ang) * w, y0 - math.sin(ang) * w), (x0 + math.cos(ang) * w, y0 + math.sin(ang) * w)], fill=ring, width=lw)
        hx, hy = pts[-1]; hr = r * 0.3
        d.ellipse([hx - hr, hy - hr, hx + hr, hy + hr], fill=col)
        d.ellipse([hx - hr * 0.55, hy - hr * 0.75, hx - hr * 0.1, hy - hr * 0.4], fill=(255, 255, 255, 130))
        _face_small(d, hx, hy - hr * 0.1, hr * 1.05, lw)
    elif kind == "grillo":   # grillo verde de lado mirando a la izquierda, con patas grandes para saltar
        g = K((112, 196, 72)); gd = K((72, 150, 52)); gl = K((160, 225, 110))
        d.line([(c - r * 0.1, c + r * 0.25), (c - r * 0.2, c + r * 0.62)], fill=gd, width=int(lw * 1.6))
        d.line([(c - r * 0.35, c + r * 0.25), (c - r * 0.5, c + r * 0.62)], fill=gd, width=int(lw * 1.6))
        d.ellipse([c - r * 0.6, c - r * 0.22, c + r * 0.85, c + r * 0.36], fill=g)
        d.polygon([(c - r * 0.25, c - r * 0.2), (c + r * 1.0, c - r * 0.12), (c + r * 0.95, c + r * 0.12), (c - r * 0.1, c + r * 0.06)], fill=gd)
        d.line([(c + r * 0.25, c + r * 0.1), (c + r * 0.62, c - r * 0.5)], fill=g, width=int(r * 0.2))   # muslo grande
        d.ellipse([c + r * 0.52, c - r * 0.6, c + r * 0.72, c - r * 0.4], fill=g)
        d.line([(c + r * 0.62, c - r * 0.5), (c + r * 0.95, c + r * 0.6)], fill=gd, width=int(r * 0.08))
        d.line([(c + r * 0.95, c + r * 0.6), (c + r * 1.12, c + r * 0.62)], fill=gd, width=int(r * 0.07))
        d.ellipse([c + r * 0.3, c - r * 0.06, c + r * 0.62, c + r * 0.08], fill=gl)
        hx, hy, hr = c - r * 0.62, c - r * 0.1, r * 0.34
        for bx, by in ((-0.05, -0.98), (0.3, -0.88)):
            d.line([(hx + r * 0.02, hy - hr * 0.85), (hx + r * 0.14, c - r * 0.72), (c + r * bx, c + r * by)], fill=gd, width=int(lw * 1.2), joint="curve")
        d.ellipse([hx - hr, hy - hr, hx + hr, hy + hr], fill=g)
        _face_small(d, hx, hy, hr, lw, mirror=-1)
    elif kind == "luciernaga":   # luciérnaga que vuela mirando a la izquierda, con la colita que brilla
        bd = K((92, 92, 178)); lt = K((255, 236, 96))
        for q, a in ((0.78, 50), (0.62, 80), (0.48, 120)):
            d.ellipse([c + r * 0.5 - r * q, c + r * 0.15 - r * q, c + r * 0.5 + r * q, c + r * 0.15 + r * q], fill=K((255, 240, 120)) + (a,))
        d.ellipse([c + r * 0.12, c - r * 0.18, c + r * 0.9, c + r * 0.48], fill=lt)
        d.ellipse([c + r * 0.3, c - r * 0.05, c + r * 0.62, c + r * 0.18], fill=K((255, 252, 210)))
        for x0, x1, y0 in ((-0.05, -0.15, 0.25), (0.15, 0.1, 0.28)):
            d.line([(c + r * x0, c + r * y0), (c + r * x1, c + r * (y0 + 0.32))], fill=dk, width=int(lw * 1.4))
        d.ellipse([c - r * 0.42, c - r * 0.26, c + r * 0.3, c + r * 0.3], fill=bd)
        d.ellipse([c - r * 0.2, c - r * 0.78, c + r * 0.42, c - r * 0.18], fill=K((210, 235, 255)) + (190,), outline=K((150, 190, 230)), width=lw)
        d.ellipse([c + r * 0.05, c - r * 0.7, c + r * 0.7, c - r * 0.16], fill=K((225, 242, 255)) + (190,), outline=K((150, 190, 230)), width=lw)
        hx, hy, hr = c - r * 0.6, c - r * 0.04, r * 0.3
        for bx, by in ((-0.95, -0.7), (-0.6, -0.8)):
            d.line([(hx, hy - hr * 0.8), (c + r * bx, c + r * by)], fill=dk, width=int(lw * 1.2))
            d.ellipse([c + r * bx - r * 0.05, c + r * by - r * 0.05, c + r * bx + r * 0.05, c + r * by + r * 0.05], fill=dk)
        d.ellipse([hx - hr, hy - hr, hx + hr, hy + hr], fill=bd)
        _face_small(d, hx, hy, hr, lw, mirror=-1, dark_bg=True)
    elif kind == "miel":   # frasco de miel con tapa de tela
        hy = K((246, 176, 40)); hd = K((214, 130, 20))
        d.rounded_rectangle([c - r * 0.62, c - r * 0.4, c + r * 0.62, c + r * 0.85], radius=int(r * 0.3), fill=hy, outline=hd, width=lw)
        d.rectangle([c - r * 0.5, c - r * 0.62, c + r * 0.5, c - r * 0.36], fill=hd)
        d.polygon([(c - r * 0.72, c - r * 0.55), (c + r * 0.72, c - r * 0.55), (c + r * 0.6, c - r * 0.82), (c - r * 0.6, c - r * 0.82)], fill=K((240, 80, 80)))
        for k in range(-3, 4): d.ellipse([c + r * k * 0.18 - r * 0.04, c - r * 0.72, c + r * k * 0.18 + r * 0.04, c - r * 0.64], fill=(255, 255, 255))
        d.polygon([(c - r * 0.3, c - r * 0.36), (c + r * 0.1, c - r * 0.36), (c, c - r * 0.1)], fill=hy)
        d.ellipse([c - r * 0.06, c - r * 0.16, c + r * 0.06, c + r * 0.02], fill=hy)
        d.ellipse([c - r * 0.3, c + r * 0.02, c + r * 0.3, c + r * 0.6], fill=K((255, 246, 210)))
        heart(d, c, c + r * 0.3, r * 0.17, K((240, 110, 60)) + (255,))
        d.rounded_rectangle([c - r * 0.5, c - r * 0.25, c - r * 0.38, c + r * 0.6], radius=int(r * 0.06), fill=(255, 255, 255, 120))

# ---------- parque: columpio, tobogán, reloj de arena y números de la fila (episodio de esperar el turno) ----------
PARK_SPRITES = ("columpio", "hamaca", "tobogan", "reloj", "ord_1", "ord_2", "ord_3", "ord_4", "ord_5")
def park_draw(d, kind, c, r, W, C, K):
    lw = max(2, int(W * 0.012)); dk = K(COL["dark"])
    if kind == "columpio":   # columpio en A con asiento amarillo y cadenas
        top = c - r * 1.05; bot = c + r * 1.25
        for sx in (-1, 1):
            x0 = c + sx * r * 1.05
            for dx in (-0.32, 0.32):
                d.line([(x0, top), (x0 + dx * r, bot)], fill=K((235, 70, 80)), width=int(W * 0.04))
            d.ellipse([x0 - r * 0.1, top - r * 0.1, x0 + r * 0.1, top + r * 0.1], fill=K((200, 50, 60)))
        d.rounded_rectangle([c - r * 1.15, top - r * 0.08, c + r * 1.15, top + r * 0.08], radius=int(r * 0.06), fill=K((70, 150, 230)))
        for sx in (-1, 1):
            d.ellipse([c + sx * r * 1.05 - r * 0.5, bot - r * 0.06, c + sx * r * 1.05 + r * 0.5, bot + r * 0.1], fill=(40, 40, 60, 50))
    elif kind == "hamaca":   # cadenas + asiento; el centro de la imagen es el punto de donde cuelga (para que se hamaque)
        for sx in (-1, 1):
            x = c + sx * r * 0.42
            for k in range(11):   # eslabones de la cadena
                y = c + k * r * 0.115
                d.ellipse([x - r * 0.045, y, x + r * 0.045, y + r * 0.1], outline=K((150, 150, 165)), width=max(2, lw // 2))
        d.rounded_rectangle([c - r * 0.6, c + r * 1.25, c + r * 0.6, c + r * 1.43], radius=int(r * 0.08), fill=C("yellow"), outline=K((210, 160, 30)), width=lw)
    elif kind == "tobogan":   # tobogán: escalera a la izquierda y rampa que baja a la derecha
        lx0, lx1 = c - r * 1.1, c - r * 0.6; top = c - r * 0.85; bot = c + r * 1.2
        for x in (lx0, lx1): d.line([(x, top - r * 0.25), (x, bot)], fill=K((70, 150, 230)), width=int(W * 0.03))
        for k in range(6):
            y = top + k * (bot - top) / 6 + r * 0.1; d.line([(lx0, y), (lx1, y)], fill=K((70, 150, 230)), width=int(W * 0.02))
        d.rounded_rectangle([lx0 - r * 0.05, top - r * 0.08, lx1 + r * 0.25, top + r * 0.08], radius=int(r * 0.05), fill=K((235, 70, 80)))
        d.line([(lx0, top - r * 0.25), (lx0, top - r * 0.6), (lx1 + r * 0.2, top - r * 0.6)], fill=K((235, 70, 80)), width=int(W * 0.022))
        ch = [(lx1 + r * 0.2, top), (c + r * 0.55, c + r * 0.75), (c + r * 1.25, c + r * 1.05), (c + r * 1.25, c + r * 1.22), (c + r * 0.5, c + r * 0.95), (lx1 + r * 0.05, top + r * 0.3)]
        d.polygon(ch, fill=C("yellow"), outline=K((215, 150, 20)))
        d.line([(lx1 + r * 0.2, top - r * 0.14), (c + r * 0.55, c + r * 0.6), (c + r * 1.25, c + r * 0.9)], fill=K((255, 150, 40)), width=int(W * 0.03), joint="curve")
        d.line([(lx1 + r * 0.3, top + r * 0.1), (c + r * 0.45, c + r * 0.72)], fill=(255, 255, 255, 170), width=lw)
        d.ellipse([c - r * 1.3, bot - r * 0.06, c + r * 1.35, bot + r * 0.1], fill=(40, 40, 60, 45))
    elif kind == "reloj":   # reloj de arena: esperar un ratito
        tp, bt_ = c - r * 1.0, c + r * 1.0; wd = r * 0.7
        for y in (tp, bt_):
            d.rounded_rectangle([c - wd - r * 0.15, y - r * 0.1, c + wd + r * 0.15, y + r * 0.1], radius=int(r * 0.05), fill=K((170, 110, 55)))
        for sx in (-1, 1): d.line([(c + sx * (wd + r * 0.08), tp), (c + sx * (wd + r * 0.08), bt_)], fill=K((150, 95, 45)), width=int(W * 0.02))
        glass = [(c - wd, tp + r * 0.1), (c + wd, tp + r * 0.1), (c + r * 0.1, c), (c + wd, bt_ - r * 0.1), (c - wd, bt_ - r * 0.1), (c - r * 0.1, c)]
        d.polygon(glass, fill=K((215, 240, 255)), outline=K((120, 170, 220)))
        sand = C("orange")
        d.polygon([(c - wd * 0.55, tp + r * 0.45), (c + wd * 0.55, tp + r * 0.45), (c, c - r * 0.05)], fill=sand)
        d.polygon([(c - wd * 0.9, bt_ - r * 0.12), (c + wd * 0.9, bt_ - r * 0.12), (c, bt_ - r * 0.55)], fill=sand)
        d.line([(c, c - r * 0.05), (c, bt_ - r * 0.5)], fill=sand, width=lw)
        d.line([(c - wd * 0.7, tp + r * 0.2), (c - r * 0.2, c - r * 0.15)], fill=(255, 255, 255, 190), width=lw)
    elif kind.startswith("ord_"):   # número de la fila en un círculo de color
        n = int(kind[4:]); col = K([COL["red"], COL["orange"], COL["green"], COL["blue"], COL["purple"]][(n - 1) % 5])
        d.ellipse([c - r, c - r, c + r, c + r], fill=col, outline=(255, 255, 255), width=int(W * 0.03))
        f = font(int(r * 1.5)); d.text((c, c + r * 0.05), str(n), font=f, fill=(255, 255, 255), anchor="mm", stroke_width=int(W * 0.012), stroke_fill=dk)

# ---------- verduras (episodio 2026-12-25) ----------
VEG_SPRITES = ("tomate", "brocoli", "maiz", "papa", "lechuga", "calabaza", "arvejas", "pepino")
def _blob(c, cy, rx, ry, rn, amp=0.06, n=48, ph=0.0):
    pts = []
    for k in range(n):
        th = 2 * math.pi * k / n; q = 1 + amp * math.sin(3 * th + ph) + amp * 0.6 * math.sin(5 * th + rn)
        pts.append((c + rx * q * math.cos(th), cy + ry * q * math.sin(th)))
    return pts
def veg_draw(d, kind, c, r, W, C, K):
    lw = max(2, int(W * 0.012))
    if kind == "tomate":
        red = K((235, 55, 50)); ol = K((190, 30, 35))
        pts = _blob(c, c + r * 0.12, r * 0.98, r * 0.82, 1.3, amp=0.035)
        d.polygon(pts, fill=red); d.line(pts + [pts[0]], fill=ol, width=lw, joint="curve")
        for sx in (-0.42, 0.42):
            d.arc([c + r * sx - r * 0.35, c - r * 0.55, c + r * sx + r * 0.35, c + r * 0.9], 250 if sx < 0 else 200, 340 if sx < 0 else 290, fill=ol, width=lw)
        d.ellipse([c - r * 0.62, c - r * 0.42, c - r * 0.28, c - r * 0.12], fill=K((255, 160, 150)))
        d.polygon(star_pts(c, c - r * 0.66, r * 0.5, r * 0.16, n=5, rot=-90), fill=K((70, 160, 60)))
        d.line([(c, c - r * 0.68), (c + r * 0.06, c - r * 1.0)], fill=K((60, 130, 50)), width=int(r * 0.1))
    elif kind == "brocoli":
        st = K((150, 205, 95)); stl = K((120, 175, 70))
        d.polygon([(c - r * 0.22, c - r * 0.1), (c + r * 0.22, c - r * 0.1), (c + r * 0.3, c + r * 1.05), (c - r * 0.3, c + r * 1.05)], fill=st)
        d.ellipse([c - r * 0.3, c + r * 0.95, c + r * 0.3, c + r * 1.15], fill=st)
        d.line([(c - r * 0.1, c + r * 0.2), (c - r * 0.5, c - r * 0.2)], fill=st, width=int(r * 0.2))
        d.line([(c + r * 0.1, c + r * 0.25), (c + r * 0.52, c - r * 0.15)], fill=st, width=int(r * 0.2))
        d.line([(c - r * 0.05, c + r * 0.3), (c - r * 0.05, c + r * 0.95)], fill=stl, width=lw)
        dk_ = K((45, 135, 55)); md = K((70, 165, 70)); lt = K((120, 200, 100))
        for (x, y, rr) in ((-0.62, -0.25, 0.36), (0.62, -0.25, 0.36), (-0.35, -0.6, 0.42), (0.35, -0.6, 0.42), (0.0, -0.82, 0.42), (0.0, -0.3, 0.42)):
            d.ellipse([c + r * (x - rr), c + r * (y - rr), c + r * (x + rr), c + r * (y + rr)], fill=md, outline=dk_, width=lw)
        rn = random.Random(11)
        for _ in range(34):
            x, y = rn.uniform(-0.85, 0.85), rn.uniform(-1.1, -0.05)
            if (x / 0.95) ** 2 + ((y + 0.5) / 0.65) ** 2 > 1: continue
            q = r * rn.uniform(0.05, 0.08); d.ellipse([c + r * x - q, c + r * y - q, c + r * x + q, c + r * y + q], fill=lt if rn.random() < 0.6 else dk_)
    elif kind == "maiz":
        a = math.radians(-18); ca, sa = math.cos(a), math.sin(a)
        def R(x, y): return (c + r * (x * ca - y * sa), c + r * (x * sa + y * ca))
        cob = []
        for k in range(40):
            th = 2 * math.pi * k / 40; cob.append(R(0.42 * math.cos(th) * (1 - 0.15 * math.sin(th)), -0.05 + 1.0 * math.sin(th)))
        d.polygon(cob, fill=K((255, 210, 40))); d.line(cob + [cob[0]], fill=K((220, 160, 20)), width=lw, joint="curve")
        for row in range(11):
            y = -0.88 + row * 0.165; half = 0.42 * math.sqrt(max(0, 1 - ((y + 0.05) / 1.0) ** 2))
            nk = max(1, int(half / 0.13) * 2)
            for j in range(nk):
                x = -half + (j + 0.5) * (2 * half / nk); px, py = R(x, y); q = r * 0.055
                d.ellipse([px - q * 1.1, py - q, px + q * 1.1, py + q], fill=K((255, 235, 110)))
        for sx in (-1, 1):   # hojas verdes abajo
            pts = [R(0, 0.95), R(sx * 0.62, 0.1), R(sx * 0.75, -0.55), R(sx * 0.42, 0.2), R(sx * 0.12, 0.98)]
            d.polygon(pts, fill=K((95, 185, 75))); d.line(pts, fill=K((60, 140, 55)), width=lw, joint="curve")
        d.polygon([R(-0.12, 0.95), R(0.12, 0.95), R(0.08, 1.2), R(-0.08, 1.2)], fill=K((95, 185, 75)))
    elif kind == "papa":
        br = K((205, 150, 85)); ol = K((160, 105, 55))
        pts = _blob(c, c + r * 0.1, r * 1.0, r * 0.72, 2.1, amp=0.07, ph=0.8)
        d.polygon(pts, fill=br); d.line(pts + [pts[0]], fill=ol, width=lw, joint="curve")
        d.ellipse([c - r * 0.65, c - r * 0.4, c - r * 0.2, c - r * 0.15], fill=K((235, 195, 135)))
        for (x, y) in ((-0.3, 0.3), (0.35, -0.2), (0.55, 0.35), (0.0, 0.05), (-0.62, 0.18)):
            d.arc([c + r * (x - 0.08), c + r * (y - 0.05), c + r * (x + 0.08), c + r * (y + 0.06)], 180, 360, fill=ol, width=lw)
            d.ellipse([c + r * (x - 0.03), c + r * (y - 0.02), c + r * (x + 0.03), c + r * (y + 0.04)], fill=ol)
    elif kind == "lechuga":
        rn = random.Random(4)
        cols = (K((70, 160, 60)), K((100, 190, 75)), K((140, 215, 100)), K((185, 235, 140)))
        for layer, (col, rx, ry, cy) in enumerate(((cols[0], 1.08, 0.82, 0.18), (cols[1], 0.85, 0.72, 0.2), (cols[2], 0.6, 0.6, 0.24), (cols[3], 0.34, 0.42, 0.28))):
            pts = []
            for k in range(72):
                th = 2 * math.pi * k / 72; q = 1 + 0.07 * math.sin(14 * th + layer) + 0.03 * math.sin(23 * th)
                pts.append((c + r * rx * q * math.cos(th), c + r * cy + r * ry * q * math.sin(th) * (1.0 if math.sin(th) < 0 else 0.75)))
            d.polygon(pts, fill=col); d.line(pts + [pts[0]], fill=K((50, 130, 50)), width=max(2, lw // 2 + 1), joint="curve")
        for ang in (-60, -25, 25, 60):
            a_ = math.radians(ang - 90); d.line([(c, c + r * 0.55), (c + r * 0.85 * math.cos(a_), c + r * 0.55 + r * 0.95 * math.sin(a_))], fill=K((200, 240, 170)), width=lw)
    elif kind == "calabaza":
        orn = K((255, 140, 30)); ol = K((215, 95, 15))
        for x, rx in ((-0.62, 0.42), (0.62, 0.42), (-0.32, 0.45), (0.32, 0.45), (0.0, 0.42)):
            d.ellipse([c + r * (x - rx), c - r * 0.6, c + r * (x + rx), c + r * 0.95], fill=orn, outline=ol, width=lw)
        d.ellipse([c - r * 0.5, c - r * 0.42, c - r * 0.3, c + r * 0.05], fill=K((255, 190, 110)))
        d.polygon([(c - r * 0.09, c - r * 0.55), (c + r * 0.09, c - r * 0.55), (c + r * 0.16, c - r * 0.98), (c + r * 0.02, c - r * 1.0)], fill=K((120, 85, 45)))
        _leaf(d, K, c + r * 0.42, c - r * 0.82, r * 0.3, r * 0.15, -20)
        d.arc([c - r * 0.55, c - r * 1.05, c - r * 0.05, c - r * 0.6], 200, 360, fill=K((80, 160, 60)), width=lw)
    elif kind == "arvejas":
        a = math.radians(-20); ca, sa = math.cos(a), math.sin(a)
        def R(x, y): return (c + r * (x * ca - y * sa), c + r * (x * sa + y * ca))
        outer = [R(1.1 * math.cos(th), 0.15 + 0.62 * math.sin(th)) for th in [math.pi * k / 40 for k in range(41)]]
        top = [R(1.1 * math.cos(th), 0.15 + 0.12 * math.sin(th)) for th in [math.pi * k / 40 for k in range(41)]]
        d.polygon(outer + top[::-1], fill=K((95, 180, 70))); d.line(outer + top[::-1] + [outer[0]], fill=K((60, 135, 50)), width=lw, joint="curve")
        for k in range(5):
            x = -0.68 + k * 0.34; px, py = R(x, 0.18); q = r * 0.2
            d.ellipse([px - q, py - q, px + q, py + q], fill=K((130, 210, 80)), outline=K((70, 150, 55)), width=lw)
            d.ellipse([px - q * 0.6, py - q * 0.65, px - q * 0.1, py - q * 0.15], fill=K((200, 240, 160)))
        back = [R(1.1 * math.cos(th), 0.15 - 0.3 * math.sin(th)) for th in [math.pi * k / 40 for k in range(41)]]
        d.line(back, fill=K((75, 160, 60)), width=int(lw * 2.2), joint="curve")
        d.line([R(1.08, 0.12), R(1.32, -0.2), R(1.25, -0.42)], fill=K((70, 140, 50)), width=int(r * 0.07), joint="curve")
    elif kind == "pepino":
        a = math.radians(-30); ca, sa = math.cos(a), math.sin(a)
        def R(x, y): return (c + r * (x * ca - y * sa), c + r * (x * sa + y * ca))
        pts = [R(1.1 * math.cos(th), 0.34 * math.sin(th)) for th in [2 * math.pi * k / 48 for k in range(48)]]
        d.polygon(pts, fill=K((60, 150, 60))); d.line(pts + [pts[0]], fill=K((35, 110, 40)), width=lw, joint="curve")
        d.line([R(-0.8, -0.16), R(0.7, -0.18)], fill=K((140, 210, 120)), width=int(r * 0.08))
        rn = random.Random(2)
        for _ in range(14):
            px, py = R(rn.uniform(-0.9, 0.9), rn.uniform(-0.2, 0.22)); q = r * 0.03
            d.ellipse([px - q, py - q, px + q, py + q], fill=K((170, 225, 150)))
        px, py = R(1.08, 0); d.ellipse([px - r * 0.06, py - r * 0.06, px + r * 0.06, py + r * 0.06], fill=K((120, 90, 40)))

# ---------- cosas con forma (episodio "más formas") ----------
SHAPEOBJ_SPRITES = {"libro", "huevo", "espejo", "senal", "galletar", "panal", "tuerca", "tableta", "almohada"}
def shapeobj_draw(d, kind, c, r, W, C, K):
    lw = max(2, int(W * 0.012))
    if kind == "libro":   # rectángulo: libro de cuentos con tapa y lomo
        d.rounded_rectangle([c - r * 1.1, c - r * 0.72, c + r * 1.1, c + r * 0.72], radius=int(r * 0.08), fill=K((250, 245, 230)))
        d.rounded_rectangle([c - r * 1.05, c - r * 0.8, c + r * 1.05, c + r * 0.66], radius=int(r * 0.1), fill=C("red"))
        d.rectangle([c - r * 1.05, c - r * 0.8, c - r * 0.82, c + r * 0.66], fill=K((190, 45, 55)))
        d.rounded_rectangle([c - r * 0.55, c - r * 0.5, c + r * 0.75, c - r * 0.05], radius=int(r * 0.08), fill=K((255, 236, 170)))
        d.polygon(star_pts(c + r * 0.1, c + r * 0.3, r * 0.26, r * 0.11), fill=K(COL["yellow"]))
        d.line([(c - r * 0.45, c - r * 0.28), (c + r * 0.62, c - r * 0.28)], fill=K((200, 150, 80)), width=lw * 2)
    elif kind == "huevo":   # óvalo
        d.ellipse([c - r * 0.72, c - r * 1.05, c + r * 0.72, c + r * 1.0], fill=K((255, 248, 232)), outline=K((225, 205, 175)), width=lw * 2)
        d.arc([c - r * 0.5, c - r * 0.8, c + r * 0.5, c + r * 0.6], 200, 245, fill=(255, 255, 255), width=lw * 3)
        for (x, y) in ((0.25, 0.3), (-0.3, 0.45), (0.1, -0.35)):
            d.ellipse([c + r * x - r * 0.05, c + r * y - r * 0.05, c + r * x + r * 0.05, c + r * y + r * 0.05], fill=K((230, 210, 180)))
    elif kind == "espejo":  # óvalo con marco y mango
        d.rounded_rectangle([c - r * 0.13, c + r * 0.65, c + r * 0.13, c + r * 1.25], radius=int(r * 0.1), fill=C("pink"))
        d.ellipse([c - r * 0.72, c - r * 1.15, c + r * 0.72, c + r * 0.82], fill=C("pink"))
        d.ellipse([c - r * 0.56, c - r * 0.98, c + r * 0.56, c + r * 0.66], fill=K((200, 235, 252)))
        d.line([(c - r * 0.3, c - r * 0.35), (c + r * 0.05, c - r * 0.72)], fill=(255, 255, 255), width=lw * 3)
        d.line([(c - r * 0.18, c - r * 0.05), (c + r * 0.22, c - r * 0.48)], fill=(255, 255, 255, 170), width=lw * 2)
    elif kind == "senal":   # rombo: cartel amarillo en un palo
        d.rectangle([c - r * 0.07, c + r * 0.3, c + r * 0.07, c + r * 1.3], fill=K((150, 155, 165)))
        pts = [(c, c - r * 1.15), (c + r * 0.85, c - r * 0.3), (c, c + r * 0.55), (c - r * 0.85, c - r * 0.3)]
        d.polygon(pts, fill=K((40, 40, 50)))
        pin = [(c, c - r * 1.0), (c + r * 0.7, c - r * 0.3), (c, c + r * 0.4), (c - r * 0.7, c - r * 0.3)]
        d.polygon(pin, fill=C("yellow"))
        d.rounded_rectangle([c - r * 0.08, c - r * 0.72, c + r * 0.08, c - r * 0.12], radius=int(r * 0.06), fill=K((40, 40, 50)))   # "!"
        d.ellipse([c - r * 0.09, c - r * 0.04, c + r * 0.09, c + r * 0.14], fill=K((40, 40, 50)))
    elif kind == "galletar":   # rombo: galleta con chispitas
        pts = [(c, c - r * 1.1), (c + r * 0.85, c), (c, c + r * 1.1), (c - r * 0.85, c)]
        d.polygon(pts, fill=K((215, 160, 90)))
        pin = [(c, c - r * 0.85), (c + r * 0.64, c), (c, c + r * 0.85), (c - r * 0.64, c)]
        d.polygon(pin, fill=C("pink"))
        rn = random.Random(7)
        for _ in range(10):
            x, y = rn.uniform(-0.3, 0.3), rn.uniform(-0.45, 0.45)
            if abs(x) / 0.64 + abs(y) / 0.85 > 0.8: continue
            d.ellipse([c + r * x - r * 0.05, c + r * y - r * 0.05, c + r * x + r * 0.05, c + r * y + r * 0.05], fill=K(rn.choice([COL["yellow"], COL["cyan"], (255, 255, 255)])))
    elif kind in ("panal", "tuerca"):
        def hexp(x, y, rr): return [(x + rr * math.cos(math.radians(a)), y + rr * math.sin(math.radians(a))) for a in (0, 60, 120, 180, 240, 300)]
        if kind == "panal":   # celditas de panal con miel
            hr = r * 0.42; dx = hr * 1.5; dy = hr * math.sqrt(3) / 2
            cells = [(0, 0), (-dx, -dy), (dx, -dy), (-dx, dy), (dx, dy), (0, -2 * dy), (0, 2 * dy)]
            for k, (x, y) in enumerate(cells):
                d.polygon(hexp(c + x, c + y, hr), fill=K((235, 160, 30)))
                d.polygon(hexp(c + x, c + y, hr * 0.78), fill=K((255, 205, 60)) if k % 3 else K((255, 225, 120)))
                if k in (0, 4): d.ellipse([c + x - hr * 0.2, c + y - hr * 0.35, c + x + hr * 0.05, c + y - hr * 0.1], fill=(255, 255, 255, 170))
        else:   # tuerca gris con agujero
            d.polygon(hexp(c, c, r * 1.05), fill=K((150, 160, 175)))
            d.polygon(hexp(c, c, r * 0.88), fill=K((185, 195, 210)))
            d.ellipse([c - r * 0.42, c - r * 0.42, c + r * 0.42, c + r * 0.42], fill=K((120, 128, 140)))
            d.ellipse([c - r * 0.32, c - r * 0.32, c + r * 0.32, c + r * 0.32], fill=(0, 0, 0, 0))
    elif kind == "tableta":   # rectángulo: pizarra con dibujito
        d.rounded_rectangle([c - r * 1.12, c - r * 0.75, c + r * 1.12, c + r * 0.75], radius=int(r * 0.08), fill=K((160, 100, 55)))
        d.rectangle([c - r * 0.98, c - r * 0.61, c + r * 0.98, c + r * 0.61], fill=K((50, 110, 80)))
        d.line([(c - r * 0.7, c + r * 0.2), (c - r * 0.35, c - r * 0.3), (c, c + r * 0.2)], fill=(255, 255, 255), width=lw * 2)
        d.ellipse([c + r * 0.25, c - r * 0.3, c + r * 0.75, c + r * 0.2], outline=(255, 255, 255), width=lw * 2)
    elif kind == "almohada":
        d.rounded_rectangle([c - r * 1.1, c - r * 0.6, c + r * 1.1, c + r * 0.6], radius=int(r * 0.35), fill=C("cyan"))
        for k in range(-2, 3):
            d.ellipse([c + k * r * 0.4 - r * 0.07, c - r * 0.07, c + k * r * 0.4 + r * 0.07, c + r * 0.07], fill=(255, 255, 255, 200))

# ---------- partes del cuerpo (episodio 2026-12-29) ----------
# cu_cara (cara completa), cu_cara_sin<parte>, capas de la cara que encajan exactas al mismo tamaño y posición:
# cu_cabeza, cu_p_ojos, cu_p_nariz, cu_p_boca, cu_p_orejas, cu_p_pelo; partes sueltas grandes: cu_ojo, cu_nariz, cu_boca, cu_oreja, cu_mano, cu_pie; cu_nene (cuerpo entero)
CU_SKIN = (244, 192, 150); CU_SKD = (214, 150, 112); CU_HAIR = (118, 70, 38); CU_LIP = (236, 92, 112)
CU_PARTS = ("cabeza", "ojos", "nariz", "boca", "orejas", "pelo")
def cu_face(d, cx, cy, R, parts, K):
    lw = max(2, int(R * 0.035))
    if "orejas" in parts:
        for s in (-1, 1):
            x = cx + s * R * 0.86; y = cy + R * 0.08
            d.ellipse([x - R * 0.2, y - R * 0.27, x + R * 0.2, y + R * 0.27], fill=K(CU_SKIN), outline=K(CU_SKD), width=lw)
            d.ellipse([x - R * 0.1 + s * R * 0.02, y - R * 0.15, x + R * 0.1 + s * R * 0.02, y + R * 0.15], fill=K(CU_SKD))
    if "cabeza" in parts:
        d.ellipse([cx - R * 0.82, cy - R * 0.86, cx + R * 0.82, cy + R * 0.86], fill=K(CU_SKIN), outline=K(CU_SKD), width=lw)
        for s in (-1, 1):
            x = cx + s * R * 0.5; y = cy + R * 0.32
            d.ellipse([x - R * 0.14, y - R * 0.09, x + R * 0.14, y + R * 0.09], fill=K((255, 150, 160)))
    if "pelo" in parts:
        d.chord([cx - R * 0.88, cy - R * 0.94, cx + R * 0.88, cy - R * 0.02], 180, 360, fill=K(CU_HAIR))
        for x in (-0.6, -0.3, 0.0, 0.3, 0.6):
            d.ellipse([cx + R * (x - 0.17), cy - R * 0.62, cx + R * (x + 0.17), cy - R * 0.32], fill=K(CU_HAIR))
        d.ellipse([cx - R * 0.08, cy - R * 1.08, cx + R * 0.22, cy - R * 0.8], fill=K(CU_HAIR))
        d.arc([cx - R * 0.55, cy - R * 0.85, cx + R * 0.2, cy - R * 0.45], 200, 260, fill=K((170, 115, 75)), width=lw * 2)
    if "ojos" in parts:
        for s in (-1, 1):
            x = cx + s * R * 0.3; y = cy + R * 0.0
            d.ellipse([x - R * 0.15, y - R * 0.18, x + R * 0.15, y + R * 0.18], fill=(255, 255, 255), outline=K(COL["dark"]), width=lw)
            d.ellipse([x - R * 0.09, y - R * 0.07, x + R * 0.09, y + R * 0.13], fill=K(COL["dark"]))
            d.ellipse([x - R * 0.03, y - R * 0.04, x + R * 0.03, y + R * 0.02], fill=(255, 255, 255))
    if "nariz" in parts:
        y = cy + R * 0.25
        d.ellipse([cx - R * 0.13, y - R * 0.1, cx + R * 0.13, y + R * 0.1], fill=K(CU_SKD))
        d.ellipse([cx - R * 0.07, y - R * 0.07, cx + R * 0.01, y - R * 0.01], fill=K((255, 222, 196)))
    if "boca" in parts:
        y = cy + R * 0.42
        d.chord([cx - R * 0.26, y - R * 0.12, cx + R * 0.26, y + R * 0.22], 0, 180, fill=K((150, 35, 55)))
        d.chord([cx - R * 0.14, y + R * 0.06, cx + R * 0.14, y + R * 0.26], 180, 360, fill=K((255, 130, 150)))
        d.rectangle([cx - R * 0.2, y + R * 0.05, cx + R * 0.2, y + R * 0.09], fill=(255, 255, 255))
        d.arc([cx - R * 0.26, y - R * 0.12, cx + R * 0.26, y + R * 0.22], 0, 180, fill=K(CU_LIP), width=lw * 2)

def body_draw(d, kind, c, r, W, C, K):
    lw = max(2, int(W * 0.012))
    if kind == "cu_cara": cu_face(d, c, c, r, CU_PARTS, K)
    elif kind.startswith("cu_cara_sin"): cu_face(d, c, c, r, [p for p in CU_PARTS if p != kind[11:]], K)
    elif kind == "cu_cabeza": cu_face(d, c, c, r, ("cabeza",), K)
    elif kind.startswith("cu_p_"): cu_face(d, c, c, r, (kind[5:],), K)
    elif kind == "cu_ojo":
        d.arc([c - r * 0.9, c - r * 1.15, c + r * 0.9, c - r * 0.55], 205, 335, fill=K(CU_HAIR), width=int(r * 0.12))
        for k in range(5):
            a = math.radians(205 + k * 32.5); x0, y0 = c + r * 1.0 * math.cos(a), c + r * 0.62 * math.sin(a)
            d.line([(x0, y0), (x0 + r * 0.16 * math.cos(a), y0 + r * 0.2 * math.sin(a) - r * 0.05)], fill=K(COL["dark"]), width=int(r * 0.07))
        d.ellipse([c - r * 1.0, c - r * 0.62, c + r * 1.0, c + r * 0.62], fill=(255, 255, 255), outline=K(COL["dark"]), width=lw * 2)
        d.ellipse([c - r * 0.45, c - r * 0.45, c + r * 0.45, c + r * 0.45], fill=K((90, 160, 90)))
        d.ellipse([c - r * 0.22, c - r * 0.22, c + r * 0.22, c + r * 0.22], fill=K(COL["dark"]))
        d.ellipse([c - r * 0.3, c - r * 0.32, c - r * 0.08, c - r * 0.1], fill=(255, 255, 255))
        d.ellipse([c + r * 0.12, c + r * 0.1, c + r * 0.22, c + r * 0.2], fill=(255, 255, 255, 200))
    elif kind == "cu_nariz":
        d.ellipse([c - r * 1.0, c - r * 0.75, c + r * 1.0, c + r * 0.85], fill=K((255, 214, 120)))   # fondo redondo para que se lea
        for s in (-1, 1): d.ellipse([c + s * r * 0.45 - r * 0.32, c - r * 0.05, c + s * r * 0.45 + r * 0.32, c + r * 0.55], fill=K(CU_SKIN), outline=K(CU_SKD), width=lw)
        d.polygon([(c - r * 0.3, c - r * 0.5), (c + r * 0.3, c - r * 0.5), (c + r * 0.5, c + r * 0.2), (c - r * 0.5, c + r * 0.2)], fill=K(CU_SKIN))
        d.ellipse([c - r * 0.3, c - r * 0.65, c + r * 0.3, c - r * 0.35], fill=K(CU_SKIN))
        d.ellipse([c - r * 0.48, c - r * 0.25, c + r * 0.48, c + r * 0.65], fill=K(CU_SKIN), outline=K(CU_SKD), width=lw)
        d.rectangle([c - r * 0.3, c - r * 0.5, c + r * 0.3, c - r * 0.1], fill=K(CU_SKIN))
        for s in (-1, 1): d.ellipse([c + s * r * 0.3 - r * 0.12, c + r * 0.38, c + s * r * 0.3 + r * 0.12, c + r * 0.56], fill=K((150, 85, 60)))
        d.ellipse([c - r * 0.25, c - r * 0.12, c - r * 0.02, c + r * 0.1], fill=(255, 235, 215, 220))
    elif kind == "cu_boca":
        d.chord([c - r * 1.05, c - r * 0.75, c + r * 1.05, c + r * 0.95], 0, 180, fill=K(CU_LIP))
        d.rounded_rectangle([c - r * 1.05, c - r * 0.06, c + r * 1.05, c + r * 0.2], radius=int(r * 0.12), fill=K(CU_LIP))
        d.ellipse([c - r * 0.75, c - r * 0.25, c - r * 0.0, c + r * 0.12], fill=K(CU_LIP)); d.ellipse([c + r * 0.0, c - r * 0.25, c + r * 0.75, c + r * 0.12], fill=K(CU_LIP))
        d.chord([c - r * 0.85, c - r * 0.5, c + r * 0.85, c + r * 0.76], 0, 180, fill=K((130, 30, 50)))
        d.rounded_rectangle([c - r * 0.62, c + r * 0.13, c + r * 0.62, c + r * 0.3], radius=int(r * 0.05), fill=(255, 255, 255))
        d.chord([c - r * 0.42, c + r * 0.38, c + r * 0.42, c + r * 0.98], 180, 360, fill=K((255, 130, 150)))
        d.ellipse([c - r * 0.55, c - r * 0.2, c - r * 0.2, c - r * 0.08], fill=(255, 255, 255, 140))
    elif kind == "cu_oreja":
        d.ellipse([c - r * 0.62, c - r * 1.0, c + r * 0.62, c + r * 0.78], fill=K(CU_SKIN), outline=K(CU_SKD), width=lw * 2)
        d.ellipse([c - r * 0.25, c + r * 0.45, c + r * 0.35, c + r * 1.08], fill=K(CU_SKIN), outline=K(CU_SKD), width=lw * 2)
        d.ellipse([c - r * 0.55, c - r * 0.9, c + r * 0.55, c + r * 0.7], fill=K(CU_SKIN))
        d.ellipse([c - r * 0.34, c - r * 0.68, c + r * 0.4, c + r * 0.45], fill=K(CU_SKD))
        d.ellipse([c - r * 0.16, c - r * 0.48, c + r * 0.5, c + r * 0.3], fill=K(CU_SKIN))
        d.ellipse([c - r * 0.2, c + r * 0.05, c + r * 0.12, c + r * 0.35], fill=K(CU_SKD))
    elif kind == "cu_mano":
        for g, q in ((lw, K(CU_SKD)), (0, K(CU_SKIN))):
            for x, y in CU_FINGERS:
                d.rounded_rectangle([c + r * (x - 0.15) - g, c + r * y - g, c + r * (x + 0.15) + g, c + r * 0.2 + g], radius=int(r * 0.15), fill=q)
            d.line([(c - r * 0.4, c + r * 0.55), (c - r * 0.98, c - r * 0.05)], fill=q, width=int(r * 0.32 + 2 * g))
            d.ellipse([c - r * 1.14 - g, c - r * 0.21 - g, c - r * 0.82 + g, c + r * 0.11 + g], fill=q)
            d.rounded_rectangle([c - r * 0.7 - g, c - r * 0.3 - g, c + r * 0.72 + g, c + r * 1.05 + g], radius=int(r * 0.42), fill=q)
        for x, y in CU_FINGERS: d.ellipse([c + r * (x - 0.08), c + r * (y + 0.04), c + r * (x + 0.08), c + r * (y + 0.16)], fill=K((255, 225, 215)))
    elif kind == "cu_pie":
        d.ellipse([c - r * 0.58, c - r * 0.62, c + r * 0.58, c + r * 1.1], fill=K(CU_SKIN), outline=K(CU_SKD), width=lw)
        for (x, y, rr) in ((-0.34, -0.8, 0.22), (0.0, -0.9, 0.16), (0.24, -0.84, 0.14), (0.42, -0.72, 0.12), (0.56, -0.56, 0.1)):
            d.ellipse([c + r * (x - rr), c + r * (y - rr), c + r * (x + rr), c + r * (y + rr)], fill=K(CU_SKIN), outline=K(CU_SKD), width=lw)
            d.ellipse([c + r * (x - rr * 0.5), c + r * (y - rr * 0.6), c + r * (x + rr * 0.5), c + r * (y - rr * 0.0)], fill=K((255, 225, 215)))
        d.ellipse([c - r * 0.58, c - r * 0.62, c + r * 0.58, c + r * 1.1], outline=K(CU_SKD), width=lw)
        d.ellipse([c - r * 0.58 + lw, c - r * 0.62 + lw, c + r * 0.58 - lw, c + r * 1.1 - lw], fill=K(CU_SKIN))
        d.arc([c - r * 0.4, c - r * 0.1, c + r * 0.1, c + r * 0.8], 120, 240, fill=K(CU_SKD), width=lw)
    elif kind == "cu_nene":
        shirt = C("orange")
        hy = c - r * 0.82
        for s in (-1, 1):   # brazos y manos
            d.line([(c + s * r * 0.3, c - r * 0.25), (c + s * r * 0.78, c + r * 0.18)], fill=K(CU_SKIN), width=int(r * 0.16))
            d.line([(c + s * r * 0.3, c - r * 0.25), (c + s * r * 0.5, c - r * 0.06)], fill=shirt, width=int(r * 0.2))
            d.ellipse([c + s * r * 0.84 - r * 0.12, c + r * 0.12, c + s * r * 0.84 + r * 0.12, c + r * 0.36], fill=K(CU_SKIN))
        for s in (-1, 1):   # piernas y pies
            d.line([(c + s * r * 0.17, c + r * 0.4), (c + s * r * 0.2, c + r * 1.05)], fill=K(CU_SKIN), width=int(r * 0.17))
            d.ellipse([c + s * r * 0.2 - r * 0.2 + s * r * 0.06, c + r * 1.0, c + s * r * 0.2 + r * 0.2 + s * r * 0.06, c + r * 1.2], fill=K(COL["red"]))
        d.rounded_rectangle([c - r * 0.36, c + r * 0.25, c + r * 0.36, c + r * 0.62], radius=int(r * 0.1), fill=K(COL["blue"]))
        d.rounded_rectangle([c - r * 0.36, c - r * 0.34, c + r * 0.36, c + r * 0.4], radius=int(r * 0.18), fill=shirt)
        d.polygon(star_pts(c, c + r * 0.02, r * 0.14, r * 0.06), fill=K(COL["yellow"]))
        cu_face(d, c, hy, r * 0.5, CU_PARTS, K)
CU_FINGERS = ((-0.52, -0.95), (-0.18, -1.15), (0.16, -1.1), (0.48, -0.88))   # puntas de los dedos (x, y) en radios; pulgar en (-0.98, -0.05)

def obj_sprite(kind, size=220, color=None, gray=False, face=False):
    S = 4; W = size * S; im = Image.new("RGBA", (W, W), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    c = W / 2; r = W * 0.36 * {"hamaca": 0.95, "guitarra": 0.84, "trompeta": 0.94, "triangulom": 0.9}.get(kind, 1.0)   # que no toquen el borde
    if kind == "tambor" and getattr(_SC, "MUSIC", None) == "banda": kind = "tamborc"   # tambor con carita en el episodio de música
    if kind == "manzanar": kind = "manzana"; color = color or (230, 45, 55)
    def C(name): return (205, 205, 215) if gray else (color or COL[name])
    def K(rgb):   # color fijo; en gris, conserva la luminosidad para que se vean los detalles
        if not gray: return rgb
        a = rgb[3:] ; v = int(150 + 0.36 * (0.3 * rgb[0] + 0.59 * rgb[1] + 0.11 * rgb[2])); return (v, v, min(255, v + 8)) + tuple(a)
    ol = (0, 0, 0, 0)
    if kind in SHAPES:
        rr = r * 1.08; pts = shape_pts(kind, c, c, rr, 160)
        d.polygon(pts, fill=C(SHAPE_COL[kind]))
        d.line(pts + [pts[0], pts[1]], fill=(255, 255, 255), width=int(W * 0.035), joint="curve")
        if kind == "circulo": d.arc([c - rr * 0.72, c - rr * 0.72, c + rr * 0.72, c + rr * 0.72], 200, 250, fill=(255, 255, 255, 150), width=int(W * 0.03))
        if kind == "ovalo": d.arc([c - rr * 0.52, c - rr * 0.8, c + rr * 0.52, c + rr * 0.8], 200, 250, fill=(255, 255, 255, 150), width=int(W * 0.03))
        if face: shape_face(d, kind, c, rr, S)
    elif kind == "regalo":
        d.rectangle([c - r * 0.95, c - r * 0.55, c + r * 0.95, c + r * 1.2], fill=C("red"))
        d.rectangle([c - r * 1.05, c - r * 0.8, c + r * 1.05, c - r * 0.45], fill=_darker(color, 0.85) if color else (220, 50, 60))
        d.rectangle([c - r * 0.15, c - r * 0.8, c + r * 0.15, c + r * 1.2], fill=COL["yellow"])
        for sx in (-1, 1):
            d.ellipse([c + sx * r * 0.05 - r * 0.45 + (sx > 0) * r * 0.4, c - r * 1.25, c + sx * r * 0.05 + (sx > 0) * r * 0.4 - r * 0.05, c - r * 0.8], outline=COL["yellow"], width=int(W * 0.03))
    elif kind == "ventana":
        d.rectangle([c - r * 1.05, c - r * 1.05, c + r * 1.05, c + r * 1.05], fill=(255, 255, 255))
        d.rectangle([c - r * 0.88, c - r * 0.88, c + r * 0.88, c + r * 0.88], fill=C("cyan"))
        d.rectangle([c - r * 0.06, c - r * 0.9, c + r * 0.06, c + r * 0.9], fill=(255, 255, 255))
        d.rectangle([c - r * 0.9, c - r * 0.06, c + r * 0.9, c + r * 0.06], fill=(255, 255, 255))
        d.line([(c - r * 0.7, c - r * 0.2), (c - r * 0.25, c - r * 0.65)], fill=(255, 255, 255, 170), width=int(W * 0.025))
    elif kind == "bloque":
        d.rounded_rectangle([c - r, c - r, c + r, c + r], radius=int(r * 0.12), fill=C("orange"))
        d.rounded_rectangle([c - r * 0.7, c - r * 0.7, c + r * 0.7, c + r * 0.7], radius=int(r * 0.1), fill=(255, 190, 100))
        heart(d, c, c + r * 0.05, r * 0.38, COL["red"])
    elif kind == "gorro":
        d.polygon([(c, c - r * 1.15), (c + r * 0.85, c + r * 1.0), (c - r * 0.85, c + r * 1.0)], fill=C("purple"))
        for (x, y) in ((-0.15, -0.3), (0.2, 0.2), (-0.35, 0.55), (0.45, 0.75), (0.0, 0.7)):
            d.ellipse([c + r * x - r * 0.09, c + r * y - r * 0.09, c + r * x + r * 0.09, c + r * y + r * 0.09], fill=COL["yellow"])
        d.rounded_rectangle([c - r * 0.95, c + r * 0.92, c + r * 0.95, c + r * 1.15], radius=int(r * 0.1), fill=COL["pink"])
        d.ellipse([c - r * 0.2, c - r * 1.38, c + r * 0.2, c - r * 0.98], fill=COL["yellow"])
    elif kind == "sandia":
        d.polygon([(c - r * 1.1, c - r * 0.75), (c + r * 1.1, c - r * 0.75), (c, c + r * 1.2)], fill=(60, 160, 60))
        d.polygon([(c - r * 0.92, c - r * 0.6), (c + r * 0.92, c - r * 0.6), (c, c + r * 1.0)], fill=(235, 60, 80))
        d.rectangle([c - r * 1.1, c - r * 0.75, c + r * 1.1, c - r * 0.62], fill=(160, 220, 120))
        for (x, y) in ((-0.4, -0.3), (0.0, -0.2), (0.4, -0.3), (-0.15, 0.2), (0.18, 0.25), (0.0, 0.6)):
            d.ellipse([c + r * x - r * 0.05, c + r * y - r * 0.08, c + r * x + r * 0.05, c + r * y + r * 0.08], fill=COL["dark"])
    elif kind == "barco":
        d.polygon([(c - r * 1.1, c + r * 0.6), (c + r * 1.1, c + r * 0.6), (c + r * 0.75, c + r * 1.1), (c - r * 0.75, c + r * 1.1)], fill=COL["brown"])
        d.rectangle([c - r * 0.04, c - r * 1.2, c + r * 0.04, c + r * 0.6], fill=(110, 70, 40))
        d.polygon([(c + r * 0.08, c - r * 1.15), (c + r * 0.95, c + r * 0.45), (c + r * 0.08, c + r * 0.45)], fill=C("red"))
        d.polygon([(c - r * 0.08, c - r * 0.85), (c - r * 0.08, c + r * 0.45), (c - r * 0.75, c + r * 0.45)], fill=(255, 255, 255))
    elif kind == "estrellamar":
        pts = star_pts(c, c + r * 0.05, r * 1.15, r * 0.6)
        d.polygon(pts, fill=C("orange"))
        d.line(pts + [pts[0], pts[1]], fill=(240, 110, 30), width=int(W * 0.025), joint="curve")
        for i in range(5):
            a = math.radians(-90 + i * 72)
            for k in (0.35, 0.65):
                x, y = c + r * k * math.cos(a), c + r * 0.05 + r * k * math.sin(a)
                d.ellipse([x - r * 0.06, y - r * 0.06, x + r * 0.06, y + r * 0.06], fill=(255, 220, 150))
    elif kind == "varita":
        d.line([(c - r * 0.8, c + r * 1.2), (c + r * 0.2, c - r * 0.1)], fill=(150, 90, 200), width=int(W * 0.04))
        d.polygon(star_pts(c + r * 0.35, c - r * 0.35, r * 0.8, r * 0.34), fill=C("yellow"))
        for (x, y, s) in ((0.95, -1.0, 0.12), (-0.3, -0.95, 0.09), (1.1, 0.25, 0.08)):
            d.polygon(star_pts(c + r * x, c + r * y, r * s * 1.6, r * s * 0.5, n=4), fill=COL["yellow"])
    elif kind == "globoc":
        d.line([(c, c + r * 0.8), (c - r * 0.18, c + r * 1.2), (c + r * 0.12, c + r * 1.6)], fill=(110, 110, 125), width=int(W * 0.018))
        d.polygon([(c - r * 0.12, c + r * 0.9), (c + r * 0.12, c + r * 0.9), (c, c + r * 0.72)], fill=C("purple"))
        heart(d, c, c - r * 0.3, r * 0.95, C("purple"))
        d.ellipse([c - r * 0.6, c - r * 0.9, c - r * 0.35, c - r * 0.65], fill=(255, 255, 255, 150))
    elif kind == "galleta":
        heart(d, c, c, r * 1.1, C("orange") if color else (215, 160, 90))
        heart(d, c, c + r * 0.02, r * 0.82, COL["pink"])
        rn = random.Random(3)
        for _ in range(12):
            x, y = c + rn.uniform(-0.45, 0.45) * r, c + rn.uniform(-0.45, 0.35) * r
            d.ellipse([x - r * 0.04, y - r * 0.04, x + r * 0.04, y + r * 0.04], fill=rn.choice([COL["yellow"], COL["cyan"], (255, 255, 255)]))
    elif kind == "sol":
        for i in range(12):
            a = math.radians(i * 30)
            d.polygon([(c + r * 1.05 * math.cos(a - 0.12), c + r * 1.05 * math.sin(a - 0.12)), (c + r * 1.38 * math.cos(a), c + r * 1.38 * math.sin(a)),
                       (c + r * 1.05 * math.cos(a + 0.12), c + r * 1.05 * math.sin(a + 0.12))], fill=C("orange"))
        d.ellipse([c - r, c - r, c + r, c + r], fill=C("yellow"))
    elif kind == "pez":
        d.polygon([(c + r * 0.55, c), (c + r * 1.25, c - r * 0.6), (c + r * 1.25, c + r * 0.6)], fill=C("orange"))
        d.ellipse([c - r * 1.1, c - r * 0.7, c + r * 0.8, c + r * 0.7], fill=C("orange"))
        d.polygon([(c - r * 0.1, c - r * 0.6), (c + r * 0.35, c - r * 1.05), (c + r * 0.45, c - r * 0.5)], fill=C("orange"))
        d.ellipse([c - r * 0.75, c - r * 0.3, c - r * 0.45, c], fill=(255, 255, 255)); d.ellipse([c - r * 0.66, c - r * 0.22, c - r * 0.5, c - r * 0.06], fill=COL["dark"])
    elif kind == "globo":
        d.line([(c, c + r * 1.0), (c - r * 0.15, c + r * 1.35), (c + r * 0.1, c + r * 1.7)], fill=(120, 120, 130), width=int(W * 0.012))
        d.polygon([(c - r * 0.12, c + r * 1.05), (c + r * 0.12, c + r * 1.05), (c, c + r * 0.88)], fill=C("red"))
        d.ellipse([c - r * 0.82, c - r * 1.15, c + r * 0.82, c + r * 0.98], fill=C("red"))
        d.ellipse([c - r * 0.5, c - r * 0.85, c - r * 0.2, c - r * 0.4], fill=(255, 255, 255, 150))
    elif kind == "manzana":
        d.line([(c, c - r * 0.7), (c + r * 0.1, c - r * 1.1)], fill=COL["brown"], width=int(W * 0.03))
        d.ellipse([c + r * 0.08, c - r * 1.15, c + r * 0.6, c - r * 0.8], fill=(70, 160, 60) if not gray else (180, 180, 190))
        d.ellipse([c - r * 0.95, c - r * 0.75, c + r * 0.15, c + r * 0.95], fill=C("green"))
        d.ellipse([c - r * 0.15, c - r * 0.75, c + r * 0.95, c + r * 0.95], fill=C("green"))
        hc = C("green"); d.ellipse([c - r * 0.6, c - r * 0.45, c - r * 0.3, c - r * 0.05], fill=tuple(int(v + (255 - v) * 0.55) for v in hc[:3]))
    elif kind == "estrella":
        d.polygon(star_pts(c, c + r * 0.05, r * 1.15, r * 0.5), fill=C("purple"))
        d.ellipse([c - r * 0.3, c - r * 0.1, c - r * 0.12, c + r * 0.1], fill=COL["dark"]); d.ellipse([c + r * 0.12, c - r * 0.1, c + r * 0.3, c + r * 0.1], fill=COL["dark"])
    elif kind == "flor":
        d.rectangle([c - W * 0.012, c + r * 0.3, c + W * 0.012, c + r * 1.4], fill=(70, 160, 60))
        for i in range(6):
            a = math.radians(i * 60); px, py = c + r * 0.55 * math.cos(a), c - r * 0.1 + r * 0.55 * math.sin(a)
            d.ellipse([px - r * 0.42, py - r * 0.42, px + r * 0.42, py + r * 0.42], fill=C("pink"))
        d.ellipse([c - r * 0.35, c - r * 0.45, c + r * 0.35, c + r * 0.25], fill=COL["yellow"] if not gray else (230, 230, 235))
    elif kind == "burbuja":
        col = C("cyan")
        d.ellipse([c - r, c - r, c + r, c + r], fill=col + (90,), outline=col + (255,), width=int(W * 0.025))
        d.arc([c - r * 0.7, c - r * 0.7, c + r * 0.7, c + r * 0.7], 200, 260, fill=(255, 255, 255, 230), width=int(W * 0.03))
    elif kind == "pelota":
        d.ellipse([c - r, c - r, c + r, c + r], fill=C("blue"))
        d.arc([c - r * 1.6, c - r * 0.35, c + r * 0.4, c + r * 2.4], 270, 360, fill=(255, 255, 255), width=int(W * 0.04))
        d.arc([c - r * 0.4, c - r * 2.4, c + r * 1.6, c + r * 0.35], 90, 180, fill=(255, 255, 255), width=int(W * 0.04))
    elif kind == "nube":
        col = (250, 250, 255) if not gray else (205, 205, 215)
        for (x, y, rr) in ((-0.55, 0.15, 0.5), (0, -0.2, 0.62), (0.55, 0.12, 0.5), (0.25, 0.3, 0.42), (-0.25, 0.32, 0.42)):
            d.ellipse([c + r * x - r * rr, c + r * y - r * rr, c + r * x + r * rr, c + r * y + r * rr], fill=col)
    elif kind == "corazon":
        heart(d, c, c, r * 1.05, C("red"))
        d.ellipse([c - r * 0.65, c - r * 0.6, c - r * 0.35, c - r * 0.3], fill=(255, 255, 255, 150))
    elif kind in ANIMALS:
        animal_face(d, kind, c, r, W, C)
    elif kind == "granero":
        granero(d, c, r, W)
    elif kind in JUNGLE:
        jungle_face(d, kind, c, r, W, C, K)
    elif kind in FRUITS:
        fruit_draw(d, kind, c, r, W, K)
    elif kind.startswith("N_"):   # disco con número (miniatura / carteles): N_11, N_20...
        n_ = int(kind[2:]); col = RAINBOW[(n_ - 1) % 10] if n_ > 0 else COL["red"]; rr = r * 1.25
        d.ellipse([c - rr + W * 0.02, c - rr + W * 0.03, c + rr + W * 0.02, c + rr + W * 0.03], fill=(40, 40, 60, 110))
        d.ellipse([c - rr, c - rr, c + rr, c + rr], fill=col, outline=(255, 255, 255), width=int(W * 0.04))
        d.text((c, c + W * 0.01), str(n_), font=font(rr * (1.3 if n_ < 10 else 1.12)), fill=(255, 255, 255), anchor="mm",
               stroke_width=int(W * 0.025), stroke_fill=COL["dark"])
    elif kind.startswith("L_"):
        letter_draw(im, kind[2:], W, K)
    elif kind in VOWEL_OBJS:
        vowel_obj_draw(im, d, kind, c, r, W, K)
    elif kind.startswith("M_"):   # mancha de pintura con carita: M_red, M_blue, M_white...
        cn = kind[2:]; base = (205, 205, 215) if gray else (color or (COL[cn] if cn != "white" else (250, 250, 252)))
        mancha(d, c, r, W, base[:3])
    elif kind == "gota":
        col = C("blue")
        d.polygon([(c, c - r * 1.25), (c + r * 0.62, c + r * 0.05), (c - r * 0.62, c + r * 0.05)], fill=col)
        d.ellipse([c - r * 0.78, c - r * 0.45, c + r * 0.78, c + r * 1.1], fill=col)
        d.ellipse([c - r * 0.45, c - r * 0.2, c - r * 0.18, c + r * 0.25], fill=(255, 255, 255, 170))
        _eyes(d, c + r * 0.05, c + r * 0.35, r * 0.75); d.arc([c - r * 0.22, c + r * 0.45, c + r * 0.32, c + r * 0.85], 20, 160, fill=COL["dark"], width=int(W * 0.018))
    elif kind == "cohete":
        d.polygon([(c, c - r * 1.4), (c - r * 0.45, c - r * 0.5), (c + r * 0.45, c - r * 0.5)], fill=COL["red"])
        d.rounded_rectangle([c - r * 0.45, c - r * 0.6, c + r * 0.45, c + r * 0.9], radius=int(r * 0.2), fill=(240, 240, 248))
        d.ellipse([c - r * 0.22, c - r * 0.3, c + r * 0.22, c + r * 0.14], fill=COL["cyan"], outline=COL["blue"], width=int(W * 0.015))
        d.polygon([(c - r * 0.45, c + r * 0.3), (c - r * 0.85, c + r * 1.0), (c - r * 0.45, c + r * 0.9)], fill=COL["red"])
        d.polygon([(c + r * 0.45, c + r * 0.3), (c + r * 0.85, c + r * 1.0), (c + r * 0.45, c + r * 0.9)], fill=COL["red"])
    elif kind == "calcetin":   # calcetín (de a pares)
        col = C("red"); lt = (255, 255, 255, 255) if not gray else (235, 235, 240)
        d.rounded_rectangle([c - r * 0.62, c - r * 1.1, c + r * 0.12, c + r * 0.5], radius=int(r * 0.22), fill=col)
        d.rounded_rectangle([c - r * 0.62, c + r * 0.02, c + r * 1.1, c + r * 0.78], radius=int(r * 0.38), fill=col)
        d.pieslice([c + r * 0.55, c + r * 0.02, c + r * 1.1, c + r * 0.78], -90, 90, fill=lt)
        d.pieslice([c - r * 0.62, c + r * 0.02, c - r * 0.02, c + r * 0.78], 90, 180, fill=lt)
        for yy in (-0.55, -0.25):
            d.rectangle([c - r * 0.62, c + r * yy, c + r * 0.12, c + r * (yy + 0.13)], fill=lt)
        d.rounded_rectangle([c - r * 0.7, c - r * 1.22, c + r * 0.2, c - r * 0.88], radius=int(r * 0.12), fill=lt)
    elif kind == "guante":   # guante de lana (mitón)
        col = C("blue"); lt = (255, 255, 255) if not gray else (235, 235, 240)
        d.ellipse([c - r * 1.02, c - r * 0.42, c - r * 0.38, c + r * 0.22], fill=col)
        d.rounded_rectangle([c - r * 0.62, c - r * 1.1, c + r * 0.62, c + r * 0.7], radius=int(r * 0.6), fill=col)
        heart(d, c, c - r * 0.25, r * 0.28, lt)
        d.rounded_rectangle([c - r * 0.7, c + r * 0.55, c + r * 0.7, c + r * 1.15], radius=int(r * 0.14), fill=lt)
        for k in range(5):
            x = c - r * 0.5 + k * r * 0.25
            d.line([(x, c + r * 0.62), (x, c + r * 1.08)], fill=K((210, 210, 225)), width=max(2, int(W * 0.012)))
    elif kind == "zapato":   # zapatilla de lado
        col = C("green"); lt = (255, 255, 255) if not gray else (235, 235, 240)
        d.rounded_rectangle([c - r * 1.12, c + r * 0.45, c + r * 1.18, c + r * 0.8], radius=int(r * 0.16), fill=lt)
        d.rounded_rectangle([c - r * 1.05, c - r * 0.45, c + r * 0.15, c + r * 0.55], radius=int(r * 0.25), fill=col)
        d.ellipse([c - r * 0.5, c - r * 0.1, c + r * 1.18, c + r * 0.62], fill=col)
        d.pieslice([c + r * 0.5, c - r * 0.1, c + r * 1.18, c + r * 0.62], -70, 90, fill=lt)
        d.ellipse([c - r * 0.95, c - r * 0.6, c - r * 0.1, c - r * 0.3], fill=K((70, 60, 80)))
        for k in range(3):
            x = c - r * 0.05 + k * r * 0.2
            d.line([(x - r * 0.12, c - r * 0.25 + k * r * 0.1), (x + r * 0.12, c - r * 0.05 + k * r * 0.1)], fill=lt, width=max(2, int(W * 0.02)))
        d.rectangle([c - r * 1.0, c + r * 0.1, c - r * 0.6, c + r * 0.2], fill=lt)
    elif kind == "cereza":   # par de cerezas
        col = C("red"); stem = K((90, 150, 50))
        d.line([(c - r * 0.5, c + r * 0.2), (c + r * 0.15, c - r * 0.95)], fill=stem, width=max(2, int(W * 0.028)))
        d.line([(c + r * 0.55, c + r * 0.3), (c + r * 0.15, c - r * 0.95)], fill=stem, width=max(2, int(W * 0.028)))
        _leaf(d, K, c + r * 0.5, c - r * 0.95, r * 0.42, r * 0.2, -25)
        for (x, y) in ((-0.5, 0.58), (0.55, 0.66)):
            d.ellipse([c + r * x - r * 0.48, c + r * y - r * 0.46, c + r * x + r * 0.48, c + r * y + r * 0.46], fill=col)
            d.ellipse([c + r * (x - 0.28), c + r * (y - 0.28), c + r * (x - 0.08), c + r * (y - 0.08)], fill=(255, 255, 255, 200) if not gray else (240, 240, 245))
    elif kind in LETTER_SPRITES:
        letter_sprite_draw(d, kind, c, r, W, C, K)
    elif kind in OPP_SPRITES:
        opp_sprite_draw(d, kind, c, r, W, C, K)
    elif kind in WEEK_SPRITES:
        week_sprite_draw(d, kind, c, r, W, C, K)
    elif kind in STORY_SPRITES:
        story_sprite_draw(d, kind, c, r, W, C, K)
    elif kind.startswith("emo_") or kind in EMO_SPRITES:
        emo_draw(d, kind, c, r, W, K)
    elif kind in VEHICLES:
        vehicle_draw(d, kind, c, r * 0.9, W, C, K)
    elif kind in WX_SPRITES:
        wx_draw(d, kind, c, r, W, C, K)
    elif kind.startswith("cal_"):   # hoja de calendario: cal_1..cal_7, cal_0 = '?'
        calendar_draw(d, int(kind[4:]), c, r, W)
    elif kind.startswith("mes_"):   # hoja de un mes: mes_1..mes_12, mes_0 = '?'
        month_cal_draw(d, int(kind[4:]), c, r * 0.95, W)
    elif kind in NAV_SPRITES:
        nav_draw(d, kind, c, r, W, C, K)
    elif kind in SEA_SPRITES:
        sea_draw(d, kind, c, r, W, C, K)
    elif kind in FOOD_SPRITES:
        food_sprite_draw(d, kind, c, r, W, C, K)
    elif kind in INSTR_SPRITES:
        instr_sprite_draw(im, d, kind, c, r, W, C, K)
    elif kind in BUG_SPRITES or kind.startswith("mariquita_"):
        bug_draw(d, kind, c, r, W, C, K)
    elif kind in PARK_SPRITES:
        park_draw(d, kind, c, r, W, C, K)
    elif kind in VEG_SPRITES:
        veg_draw(d, kind, c, r, W, C, K)
    elif kind in SHAPEOBJ_SPRITES:
        shapeobj_draw(d, kind, c, r, W, C, K)
    elif kind.startswith("cu_"):
        body_draw(d, kind, c, r, W, C, K)
    return im.resize((size, size), Image.LANCZOS)

KIND = {n: OBJS[n][0] for n in OBJS}
KIND_NAMES = {"sol", "pez", "globo", "manzana", "estrella", "flor", "burbuja", "pelota", "nube", "corazon"}
_sp = {}
def sprite(kind, size, color=None, gray=False, face=False):
    if isinstance(color, list): color = tuple(color)
    if kind == "columpiop":   # columpio con Coco sentado (miniatura y carteles)
        k = ("columpiop", size)
        if k not in _sp:
            im_ = sprite("columpio", size).copy(); lay = Image.new("RGBA", im_.size, (0, 0, 0, 0))
            hm = sprite("hamaca", int(size * 1.39)); py = size / 2 - 0.37 * size
            lay.paste(hm, (int(size / 2 - hm.width / 2), int(py - hm.height / 2)), hm); im_.alpha_composite(lay)
            paste_c(im_, sprite("pato", int(size * 0.36)), size / 2, py + 0.504 * size); _sp[k] = im_
        return _sp[k]
    if "@" in kind: kind, cn_ = kind.split("@"); color = color or COL[cn_]   # "estrella@yellow", "regalo@green"
    k = (kind, size, color, gray, face)
    if k not in _sp: _sp[k] = obj_sprite(kind, size, color, gray, face)
    return _sp[k]

# ---------- personajes ----------
def blink(t, seed):
    ph = (t + seed) % 3.4
    return ph < 0.13

def eye(d, x, y, rw, rh, lookx, closed):
    if closed:
        d.arc([x - rw, y - rh * 0.3, x + rw, y + rh * 0.9], 200, 340, fill=COL["dark"], width=int(rw * 0.28)); return
    d.ellipse([x - rw, y - rh, x + rw, y + rh], fill=(255, 255, 255), outline=COL["dark"], width=int(rw * 0.12))
    px = x + lookx * rw * 0.35
    d.ellipse([px - rw * 0.55, y - rh * 0.45, px + rw * 0.55, y + rh * 0.55], fill=COL["dark"])
    d.ellipse([px - rw * 0.15, y - rh * 0.35, px + rw * 0.18, y - rh * 0.02], fill=(255, 255, 255))

def draw_tula(t, talk, dance=0.0):
    S = 2; W, H = 760 * S, 560 * S; im = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    bob = math.sin(t * 2.2) * 6 * S + (abs(math.sin(t * 7)) * -40 * S * dance)
    cx, cy = 330 * S, 420 * S + bob
    # patas
    for lx in (-170, -70, 60, 150):
        step = math.sin(t * 9 + lx) * 10 * S * dance
        d.rounded_rectangle([cx + lx * S - 32 * S, cy - 10 * S + step, cx + lx * S + 32 * S, cy + 70 * S], radius=26 * S, fill=(128, 200, 90), outline=(80, 150, 60), width=5 * S)
    # cabeza y cuello
    hb = math.sin(t * 3) * 4 * S + (talk * 8 * S)
    hx, hy = cx + 255 * S, cy - 150 * S + hb
    d.rounded_rectangle([cx + 150 * S, cy - 120 * S, cx + 250 * S, cy - 20 * S], radius=40 * S, fill=(140, 208, 98))
    d.ellipse([hx - 105 * S, hy - 100 * S, hx + 105 * S, hy + 100 * S], fill=(140, 208, 98), outline=(80, 150, 60), width=6 * S)
    # caparazón
    d.pieslice([cx - 240 * S, cy - 260 * S, cx + 240 * S, cy + 80 * S], 180, 360, fill=(62, 160, 78), outline=(40, 115, 55), width=8 * S)
    d.rounded_rectangle([cx - 245 * S, cy - 105 * S, cx + 245 * S, cy - 60 * S], radius=22 * S, fill=(240, 200, 100), outline=(200, 160, 70), width=5 * S)
    for (px, py, rr) in ((-120, -150, 55), (0, -200, 60), (120, -150, 55), (-30, -125, 40), (60, -120, 35)):
        pts = [(cx + px * S + rr * S * math.cos(math.radians(a)), cy + py * S + rr * S * 0.8 * math.sin(math.radians(a))) for a in range(0, 360, 60)]
        d.polygon(pts, fill=(105, 195, 100))
    # cara
    closed = blink(t, 0.3)
    eye(d, hx - 30 * S, hy - 25 * S, 30 * S, 36 * S, 0.6, closed)
    eye(d, hx + 42 * S, hy - 25 * S, 30 * S, 36 * S, 0.6, closed)
    d.ellipse([hx - 85 * S, hy + 15 * S, hx - 45 * S, hy + 45 * S], fill=(255, 150, 160, 200))
    d.ellipse([hx + 60 * S, hy + 15 * S, hx + 100 * S, hy + 45 * S], fill=(255, 150, 160, 200))
    if talk > 0.08:
        oh = 10 * S + talk * 38 * S
        d.ellipse([hx - 30 * S, hy + 30 * S, hx + 40 * S, hy + 30 * S + oh], fill=(120, 30, 45))
        d.ellipse([hx - 14 * S, hy + 30 * S + oh * 0.5, hx + 24 * S, hy + 30 * S + oh], fill=(255, 120, 140))
    else:
        d.arc([hx - 30 * S, hy + 5 * S, hx + 40 * S, hy + 55 * S], 20, 160, fill=COL["dark"], width=7 * S)
    return im.resize((W // S, H // S), Image.LANCZOS)

def draw_pipo(t, talk, dance=0.0):
    S = 2; W, H = 520 * S, 520 * S; im = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    cx, cy = 260 * S, 270 * S + math.sin(t * 2.6) * 10 * S + abs(math.sin(t * 6)) * -30 * S * dance
    flap = math.sin(t * (22 if (talk > 0.08 or dance) else 5)) * (35 if (talk > 0.08 or dance) else 12)
    for side in (-1, 1):
        a = math.radians(flap * side)
        wx, wy = cx + side * 125 * S, cy + 5 * S
        pts = []
        for k in range(24):
            th = 2 * math.pi * k / 24; ex, ey = 70 * S * math.cos(th), 38 * S * math.sin(th)
            rx = ex * math.cos(a) - ey * math.sin(a); ry = ex * math.sin(a) + ey * math.cos(a)
            pts.append((wx + rx, wy + ry))
        d.polygon(pts, fill=(45, 140, 220))
    for k, ang in enumerate((-25, 0, 25)):
        a = math.radians(ang - 90); x2, y2 = cx + 150 * S * math.cos(a), cy + 150 * S * math.sin(a)
        d.ellipse([x2 - 18 * S, y2 - 30 * S, x2 + 18 * S, y2 + 30 * S], fill=(45, 140, 220))
    d.ellipse([cx - 125 * S, cy - 125 * S, cx + 125 * S, cy + 125 * S], fill=(80, 180, 255), outline=(45, 140, 220), width=7 * S)
    d.ellipse([cx - 80 * S, cy - 5 * S, cx + 80 * S, cy + 115 * S], fill=(210, 238, 255))
    for fx in (-35, 35):
        d.line([(cx + fx * S, cy + 120 * S), (cx + fx * S, cy + 160 * S)], fill=COL["orange"], width=9 * S)
        d.line([(cx + fx * S - 18 * S, cy + 165 * S), (cx + fx * S + 18 * S, cy + 165 * S)], fill=COL["orange"], width=9 * S)
    closed = blink(t, 1.7)
    eye(d, cx - 45 * S, cy - 40 * S, 28 * S, 34 * S, -0.6, closed)
    eye(d, cx + 25 * S, cy - 40 * S, 28 * S, 34 * S, -0.6, closed)
    d.ellipse([cx - 95 * S, cy - 5 * S, cx - 60 * S, cy + 22 * S], fill=(255, 150, 170, 200))
    d.ellipse([cx + 40 * S, cy - 5 * S, cx + 75 * S, cy + 22 * S], fill=(255, 150, 170, 200))
    op = talk * 26 * S if talk > 0.08 else 0
    bx, by = cx - 10 * S, cy + 12 * S
    d.polygon([(bx - 70 * S, by - 4 * S - op * 0.3), (bx + 10 * S, by - 24 * S), (bx + 10 * S, by + 2 * S)], fill=COL["orange"])
    d.polygon([(bx - 62 * S, by + 4 * S + op * 0.7), (bx + 10 * S, by + 4 * S), (bx + 6 * S, by + 24 * S + op * 0.4)], fill=(235, 125, 20))
    return im.resize((W // S, H // S), Image.LANCZOS)

# ---------- fondo ----------
class Scenery:
    def __init__(self, W, H):
        self.W, self.H = W, H; S = 2
        im = Image.new("RGB", (W * S, H * S)); d = ImageDraw.Draw(im)
        for y in range(H * S):
            k = y / (H * S); col = tuple(int(COL["sky1"][i] + (COL["sky2"][i] - COL["sky1"][i]) * k) for i in range(3))
            d.line([(0, y), (W * S, y)], fill=col)
        gy = H * S * (0.70 if W > H else 0.78)
        d.ellipse([-W * S * 0.3, gy - H * S * 0.10, W * S * 0.75, gy + H * S * 0.6], fill=COL["hill1"])
        d.ellipse([W * S * 0.35, gy - H * S * 0.07, W * S * 1.35, gy + H * S * 0.6], fill=(140, 214, 106))
        d.rectangle([0, gy + H * S * 0.08, W * S, H * S], fill=COL["hill2"])
        rnd = random.Random(4)
        for _ in range(int(W / 30)):
            x = rnd.uniform(0, W * S); y = rnd.uniform(gy + H * S * 0.1, H * S)
            c = rnd.choice([COL["yellow"], COL["pink"], (255, 255, 255), COL["purple"]])
            for a in range(5):
                ang = math.radians(a * 72); px, py = x + 9 * S * math.cos(ang), y + 9 * S * math.sin(ang)
                d.ellipse([px - 7 * S, py - 7 * S, px + 7 * S, py + 7 * S], fill=c)
            d.ellipse([x - 5 * S, y - 5 * S, x + 5 * S, y + 5 * S], fill=COL["yellow"] if c != COL["yellow"] else COL["orange"])
        self.base = im.resize((W, H), Image.LANCZOS).convert("RGBA")
        self.cloud = sprite("nube", 260)
        self.ground_y = gy / S
    def frame(self, t, night=0.0):
        im = self.base.copy()
        for i, (y, sp, sz) in enumerate(((0.10, 14, 1.0), (0.22, 9, 0.7), (0.06, 6, 0.55))):
            x = ((t * sp + i * 700) % (self.W + 400)) - 300
            c = self.cloud if sz == 1.0 else self.cloud.resize((int(260 * sz), int(260 * sz)))
            im.alpha_composite(c, (int(x), int(self.H * y)))
        if night > 0:
            ov = Image.new("RGBA", im.size, (30, 20, 80, int(150 * night))); im.alpha_composite(ov)
        return im

# ---------- dibujo de escena ----------
class Layout:
    def __init__(self, W, H):
        self.W, self.H = W, H; self.v = H > W
        if not self.v:
            self.stage = (470, 200, 1450, 780); self.tula = (-10, 520); self.pipo = (1440, 280); self.num_c = (960, 130)
        else:
            self.stage = (80, 520, 1000, 1220); self.tula = (-60, 1300); self.pipo = (600, 1180); self.num_c = (540, 400)

def grid_positions(n, box, size):
    x0, y0, x1, y1 = box
    rows = 1 if n <= 4 else 2 if n <= 10 else 3
    cols = math.ceil(n / rows)
    cw, ch = (x1 - x0) / cols, (y1 - y0) / rows
    pos = []
    for i in range(n):
        r, c = divmod(i, cols)
        cnt = cols if r < rows - 1 else n - cols * (rows - 1)
        off = (cols - cnt) * cw / 2
        pos.append((x0 + off + c * cw + cw / 2, y0 + r * ch + ch / 2))
    return pos

def paste_c(im, spr, cx, cy, scale=1.0, rot=0.0, alpha=1.0):
    if scale <= 0.01: return
    s = spr
    if abs(scale - 1) > 0.01: s = s.resize((max(1, int(s.width * scale)), max(1, int(s.height * scale))), Image.BILINEAR)
    if abs(rot) > 0.5: s = s.rotate(rot, resample=Image.BICUBIC, expand=True)
    if alpha < 0.999:
        a = s.getchannel("A").point(lambda v: int(v * alpha)); s = s.copy(); s.putalpha(a)
    im.alpha_composite(s, (int(cx - s.width / 2), int(cy - s.height / 2)))

def badge(d, x, y, txt, r=30, col=(255, 255, 255), tc=COL["dark"]):
    d.ellipse([x - r, y - r, x + r, y + r], fill=col, outline=COL["dark"], width=4)
    d.text((x, y + 1), txt, font=font(r * 1.15), fill=tc, anchor="mm")

def outlined(d, xy, text, f, fill, stroke=COL["dark"], sw=10, anchor="mm"):
    d.text(xy, text, font=f, fill=fill, anchor=anchor, stroke_width=sw, stroke_fill=stroke)

def numeral_disc(im, d, L, n, tt, word=True, cx=None, cy=None, r=110):
    cx = cx or L.num_c[0]; cy = cy or L.num_c[1]
    p = elastic(tt / 0.6)
    if p <= 0: return
    rr = r * p; col = RAINBOW[(n - 1) % 10] if n > 0 else COL["red"]
    d.ellipse([cx - rr, cy - rr, cx + rr, cy + rr], fill=col, outline=(255, 255, 255), width=10)
    outlined(d, (cx, cy + 4), str(n), font(rr * 1.25), (255, 255, 255), sw=int(6 * p))
    if word and tt > 0.25:
        a = ease((tt - 0.25) / 0.3)
        outlined(d, (cx, cy + r + 52), WORDS[n].upper(), font(70), (255, 255, 255), sw=9)

def big_word(d, L, word, ch, tt, y, size):
    """Palabra grande con la primera letra en el color de la vocal."""
    p = elastic(tt / 0.6)
    if p <= 0: return
    f = font(size * p); ws = [f.getlength(c) for c in word]; gap = 6 * p; tot = sum(ws) + gap * (len(word) - 1)
    x = L.W / 2 + 30 - tot / 2
    for k, c in enumerate(word):
        col = COL[VCOL.get(ch, "red")] if k == 0 else (255, 255, 255)
        outlined(d, (x + ws[k] / 2, y + math.sin(tt * 5 + k) * 6), c, f, col, sw=max(1, int(11 * p)))
        x += ws[k] + gap

ACC = {"Á": "A", "É": "E", "Í": "I", "Ó": "O", "Ú": "U"}
def syl_text(d, x, y, cons, vow, size, p, t):
    """Sílaba grande: consonante y vocal, cada una en su color (MA, PE...)."""
    if p <= 0: return
    f = font(max(1, size * p)); w1, w2 = f.getlength(cons), f.getlength(vow); gap = 10 * p; x0 = x - (w1 + w2 + gap) / 2
    outlined(d, (x0 + w1 / 2, y + math.sin(t * 5) * 6), cons, f, COL[VCOL.get(cons, "red")], sw=max(1, int(12 * p)))
    outlined(d, (x0 + w1 + gap + w2 / 2, y + math.sin(t * 5 + 1) * 6), vow, f, COL[VCOL.get(ACC.get(vow[0], vow[0]), "orange")], sw=max(1, int(12 * p)))

def qmark(d, L, t):
    y = L.num_c[1] + math.sin(t * 6) * 12
    outlined(d, (L.num_c[0], y), "?", font(200), COL["yellow"], sw=12)

def banner(d, L, text, tt, y=None, size=110, col=COL["yellow"]):
    p = elastic(tt / 0.6)
    if p <= 0: return
    y = y or (L.num_c[1] + 20)
    outlined(d, (L.W / 2, y), text, font(size * p), col, sw=int(12 * p))

def confetti(d, L, tt):
    rnd = random.Random(9)
    for i in range(120):
        x = rnd.uniform(0, L.W); sp = rnd.uniform(250, 520); y = -40 + tt * sp - rnd.uniform(0, 400)
        if y < -30 or y > L.H: continue
        c = RAINBOW[i % 10]; w = rnd.uniform(10, 20); a = tt * rnd.uniform(3, 8)
        x += math.sin(tt * 3 + i) * 30
        d.polygon([(x + w * math.cos(a), y + w * 0.5 * math.sin(a)), (x - w * math.cos(a), y - w * 0.5 * math.sin(a)),
                   (x - w * math.cos(a) + 6, y - w * 0.5 * math.sin(a) + 10), (x + w * math.cos(a) + 6, y + w * 0.5 * math.sin(a) + 10)], fill=c)

def notes(d, L, tt):
    for i in range(8):
        ph = (tt * 0.5 + i / 8) % 1
        x = L.W * (0.1 + 0.8 * ((i * 0.37) % 1)) + math.sin(tt * 2 + i) * 30; y = L.H * (0.85 - 0.7 * ph)
        c = RAINBOW[i]
        d.ellipse([x - 18, y - 13, x + 18, y + 13], fill=c); d.rectangle([x + 12, y - 70, x + 18, y], fill=c)
        d.polygon([(x + 18, y - 70), (x + 48, y - 55), (x + 18, y - 45)], fill=c)

def zone_panel(k, pw, ph):
    """Paneles del juego ¿por dónde va?: 0 tierra, 1 agua, 2 aire."""
    S = 2; W_, H_ = pw * S, ph * S
    im = Image.new("RGBA", (W_, H_), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    sky = (178, 224, 255) if k != 2 else (130, 200, 250)
    for y in range(H_):
        f = y / H_; d.line([(0, y), (W_, y)], fill=tuple(int(sky[i] + (235 - sky[i]) * f * (0.6 if k == 2 else 0.3)) for i in range(3)))
    if k == 0:
        d.rectangle([0, H_ * 0.55, W_, H_], fill=COL["hill1"])
        d.rectangle([0, H_ * 0.68, W_, H_ * 0.9], fill=(112, 112, 128))
        for x in range(0, W_, 70 * S): d.rectangle([x + 10 * S, H_ * 0.785, x + 50 * S, H_ * 0.8], fill=(255, 226, 90))
        for x in (0.15, 0.85):
            d.ellipse([W_ * x - 30 * S, H_ * 0.32, W_ * x + 30 * S, H_ * 0.52], fill=(80, 175, 70)); d.rectangle([W_ * x - 5 * S, H_ * 0.5, W_ * x + 5 * S, H_ * 0.58], fill=COL["brown"])
    elif k == 1:
        for j, (yy, col) in enumerate(((0.5, (100, 175, 240)), (0.64, (80, 160, 235)), (0.8, (60, 140, 225)))):
            pts = [(x, H_ * yy + 8 * S * math.sin(x / (22 * S) + j)) for x in range(0, W_ + 10, 10)]
            d.polygon(pts + [(W_, H_), (0, H_)], fill=col); d.line(pts, fill=(220, 242, 255), width=4 * S)
    else:
        cl = obj_sprite("nube", 140 * S)
        for (x, y, s) in ((0.25, 0.45, 0.9), (0.75, 0.7, 0.7), (0.65, 0.28, 0.55)):
            c2 = cl.resize((int(cl.width * s), int(cl.height * s)), Image.LANCZOS)
            im.alpha_composite(c2, (int(W_ * x - c2.width / 2), int(H_ * y - c2.height / 2)))
        d.ellipse([W_ * 0.78, H_ * 0.12 + 20 * S, W_ * 0.78 + 50 * S, H_ * 0.12 + 70 * S], fill=COL["yellow"])
    m = Image.new("L", (W_, H_), 0); ImageDraw.Draw(m).rounded_rectangle([0, 0, W_ - 1, H_ - 1], radius=28 * S, fill=255)
    a = Image.fromarray(np.minimum(np.array(im.getchannel("A")), np.array(m))); im.putalpha(m)
    return im.resize((pw, ph), Image.LANCZOS)

def home_panel(k, pw, ph):
    """Paneles del juego ¿dónde vive?: 0 granja, 1 mar, 2 selva."""
    S = 2; W_, H_ = pw * S, ph * S
    im = Image.new("RGBA", (W_, H_), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    if k == 1:
        top, bot = (110, 210, 235), (25, 110, 175)
    elif k == 2:
        top, bot = (170, 230, 190), (225, 245, 200)
    else:
        top, bot = (170, 222, 255), (235, 246, 255)
    for y in range(H_):
        f = y / H_; d.line([(0, y), (W_, y)], fill=tuple(int(top[i] + (bot[i] - top[i]) * f) for i in range(3)))
    if k == 0:   # granja: loma, granero y cerca
        d.ellipse([-W_ * 0.3, H_ * 0.62, W_ * 1.3, H_ * 1.5], fill=COL["hill1"])
        g = obj_sprite("granero", int(150 * S)); im.alpha_composite(g, (int(W_ * 0.27 - g.width / 2), int(H_ * 0.66 - g.height * 0.72)))
        fy = H_ * 0.8
        d.rectangle([0, fy - 6 * S, W_, fy], fill=(250, 240, 225)); d.rectangle([0, fy + 14 * S, W_, fy + 20 * S], fill=(250, 240, 225))
        for x in range(8 * S, W_, 34 * S):
            d.rounded_rectangle([x, fy - 26 * S, x + 12 * S, fy + 34 * S], radius=4 * S, fill=(255, 250, 240))
        d.ellipse([W_ * 0.78, H_ * 0.12 + 20 * S, W_ * 0.78 + 50 * S, H_ * 0.12 + 70 * S], fill=COL["yellow"])
    elif k == 1:   # mar: fondo con arena, algas y burbujas
        gy = H_ * 0.86
        pts = [(x, gy + 8 * S * math.sin(x / (40 * S))) for x in range(0, W_ + 10, 10)]
        d.polygon(pts + [(W_, H_), (0, H_)], fill=(244, 214, 150))
        a = obj_sprite("alga", int(120 * S))
        for x in (0.12, 0.9):
            im.alpha_composite(a, (int(W_ * x - a.width / 2), int(gy - a.height * 0.8)))
        rnd = random.Random(7)
        for _ in range(9):
            x = rnd.uniform(0.2, 0.8) * W_; y = rnd.uniform(0.2, 0.75) * H_; rr = rnd.uniform(5, 11) * S
            d.ellipse([x - rr, y - rr, x + rr, y + rr], outline=(230, 248, 255), width=2 * S)
    else:   # selva: palmeras, hojas grandes y suelo verde
        d.rectangle([0, H_ * 0.82, W_, H_], fill=(70, 150, 60))
        pm = obj_sprite("palmera", int(170 * S))
        for x, sc in ((0.13, 1.0), (0.88, 0.85)):
            p2 = pm.resize((int(pm.width * sc), int(pm.height * sc)), Image.LANCZOS)
            im.alpha_composite(p2, (int(W_ * x - p2.width / 2), int(H_ * 0.84 - p2.height * 0.92)))
        for (x, y, w, h, col) in ((0.3, 0.86, 70, 40, (60, 165, 70)), (0.62, 0.88, 80, 44, (45, 140, 60)), (0.95, 0.9, 60, 36, (80, 180, 80)), (0.02, 0.92, 60, 36, (55, 150, 65))):
            d.ellipse([W_ * x - w * S, H_ * y - h * S, W_ * x + w * S, H_ * y + h * S], fill=col)
        for (x, col) in ((0.45, (255, 90, 120)), (0.72, (255, 200, 60))):
            fx, fy_ = W_ * x, H_ * 0.8
            for j in range(5):
                an = math.radians(j * 72); d.ellipse([fx + 11 * S * math.cos(an) - 8 * S, fy_ + 11 * S * math.sin(an) - 8 * S, fx + 11 * S * math.cos(an) + 8 * S, fy_ + 11 * S * math.sin(an) + 8 * S], fill=col)
            d.ellipse([fx - 6 * S, fy_ - 6 * S, fx + 6 * S, fy_ + 6 * S], fill=(255, 240, 120))
    m = Image.new("L", (W_, H_), 0); ImageDraw.Draw(m).rounded_rectangle([0, 0, W_ - 1, H_ - 1], radius=28 * S, fill=255)
    im.putalpha(Image.fromarray(np.minimum(np.array(im.getchannel("A")), np.array(m))))
    return im.resize((pw, ph), Image.LANCZOS)

_wxc = {}
def _wx_cloud(size, shade):
    k = ("wxcloud", size, shade)
    if k not in _wxc:
        a = np.array(sprite("nube", size)).astype(np.float32); a[..., :3] *= shade
        _wxc[k] = Image.fromarray(a.clip(0, 255).astype(np.uint8), "RGBA")
    return _wxc[k]

WX_TINT = {"sol": (255, 205, 80, 50), "nublado": (120, 130, 155, 85), "lluvia": (70, 90, 140, 110), "tormenta": (45, 45, 90, 125),
           "viento": (205, 235, 255, 30), "nieve": (215, 232, 255, 80)}
def wx_fx(im, L, tipo, t, bt, b, ic):
    """Efectos del tiempo en toda la pantalla (debajo de Tula y Pipo)."""
    W, H = L.W, L.H; fin = clamp(bt / 0.8); fout = clamp((b["end"] - t) / 0.4); k_ = fin * fout
    tc = WX_TINT[tipo]
    lay = Image.new("RGBA", (W, H), tc[:3] + (int(tc[3] * k_),)); ld = ImageDraw.Draw(lay)
    rnd = random.Random(11)
    if tipo == "sol":   # rayos suaves que giran alrededor del sol
        for i in range(14):
            a0 = math.radians(i * (360 / 14) + t * 10); a1 = a0 + math.radians(9)
            ld.polygon([ic, (ic[0] + 2400 * math.cos(a0), ic[1] + 2400 * math.sin(a0)), (ic[0] + 2400 * math.cos(a1), ic[1] + 2400 * math.sin(a1))],
                       fill=(255, 245, 190, int(60 * k_)))
    if tipo == "nieve":   # la nieve cubre el piso poco a poco
        gy = H * (0.80 if not L.v else 0.84) - 30 * ease(bt / 3.0)
        pts = [(x, gy + 14 * math.sin(x / 95) + 8 * math.sin(x / 37)) for x in range(0, W + 20, 20)]
        ld.polygon(pts + [(W, H), (0, H)], fill=(250, 252, 255, int(255 * k_)))
        ld.line(pts, fill=(200, 222, 250, int(255 * k_)), width=6)
    im.alpha_composite(lay)
    # nubes que pasan
    if tipo in ("nublado", "lluvia", "tormenta"):
        shade = {"nublado": 0.86, "lluvia": 0.72, "tormenta": 0.5}[tipo]; nc = 6 if tipo == "nublado" else 7
        for i in range(nc):
            sz = int(rnd.uniform(330, 470)); sp = rnd.uniform(10, 22); x0 = rnd.uniform(0, W + 500)
            x = (x0 + t * sp) % (W + 500) - 400; y = rnd.uniform(-120, 60 if tipo != "nublado" else 140)
            if L.v: y = rnd.uniform(-100, 250)
            cl = _wx_cloud(sz, shade)
            if k_ < 0.999:
                cl = cl.copy(); cl.putalpha(cl.getchannel("A").point(lambda v: int(v * k_)))
            im.alpha_composite(cl, (int(x - sz / 2), int(y)))
    fx = Image.new("RGBA", (W, H), (0, 0, 0, 0)); fd = ImageDraw.Draw(fx); used = False
    if tipo in ("lluvia", "tormenta"):   # gotas que caen y salpican
        used = True; n = 150 if tipo == "lluvia" else 190
        for i in range(n):
            x0 = rnd.uniform(-100, W + 200); sp = rnd.uniform(950, 1350); ph = rnd.uniform(0, H + 200)
            y = (ph + t * sp) % (H + 200) - 100; x = x0 - 0.18 * y; ln = rnd.uniform(34, 56)
            fd.line([(x, y), (x - 0.18 * ln, y + ln)], fill=(205, 225, 255, int(200 * k_)), width=4)
        for j in range(16):
            x = rnd.uniform(0, W); y = rnd.uniform(H * 0.8, H * 0.98); ph = (t * 1.5 + rnd.random()) % 1; rr = 10 + ph * 42
            fd.ellipse([x - rr, y - rr * 0.32, x + rr, y + rr * 0.32], outline=(225, 238, 255, int(220 * (1 - ph) * k_)), width=3)
    elif tipo == "nieve":   # copos que bajan bailando
        used = True
        for i in range(120):
            x0 = rnd.uniform(0, W); sp = rnd.uniform(55, 140); ph = rnd.uniform(0, H + 60); rr = rnd.uniform(5, 13)
            y = (ph + t * sp) % (H + 60) - 30; x = x0 + math.sin(t * 1.3 + i) * 28
            fd.ellipse([x - rr, y - rr, x + rr, y + rr], fill=(255, 255, 255, int(235 * k_)))
    elif tipo == "viento":   # líneas de viento
        used = True
        for i in range(11):
            y = rnd.uniform(H * 0.08, H * 0.78); sp = rnd.uniform(650, 1050); ln = rnd.uniform(220, 420)
            x = (rnd.uniform(0, W + 900) + t * sp) % (W + 900) - 450
            pts = [(x + ln * j / 12, y + 16 * math.sin((x + ln * j / 12) / 110 + t * 3)) for j in range(13)]
            fd.line(pts, fill=(255, 255, 255, int(170 * k_)), width=7, joint="curve")
    if used: im.alpha_composite(fx)
    if tipo == "viento":   # hojas que vuelan
        for i in range(12):
            sz = int(rnd.uniform(70, 115)); col = rnd.choice([COL["orange"], COL["yellow"], (225, 80, 50), (120, 190, 70)])
            sp = rnd.uniform(380, 620); x = (rnd.uniform(0, W + 300) + t * sp) % (W + 300) - 150
            y = rnd.uniform(H * 0.1, H * 0.75) + 70 * math.sin(t * 2.2 + i * 1.7)
            paste_c(im, sprite("hoja", sz, col), x, y, k_, t * 220 * (1 if i % 2 else -1) + i * 40)
    if tipo == "tormenta" and b["sa"] is not None and 0 <= t - b["sa"] < 1.2:   # relámpago
        lt = t - b["sa"]; fl = max(0.0, 1 - lt / 0.14) + 0.75 * max(0.0, 1 - abs(lt - 0.38) / 0.12)
        if fl > 0.01:
            im.alpha_composite(Image.new("RGBA", (W, H), (255, 255, 240, int(150 * min(1, fl)))))
            dd = ImageDraw.Draw(im); bx = W * (0.66 if not L.v else 0.7)
            zz = [(bx, 60), (bx - 70, 260), (bx - 10, 260), (bx - 90, 520), (bx + 40, 230), (bx - 20, 230), (bx + 40, 60)]
            dd.polygon(zz, fill=(255, 240, 120), outline=(255, 255, 255))

# ---------- fondo del mar (bloques "sea" o con la acción ("sea", 1)) ----------
_seabg = {}
def sea_static(W, H):
    if (W, H) in _seabg: return _seabg[(W, H)]
    S = 2; im = Image.new("RGBA", (W * S, H * S)); d = ImageDraw.Draw(im)
    top, bot = (96, 208, 228), (22, 112, 168)
    for y in range(H * S):
        k = y / (H * S); d.line([(0, y), (W * S, y)], fill=tuple(int(top[i] + (bot[i] - top[i]) * k) for i in range(3)) + (255,))
    ray = Image.new("RGBA", (W * S, H * S), (0, 0, 0, 0)); rd = ImageDraw.Draw(ray)
    for i in range(7):
        x = W * S * (0.08 + i * 0.15); w = W * S * 0.05
        rd.polygon([(x - w * 0.5, 0), (x + w * 0.5, 0), (x + w * 2.2 - W * S * 0.12, H * S * 0.85), (x - w * 1.2 - W * S * 0.12, H * S * 0.85)], fill=(255, 255, 255, 26))
    im.alpha_composite(ray)
    gy = H * S * (0.86 if W > H else 0.9)
    pts = [(x, gy + 14 * S * math.sin(x / (90 * S)) + 7 * S * math.sin(x / (31 * S))) for x in range(0, W * S + 20, 20)]
    d.polygon(pts + [(W * S, H * S), (0, H * S)], fill=(244, 214, 150, 255))
    rnd = random.Random(21)
    for _ in range(70):
        x = rnd.uniform(0, W * S); y = rnd.uniform(gy + 20 * S, H * S); rr = rnd.uniform(2, 5) * S
        d.ellipse([x - rr, y - rr, x + rr, y + rr], fill=(222, 186, 120, 255))
    for (x, sz) in ((0.03, 1.0), (0.97, 0.9), (0.56, 0.5), (0.36, 0.45)):   # rocas
        rx, ry = W * S * x, gy + 10 * S
        d.ellipse([rx - 110 * S * sz, ry - 70 * S * sz, rx + 110 * S * sz, ry + 60 * S * sz], fill=(120, 130, 150, 255))
        d.ellipse([rx - 70 * S * sz, ry - 60 * S * sz, rx + 10 * S * sz, ry - 25 * S * sz], fill=(150, 160, 178, 255))
    for (x, sk, sz, col) in ((0.47, "concha", 70, (255, 160, 190)), (0.66, "estrellamar", 80, None), (0.2, "concha", 60, (255, 200, 120))):
        sp = obj_sprite(sk, sz * S, color=col); im.alpha_composite(sp, (int(W * S * x - sp.width / 2), int(gy + 18 * S - sp.height / 2)))
    _seabg[(W, H)] = im.resize((W, H), Image.LANCZOS)
    return _seabg[(W, H)]

def sea_on(i):
    return 0 <= i < len(BLOCKS) and (BLOCKS[i]["kind"] == "sea" or BLOCKS[i]["sea"] is not None)

def sea_fx(im, L, t, b):
    """Fondo del mar en toda la pantalla (debajo del contenido y de Tula y Pipo)."""
    i = b["idx"]; bt = t - b["start"]
    fin = 1.0 if sea_on(i - 1) else clamp(bt / 0.6); fout = 1.0 if sea_on(i + 1) else clamp((b["end"] - t) / 0.4)
    k_ = fin * fout
    if k_ <= 0.001: return im
    W, H = L.W, L.H; bg = sea_static(W, H)
    im = bg.copy() if k_ >= 0.999 else Image.blend(im, bg, k_)
    d = ImageDraw.Draw(im); rnd = random.Random(7)
    gy = H * (0.86 if not L.v else 0.9)
    for j, (x, h, col) in enumerate(((0.06, 0.34, (60, 170, 90)), (0.12, 0.26, (90, 195, 100)), (0.975, 0.22, (50, 160, 85)),
                                     (0.995, 0.15, (95, 200, 105)), (0.62, 0.18, (70, 180, 95)), (0.29, 0.2, (80, 185, 95)))):
        bx = W * x; hh = H * h * (1.0 if not L.v else 0.75); n = 14
        pts = [(bx + 26 * math.sin(t * 1.4 + j + s * 4.0) * s + 10 * math.sin(s * 9 + j), gy + 10 - hh * s) for s in [q / n for q in range(n + 1)]]
        for q in range(n):
            w = 30 - 20 * q / n
            d.line([pts[q], pts[q + 1]], fill=col + (int(255 * k_),), width=int(w))
            d.ellipse([pts[q][0] - w / 2, pts[q][1] - w / 2, pts[q][0] + w / 2, pts[q][1] + w / 2], fill=col + (int(255 * k_),))
    for j in range(3):   # pececitos lejanos
        sp = rnd.uniform(60, 110) * (1 if j % 2 else -1); y = H * rnd.uniform(0.12, 0.5)
        x = (rnd.uniform(0, W + 300) + t * sp) % (W + 300) - 150
        f = sprite("pez", 90, color=rnd.choice([COL["yellow"], COL["pink"], (255, 255, 255)]))
        if sp > 0: f = f.transpose(Image.FLIP_LEFT_RIGHT)
        paste_c(im, f, x, y + 12 * math.sin(t * 2 + j), 1.0, 0, alpha=0.55 * k_)
    d = ImageDraw.Draw(im)
    for j in range(36):   # burbujas que suben
        x0 = rnd.uniform(0, W); sp = rnd.uniform(60, 140); ph = rnd.uniform(0, H + 80); rr = rnd.uniform(6, 16)
        y = H + 40 - (ph + t * sp) % (H + 80); x = x0 + 14 * math.sin(t * 2 + j)
        d.ellipse([x - rr, y - rr, x + rr, y + rr], outline=(235, 250, 255, int(200 * k_)), width=3)
        d.ellipse([x - rr * 0.5, y - rr * 0.6, x - rr * 0.1, y - rr * 0.2], fill=(255, 255, 255, int(200 * k_)))
    return im

SEA_MOVE = {"pulpo": "bob", "medusa": "pulse", "cangrejo": "walk", "ballena": "swim", "delfin": "swim", "pez": "swim",
            "caballito": "bob", "estrellamar": "spin", "concha": "bob"}

BUG_MOVE = {"abeja": "fly", "mariposa": "flap", "luciernaga": "fly", "mariquita": "walk", "hormiga": "walk", "caracol": "slow", "lombriz": "wiggle", "grillo": "hop"}
_glow = {}
def glow_spr(size, col=(255, 236, 110)):
    """Halo suave (luciérnagas)."""
    k = (size, col)
    if k not in _glow:
        g = Image.new("RGBA", (size, size), (0, 0, 0, 0)); gd = ImageDraw.Draw(g)
        gd.ellipse([size * 0.25, size * 0.25, size * 0.75, size * 0.75], fill=col + (200,))
        _glow[k] = g.filter(ImageFilter.GaussianBlur(size * 0.12))
    return _glow[k]
_night = {}
def night_layer(W, H):
    """Cielo de noche: velo azul + estrellitas (escena de la luciérnaga)."""
    if (W, H) not in _night:
        ov = Image.new("RGBA", (W, H), (14, 18, 62, 190)); od = ImageDraw.Draw(ov); rnd = random.Random(12)
        for _ in range(60):
            x, y, q = rnd.uniform(0, W), rnd.uniform(0, H * 0.55), rnd.uniform(4, 10)
            od.polygon(star_pts(x, y, q * 1.5, q * 0.5, n=4), fill=(255, 246, 190, 255))
        od.ellipse([W * 0.08, H * 0.08, W * 0.08 + 130, H * 0.08 + 130], fill=(255, 246, 205, 255))
        od.ellipse([W * 0.08 + 40, H * 0.08 - 10, W * 0.08 + 170, H * 0.08 + 110], fill=(14, 18, 62, 190))
        _night[(W, H)] = ov
    return _night[(W, H)]

def draw_frame(L, scen, t):
    b = block_at(t); kind = b["kind"]; bt = t - b["start"]
    night = 0.0
    if kind == "count" and b["args"][0] == 5 and len(b["args"]) == 1: night = min(1, bt / 0.8) * 0.85 * min(1, max(0, (b["end"] - t) / 0.6))
    im = scen.frame(t, night) if b["bg"] is None else nav_bg(None, scen, L, t, b)
    if kind == "sea" or b["sea"] is not None: im = sea_fx(im, L, t, b)
    d = ImageDraw.Draw(im)
    who, env = speaking(t)
    danc = 1.0 if (kind == "dance" and b["dancing"] and t >= b["dancing"]) or kind in ("title", "end") else 0.0
    if kind in ("review", "sreview", "freview", "bowl", "lreview", "review20", "rainbow", "hop", "week", "day", "year", "month", "story", "share", "down") and b["confetti"] and t >= b["confetti"]: danc = 1.0
    if kind == "cmd" and b["rpops"] and t >= b["rpops"][0][1]: danc = 0.6
    if kind == "orch" and b["confetti"] and t >= b["confetti"]: danc = 1.0
    if kind == "oreview" and b["confetti"] and t >= b["confetti"]: danc = 1.0
    # ----- contenido -----
    if kind == "title" or kind == "end":
        txt1, txt2 = TITLE if kind == "title" else ("¡HASTA LA", "PRÓXIMA!")
        p = elastic(bt / 0.8)
        cy = L.H * (0.24 if not L.v else 0.2)
        fs = (140 if not L.v else 112) * p
        for row, (txt, off) in enumerate(((txt1, 0), (txt2, 4))):
            f = font(max(1, fs)); widths = [f.getlength(ch) for ch in txt]; tot = sum(widths) + 8 * (len(txt) - 1)
            x = L.W / 2 - tot / 2
            for k, ch in enumerate(txt):
                yy = cy + row * (170 if not L.v else 140) + math.sin(t * 5 + k + off) * 10
                outlined(d, (x + widths[k] / 2, yy), ch, f, RAINBOW[(k + off) % 10], sw=12)
                x += widths[k] + 8
        if kind == "title" and bt > 1.0:
            outlined(d, (L.W / 2, cy + (330 if not L.v else 290)), "con Tula y Pipo", font(64), (255, 255, 255), sw=9)
    elif kind == "hello":
        banner(d, L, "¡Hola!", bt, size=150)
    elif kind in ("count", "quiz"):
        n = b["args"][0]; ok = (b["args"][1] if len(b["args"]) > 1 else KIND[n]) if kind == "count" else b["args"][1]
        size = 300 if n <= 4 else 240 if n <= 8 else 210
        if ok in SHAPES: size = int(size * 0.8)
        if L.v: size = int(size * 0.85)
        spr = sprite(ok, size, color=(RAINBOW[0] if ok in MULTI else None))
        pos = grid_positions(n, L.stage if L.v or n not in (5, 6) else (600, 262, 1460, 770), size)   # 5 y 6: lejos de Tula y del número
        if kind == "count":
            shown = {i: tt for i, tt in b["pops"]}
        else:
            shown = {i + 1: (b["popall"] or 1e9) + i * 0.09 for i in range(n)} if b["popall"] else {}
        for i, (x, y) in enumerate(pos, 1):
            if i not in shown or t < shown[i]:
                if kind == "count" and bt > 0.6:
                    gs = sprite(ok, size, color=(RAINBOW[i - 1] if ok in MULTI else None))
                    paste_c(im, gs, x, y + math.sin(t * 2.5 + i) * 3, ease((bt - 0.6) / 0.5) * 0.9, 0, alpha=0.38)
                continue
            tt = t - shown[i]; sc = elastic(tt / 0.45)
            s2 = sprite(ok, size, color=RAINBOW[i - 1]) if ok in MULTI else spr
            wob = math.sin(t * 2.5 + i) * (6 if ok in ("globo", "burbuja", "nube", "pez") else 2)
            rot = math.sin(t * 2 + i) * (8 if ok in ("globo", "pez") else 3) + (t * 25 if ok == "sol" else 0)
            paste_c(im, s2, x, y + wob, sc, rot)
            if kind == "count":
                badge(d, x + size * 0.32, y - size * 0.38 + wob, str(i), r=int(30 * min(1, sc)) + 1)
        if q_on(b, t): qmark(d, L, t)
        if b["numeral"] and t >= b["numeral"][1]:
            if n in (5, 6) and not L.v: numeral_disc(im, d, L, b["numeral"][0], t - b["numeral"][1], cy=118, r=78)
            else: numeral_disc(im, d, L, b["numeral"][0], t - b["numeral"][1])
        elif kind == "count" and b["pops"]:
            last = max(i for i, tt in b["pops"] if tt <= t) if any(tt <= t for i, tt in b["pops"]) else 0
            if last: outlined(d, L.num_c, str(last), font(150), (255, 255, 255), sw=12)
    elif kind == "review":
        order = {i: k for k, (i, tt) in enumerate(b["rpops"])}   # ("scene", "review", "down"): en el orden en que aparecen
        for i, tt in b["rpops"]:
            if t < tt: continue
            cols = 5 if not L.v else 3
            r_, c_ = divmod(order[i] if (b["args"] and b["args"][0] == "down") else i - 1, cols)
            if not L.v: x, y = (L.W * (0.27 + 0.115 * c_), L.H * (0.28 + 0.25 * r_)) if (b["args"] and b["args"][0] == "down") else (L.W * (0.2 + 0.15 * c_), L.H * (0.28 + 0.30 * r_))
            else: x, y = L.W * (0.2 + 0.3 * c_), L.H * (0.24 + 0.16 * r_)
            numeral_disc(im, d, L, i, t - tt, word=False, cx=x, cy=y + math.sin(t * 4 + i) * 8, r=90 if not L.v else 85)
        if b["confetti"] and t >= b["confetti"]: confetti(d, L, t - b["confetti"])
    elif kind == "dance":
        banner(d, L, "¡A BAILAR!", bt, size=150, col=COL["pink"])
        if b["dancing"] and t >= b["dancing"]: notes(d, L, t - b["dancing"])
    elif kind == "quiz_intro":
        banner(d, L, "¡A JUGAR!", bt, size=150, col=COL["cyan"])
    elif kind == "missing_intro":
        banner(d, L, "¿QUÉ NÚMERO FALTA?", bt, size=110 if not L.v else 80, col=COL["purple"])
    elif kind == "missing":
        seq, miss = b["args"]; n = len(seq)
        if not (L.v and SHORT_TITLE):   # en el Short el título ya hace la pregunta
            outlined(d, (L.W / 2 + 20, L.num_c[1] - 10), "¿QUÉ NÚMERO FALTA?", font(96 if not L.v else 70), COL["purple"], sw=10)
        for k, v in enumerate(seq):
            if not L.v: x, y = L.W * (0.245 + 0.118 * k), L.H * 0.42
            else: x, y = L.W * (0.27 + 0.46 * (k % 2)), L.H * (0.31 + 0.20 * (k // 2))
            tt = bt - k * 0.25
            if tt < 0: continue
            if k == miss and not (b["fill"] and t >= b["fill"]):
                p = elastic(tt / 0.6); r = (95 if not L.v else 135) * p
                d.ellipse([x - r, y - r, x + r, y + r], fill=(200, 200, 215), outline=(255, 255, 255), width=10)
                outlined(d, (x, y + math.sin(t * 6) * 6), "?", font(r * 1.3), (255, 255, 255), sw=6)
            else:
                tt2 = (t - b["fill"]) if (k == miss) else tt
                numeral_disc(im, d, L, v, tt2, word=False, cx=x, cy=y, r=95 if not L.v else 135)
    elif kind == "sum_intro":
        banner(d, L, "¡A SUMAR!", bt, size=150, col=COL["green"])
    elif kind == "sum":
        a, bb = b["args"][:2]; c = a + bb; size = 210 if not L.v else 240
        spr = sprite(b["args"][2] if len(b["args"]) > 2 else "manzana", size)
        x0, y0, x1, y1 = L.stage
        if not L.v:
            boxA = (x0 - 60, y0 + 140, x0 + 360, y1 - 120); boxB = (x0 + 470, y0 + 140, x0 + 850, y1 - 120)
        else:   # vertical: dos grupos en tarjetas con un "+" grande entre ellos
            boxA = (x0 + 60, y0 + 20, x1 - 60, y0 + 300); boxB = (x0 + 60, y0 + 420, x1 - 60, y0 + 700)
            for tkey, box in (("sa", boxA), ("sb", boxB)):
                if b[tkey] and t >= b[tkey]:
                    p = ease((t - b[tkey]) / 0.35); bx0, by0, bx1, by1 = box; cy_ = (by0 + by1) / 2; hh = (by1 - by0) / 2 * p
                    d.rounded_rectangle([bx0, cy_ - hh, bx1, cy_ + hh], radius=40, fill=(236, 248, 255), outline=(255, 255, 255), width=8)
            if b["sb"] and t >= b["sb"]:
                outlined(d, (L.W / 2, (boxA[3] + boxB[1]) / 2 + 4), "+", font(max(8, 150 * elastic((t - b["sb"]) / 0.5))), COL["yellow"], sw=10)
        for tkey, box, nn in (("sa", boxA, a), ("sb", boxB, bb)):
            if b[tkey] and t >= b[tkey]:
                for k, (x, y) in enumerate(grid_positions(nn, box, size)):
                    paste_c(im, spr, x, y + math.sin(t * 2 + k) * 4, elastic((t - b[tkey] - k * 0.12) / 0.45))
        eq_y = L.num_c[1]
        parts = [str(a)]
        if b["sb"] and t >= b["sb"]: parts += ["+", str(bb)]
        if b["sc"] and t >= b["sc"]: parts += ["=", str(c)]
        elif L.v and q_on(b, t): parts += ["=", "?"]
        txt = " ".join(parts)
        outlined(d, (L.W / 2, eq_y), txt, font(150 if not L.v else 130), COL["yellow"] if not (b["sc"] and t >= b["sc"]) else COL["green"], sw=12)
        if not L.v and b["sb"] and t >= b["sb"]:
            outlined(d, ((boxA[2] + boxB[0]) / 2, (y0 + y1) / 2 + 40), "+", font(140), (255, 255, 255), sw=10)
        if q_on(b, t) and not L.v: outlined(d, (L.W / 2 + 300, eq_y), "?", font(170), COL["yellow"], sw=12)
    elif kind == "rocket":
        cur = None
        for i, tt in b["cd"]:
            if tt <= t: cur = (i, tt)
        rx, ry = L.W / 2, L.H * (0.48 if not L.v else 0.5)
        if b["launch"] and t >= b["launch"]:
            lt = t - b["launch"]; ry -= (lt ** 2) * 260
            for k in range(14):
                sx = rx + math.sin(k * 1.7 + lt * 9) * 40; sy = ry + 230 + k * 22
                rr = 30 + k * 4
                d.ellipse([sx - rr, sy - rr, sx + rr, sy + rr], fill=(255, 255, 255, 200) if k > 3 else COL["orange"])
        else:
            ry += math.sin(t * 30) * (2 if cur else 0)
        paste_c(im, sprite("cohete", 420), rx, ry)
        if cur and not (b["launch"] and t >= b["launch"] + 0.4):
            i, tt = cur
            numeral_disc(im, d, L, i if i > 0 else 0, t - tt, word=False, cx=L.W * (0.25 if not L.v else 0.5), cy=L.H * (0.3 if not L.v else 0.2), r=120)
        if b["launch"] and t >= b["launch"] + 0.4:
            banner(d, L, "¡DESPEGUE!", t - b["launch"] - 0.4, y=L.H * (0.3 if not L.v else 0.2), size=120, col=COL["red"])
    elif kind == "colors":
        n = b["args"][0]; ok = KIND[n]
        rev = b["reveal"] and t >= b["reveal"]
        spr = sprite(ok, 380, gray=not rev)
        paste_c(im, spr, L.W / 2, (L.stage[1] + L.stage[3]) / 2 + 20, elastic(bt / 0.5) * (1 + 0.08 * math.sin(t * 3)))
        if q_on(b, t): qmark(d, L, t)
        if rev:
            k, s, p, cs, cp = OBJS[n]; cw = cp if n != 1 else cs
            if len(b["args"]) > 1: cw = b["args"][1]   # texto opcional: ("scene", "colors", n, "ROJO")
            colc = {1: COL["yellow"], 4: COL["green"], 7: COL["cyan"], 8: COL["blue"]}.get(n, COL["yellow"])
            for pref, cn in (("amarill", "yellow"), ("verde", "green"), ("roj", "red"), ("azul", "blue"), ("celest", "cyan"),
                             ("morad", "purple"), ("rosad", "pink"), ("naranj", "orange")):
                if cw.lower().strip("¡! ").startswith(pref): colc = COL[cn]
            banner(d, L, cw.upper(), t - b["reveal"], size=130, col=colc)
    elif kind == "card":   # cartel de sección: ("scene", "card", "TEXTO", "color")
        txt = b["args"][0]; cn = b["args"][1] if len(b["args"]) > 1 else "yellow"
        big = 150 if len(txt) <= 11 else (115 if len(txt) <= 17 else 96) if not L.v else (80 if len(txt) <= 17 else 66)
        banner(d, L, txt, bt, y=L.H * (0.30 if not L.v else 0.27), size=big, col=COL[cn])
        if len(b["args"]) > 2:   # objetos opcionales que aparecen debajo del cartel
            objs = b["args"][2]; sz = 300 if L.v else 240
            box = (L.stage[0], L.stage[1] + (120 if L.v else 140), L.stage[2], L.stage[3] + (40 if L.v else 0))
            gp = grid_positions(len(objs), box, sz)
            if all(o.startswith("L_") for o in objs):   # letras: una sola fila
                sz = 230; gp = [(L.W / 2 + 30 + (k - (len(objs) - 1) / 2) * 175, (L.stage[1] + L.stage[3]) / 2 + 120) for k in range(len(objs))]
            for k, (x, y) in enumerate(gp):
                o = objs[k]
                if o.startswith("sil:"):   # "sil:animal" -> su sombra
                    key = ("sil", o[4:], sz)
                    if key not in _sp: _sp[key] = silhouette(sprite(o[4:], sz))
                    spr_ = _sp[key]
                else: spr_ = sprite(o, sz)
                paste_c(im, spr_, x, y + math.sin(t * 3 + k) * 8, elastic((bt - 0.5 - k * 0.25) / 0.45), math.sin(t * 2 + k) * 5)
    elif kind == "shape":  # forma grande que se dibuja: trace -> fill (cara) -> reveal (nombre) -> side i (lados/puntas)
        sk = b["args"][0]; cx = (L.stage[0] + L.stage[2]) / 2; cy = (L.stage[1] + L.stage[3]) / 2 + (40 if not L.v else 60)
        R = 225 if not L.v else 250; col = COL[SHAPE_COL[sk]]
        pts = shape_pts(sk, cx, cy, R, 240)
        filled = b["fill"] is not None and t >= b["fill"]
        if not filled:
            for k in range(0, len(pts), 6):
                x, y = pts[k]; d.ellipse([x - 6, y - 6, x + 6, y + 6], fill=(255, 255, 255))
            if b["trace"] is not None and t >= b["trace"]:
                p = clamp((t - b["trace"]) / 3.2); pp = partial_path(pts, p)
                if len(pp) > 1:
                    d.line(pp, fill=COL["dark"], width=24, joint="curve"); d.line(pp, fill=col, width=16, joint="curve")
                x, y = pp[-1]
                if p < 1:
                    d.polygon(star_pts(x, y, 34 + 6 * math.sin(t * 20), 14), fill=COL["yellow"], outline=COL["dark"])
        else:
            paste_c(im, sprite(sk, int(R / 0.389), face=True), cx, cy, elastic((t - b["fill"]) / 0.5))
            v = shape_verts(sk, cx, cy, R)
            for i, tt in b["sides"]:
                if t < tt or not v: continue
                p = ease((t - tt) / 0.35)
                if sk == "estrellaf":
                    x, y = v[2 * (i - 1)]; dx, dy = x - cx, y - cy; m = math.hypot(dx, dy) or 1
                    d.ellipse([x - 22, y - 22, x + 22, y + 22], fill=COL["yellow"], outline=COL["dark"], width=4)
                    badge(d, x + dx / m * 62, y + dy / m * 62, str(i), r=int(34 * p) + 1)
                else:
                    a, c2 = v[i - 1], v[i % len(v)]
                    e2 = (a[0] + (c2[0] - a[0]) * p, a[1] + (c2[1] - a[1]) * p)
                    d.line([a, e2], fill=COL["dark"], width=26); d.line([a, e2], fill=COL["yellow"], width=16)
                    mx, my = (a[0] + c2[0]) / 2, (a[1] + c2[1]) / 2; dx, dy = mx - cx, my - cy; m = math.hypot(dx, dy) or 1
                    badge(d, mx + dx / m * 62, my + dy / m * 62, str(i), r=int(34 * p) + 1)
        if q_on(b, t): qmark(d, L, t)
        elif b["reveal"] is not None and t >= b["reveal"]:
            banner(d, L, SHAPE_NAME[sk], t - b["reveal"], size=120, col=col)
    elif kind == "world":  # cosas del mundo con esa forma: ("scene", "world", forma, [obj1, obj2, obj3]) + pop i
        sk, objs = b["args"]; size = 270 if not L.v else 250
        pos = grid_positions(len(objs), (L.stage[0], L.stage[1] + 60, L.stage[2], L.stage[3] + 20), size)
        banner(d, L, SHAPE_NAME[sk], bt, size=110, col=COL[SHAPE_COL[sk]])
        shown = dict(b["pops"])
        for i, (x, y) in enumerate(pos, 1):
            if i in shown and t >= shown[i]:
                wob = math.sin(t * 2.5 + i) * 5
                paste_c(im, sprite(objs[i - 1], size), x, y + wob, elastic((t - shown[i]) / 0.45), math.sin(t * 2 + i) * 3)
            elif bt > 0.5:
                paste_c(im, sprite(sk, int(size * 0.62), gray=True), x, y, 1.0, 0, alpha=0.45)
    elif kind == "sshow":  # ¿qué forma es? / ¿de qué color es?: ("scene", "sshow", forma, color, texto|None)
        sk, cn = b["args"][0], b["args"][1]; txt = b["args"][2] if len(b["args"]) > 2 else None
        cx = (L.stage[0] + L.stage[2]) / 2; cy = (L.stage[1] + L.stage[3]) / 2 + 40
        paste_c(im, sprite(sk, 560, color=COL[cn], face=True), cx, cy + math.sin(t * 3) * 8, elastic(bt / 0.5))
        if q_on(b, t): qmark(d, L, t)
        elif b["reveal"] is not None and t >= b["reveal"]:
            banner(d, L, txt or SHAPE_NAME[sk], t - b["reveal"], size=130, col=COL[cn])
    elif kind == "spattern":  # ¿qué forma falta?: ("scene", "spattern", [formas], idx) + fill
        seq, miss = b["args"][0], b["args"][1]; n = len(seq); sp = min(250, 900 / max(1, n - 1)); size = int(min(220, sp * 0.9))
        y0 = L.H * (0.40 if not L.v else 0.42); x0 = L.W / 2 - sp * (n - 1) / 2
        outlined(d, (L.W / 2, L.num_c[1]), b["args"][2] if len(b["args"]) > 2 else "¿QUÉ FORMA FALTA?", font(80 if not L.v else 64), COL["purple"], sw=9)
        for k, sk in enumerate(seq):
            x = x0 + k * sp if not L.v else L.W * (0.25 + 0.5 * (k % 2)); y = y0 if not L.v else L.H * (0.30 + 0.15 * (k // 2))
            tt = bt - k * 0.25
            if tt < 0: continue
            if k == miss and not (b["fill"] is not None and t >= b["fill"]):
                p = elastic(tt / 0.6); h = size * 0.42 * p
                d.rounded_rectangle([x - h, y - h, x + h, y + h], radius=int(h * 0.25) + 1, fill=(215, 215, 228), outline=(255, 255, 255), width=8)
                outlined(d, (x, y + math.sin(t * 6) * 6), "?", font(max(1, h * 1.4)), (255, 255, 255), sw=6)
            else:
                st = (t - b["fill"]) if k == miss else tt
                paste_c(im, sprite(sk, size), x, y + math.sin(t * 2.5 + k) * 4, elastic(st / 0.45))
    elif kind == "house":  # casita hecha de formas: pop 1..6
        hx = L.W / 2 + (0 if not L.v else 0); gy = L.H * (0.66 if not L.v else 0.58)
        parts = [("cuadrado", "yellow", hx, gy - 150, 172), ("triangulo", "red", hx, gy - 300 - 0.78 * 172 + 14, 172),
                 ("circulo", "cyan", hx - 70, gy - 190, 46), ("cuadrado", "brown", hx + 62, gy - 62, 70),
                 ("corazonf", "pink", hx + 62, gy - 66, 26), ("estrellaf", "yellow", hx - (330 if not L.v else 300), gy - (420 if not L.v else 560), 66)]
        shown = dict(b["pops"])
        for i, (sk, cn, x, y, R) in enumerate(parts, 1):
            if i in shown and t >= shown[i]:
                paste_c(im, sprite(sk, int(R / 0.389), color=COL[cn]), x, y, elastic((t - shown[i]) / 0.5))
    elif kind == "sreview":  # repaso de todas las formas: ("scene", "sreview"[, [formas]]) + rpop 1..n + confetti
        lst = b["args"][0] if b["args"] else SHAPES[:5]
        if len(lst) == 5:
            pos = [(600, 300), (960, 300), (1320, 300), (780, 600), (1140, 600)] if not L.v else \
                  [(290, 620), (790, 620), (290, 960), (790, 960), (540, 1170)]
        elif not L.v:
            nn = len(lst); top = math.ceil(nn / 2); bot = nn - top
            pos = [(960 + (k - (top - 1) / 2) * 330, 300) for k in range(top)] + [(960 + (k - (bot - 1) / 2) * 330, 610) for k in range(bot)]
        else:
            pos = [(290 + 500 * (k % 2), 620 + 340 * (k // 2)) for k in range(len(lst))]
        for i, tt in b["rpops"]:
            if t < tt: continue
            sk = lst[i - 1]; x, y = pos[i - 1]; y += math.sin(t * 3 + i) * 6
            paste_c(im, sprite(sk, 250, face=True), x, y, elastic((t - tt) / 0.5))
            if t - tt > 0.3: outlined(d, (x, y + 132), SHAPE_NAME[sk], font(46), (255, 255, 255), sw=7)
        if b["confetti"] and t >= b["confetti"]: confetti(d, L, t - b["confetti"])
    elif kind == "size":   # grande y pequeño: ("scene", "size", objeto, lado_grande "L"|"R", meta "big"|"small", "GRANDE", "PEQUEÑO") + reveal
        ok, bside, goal = b["args"][0], b["args"][1], b["args"][2]
        lb = b["args"][3] if len(b["args"]) > 3 else "GRANDE"; ls = b["args"][4] if len(b["args"]) > 4 else "PEQUEÑO"
        cy = (L.stage[1] + L.stage[3]) / 2 + (30 if not L.v else 40)
        xl, xr = (L.W * 0.42, L.W * 0.675) if not L.v else (L.W * 0.32, L.W * 0.75)
        big_s = 440 if not L.v else 540; sm_s = 190 if not L.v else 210
        items = [("big", xl if bside == "L" else xr, big_s, lb), ("small", xr if bside == "L" else xl, sm_s, ls)]
        rev = b["reveal"] is not None and t >= b["reveal"]
        for k, (role, x, s, lab) in enumerate(items):
            tt = bt - k * 0.35
            if tt < 0: continue
            yy = cy + (big_s - s) * 0.36 + math.sin(t * 2.5 + k) * 5
            sc = elastic(tt / 0.5); alpha = 1.0
            if rev:
                rt = t - b["reveal"]
                if role == goal:
                    sc *= 1 + 0.10 * abs(math.sin(rt * 5)) * math.exp(-rt * 0.6)
                    rr = s * 0.55 + 8 * math.sin(t * 6)
                    d.ellipse([x - rr, yy - rr, x + rr, yy + rr], outline=COL["yellow"], width=14)
                else:
                    alpha = 0.55
            paste_c(im, sprite(ok, s), x, yy, sc, math.sin(t * 2 + k) * 3, alpha=alpha)
            if rev:
                rt = t - b["reveal"]; ly = cy + big_s * 0.36 + (60 if not L.v else 70)
                fsz = (64 if role == "big" else 50) if not L.v else (62 if role == "big" else 48)
                p = elastic((rt - (0 if role == goal else 0.4)) / 0.5)
                if p > 0:
                    outlined(d, (x, ly), lab, font(fsz * p), COL["yellow"] if role == goal else (255, 255, 255), sw=max(1, int(8 * p)))
        if q_on(b, t): qmark(d, L, t)
    elif kind == "animal":  # ¿quién hace...?: ("scene", "animal", animal, "¡MUU!", "VACA") + qmark (sonido) + reveal
        ak, snd, name = b["args"][0], b["args"][1], b["args"][2]
        cx = (L.stage[0] + L.stage[2]) / 2; cy = (L.stage[1] + L.stage[3]) / 2 + (30 if not L.v else 70)
        sz = 560 if not L.v else 780
        rev = b["reveal"] is not None and t >= b["reveal"]
        spr = sprite(ak, sz)
        if not rev:
            key = ("sil", ak, sz)
            if key not in _sp: _sp[key] = silhouette(spr)
            wig = math.sin(t * 3) * 4
            paste_c(im, _sp[key], cx, cy + math.sin(t * 2.5) * 6, elastic(bt / 0.5), wig)
            if bt > 0.4: outlined(d, (cx, cy + 10 + math.sin(t * 6) * 8), "?", font(260), (255, 255, 255), sw=12)
        else:
            rt = t - b["reveal"]
            paste_c(im, spr, cx, cy + math.sin(t * 2.5) * 6, elastic(rt / 0.5) * (1 + 0.06 * math.sin(t * 4)), math.sin(t * 3) * 4)
        ys = L.num_c[1] + (40 if L.v else -10)
        if q_on(b, t) or rev:
            qt = next((tt for v, tt in b["q"] if v), t)
            p = elastic((t - qt) / 0.5)
            if rev: p = 1.0
            fs = (120 if not rev else 64) if L.v else (110 if not rev else 60)
            yy = ys if not rev else ys + (120 if L.v else 90)
            if p > 0:
                xs = cx + (0 if L.v else 380)
                outlined(d, (xs, yy + math.sin(t * 8) * 6), snd, font(fs * p), COL["yellow"] if not rev else (255, 255, 255), sw=max(1, int(11 * p)))
        if rev:
            banner(d, L, name, t - b["reveal"], y=ys - (0 if L.v else 0), size=140 if L.v else 120, col=COL[b["args"][3] if len(b["args"]) > 3 else ANIMAL_COL[ak]])
    elif kind == "fruit":  # ¿qué fruta es? / ¿de qué color es?: ("scene", "fruit", fruta, "guess"|"color", "TEXTO", color[, "¿PREGUNTA?"]) + qmark + reveal (sirve para cualquier sprite: sombras de animales)
        fk, mode, lab, cn = b["args"][0], b["args"][1], b["args"][2], b["args"][3]
        cx = (L.stage[0] + L.stage[2]) / 2; cy = (L.stage[1] + L.stage[3]) / 2 + (50 if not L.v else 80)
        sz = 500 if not L.v else 720
        rev = b["reveal"] is not None and t >= b["reveal"]
        bob = math.sin(t * 2.5) * 6; rot = math.sin(t * 2) * 4
        if not rev:
            if mode == "guess":
                key = ("sil", fk, sz)
                if key not in _sp: _sp[key] = silhouette(sprite(fk, sz))
                paste_c(im, _sp[key], cx, cy + bob, elastic(bt / 0.5), rot)
                if bt > 0.4: outlined(d, (cx, cy + 10 + math.sin(t * 6) * 8), "?", font(240), (255, 255, 255), sw=12)
            else:
                paste_c(im, sprite(fk, sz, gray=True), cx, cy + bob, elastic(bt / 0.5), rot)
        else:
            rt = t - b["reveal"]
            paste_c(im, sprite(fk, sz), cx, cy + bob, (0.85 + 0.15 * elastic(rt / 0.5)) * (1 + 0.05 * math.sin(t * 4)), rot)
            if rt < 1.2:
                for k in range(10):
                    a = k * 36 + rt * 90; rr = 200 + rt * 260
                    d.polygon(star_pts(cx + rr * math.cos(math.radians(a)), cy + rr * math.sin(math.radians(a)), 26 * (1.2 - rt), 10 * (1.2 - rt)), fill=RAINBOW[k])
            banner(d, L, lab, rt, size=130 if len(lab) <= 10 else 105, col=COL[cn])
        if q_on(b, t) and mode == "color": qmark(d, L, t)
        elif q_on(b, t) and bt > 0.4: outlined(d, (L.W / 2, L.num_c[1] + math.sin(t * 6) * 10), (b["args"][4] if len(b["args"]) > 4 else "¿QUÉ FRUTA ES?"), font(90 if not L.v else 76), COL["yellow"], sw=10)
    elif kind == "bowl":  # ensalada de frutas: ("scene", "bowl", [frutas]) + pop i (cae la fruta i) + confetti
        objs = b["args"][0]; n = len(objs)
        bx = L.W * (0.52 if not L.v else 0.5); top = L.H * (0.60 if not L.v else 0.56); bw = 330 if not L.v else 400; bh = 250 if not L.v else 290
        banner(d, L, b["args"][1] if len(b["args"]) > 1 else "¡ENSALADA DE FRUTAS!", bt, y=L.num_c[1] - (10 if not L.v else -60), size=96 if not L.v else 70, col=COL["orange"])
        shown = dict(b["pops"]); fs = 220 if not L.v else 250
        front = [k for k in range(n) if k % 2 == 0]; back = [k for k in range(n) if k % 2 == 1]; slots = [None] * n
        for row, ks, yy in ((0, front, top - 75), (1, back, top - 175)):
            for j, k in enumerate(ks):
                span = bw * (1.3 if row == 0 else 0.95); m = len(ks)
                slots[k] = (bx + (j - (m - 1) / 2) * (span / max(1, m - 1)), yy - (25 if row == 1 and j == (m - 1) / 2 else 0))
        order = sorted(range(n), key=lambda k: slots[k][1])
        for k in order:
            i = k + 1
            if i not in shown or t < shown[i]: continue
            ft = t - shown[i]; tx, ty = slots[k]
            p = clamp(ft / 0.45); y = ty - (1 - p) ** 2 * 650
            sq = 1 + (0.12 * math.sin(min(1, (ft - 0.45) / 0.3) * math.pi) if ft > 0.45 else 0)
            paste_c(im, sprite(objs[k], fs), tx, y + (math.sin(t * 3 + k) * 3 if p >= 1 else 0), sq, (k - n / 2) * 6)
        d.chord([bx - bw, top - bh, bx + bw, top + bh], 0, 180, fill=(255, 255, 255), outline=COL["dark"], width=8)
        d.chord([bx - bw * 0.93, top - bh * 0.93 + 40, bx + bw * 0.93, top + bh * 0.93 - 10], 10, 170, fill=COL["cyan"])
        for k in range(7):
            x = bx - bw * 0.7 + k * bw * 0.233; d.ellipse([x - 16, top + 70 - 16, x + 16, top + 70 + 16], fill=COL["yellow"])
        d.rounded_rectangle([bx - bw - 14, top - 14, bx + bw + 14, top + 14], radius=14, fill=(255, 255, 255), outline=COL["dark"], width=7)
        d.rounded_rectangle([bx - bw * 0.35, top + bh - 8, bx + bw * 0.35, top + bh + 26], radius=12, fill=(255, 255, 255), outline=COL["dark"], width=7)
    elif kind == "freview":  # repaso de frutas: ("scene", "freview", [(fruta, "NOMBRE")...]) + rpop i + confetti
        items = b["args"][0]; n = len(items); sz = 200 if not L.v else 230
        box = (L.stage[0], L.stage[1] - 20, L.stage[2], L.stage[3] - 80) if not L.v else (L.stage[0], L.stage[1] - 60, L.stage[2], L.stage[3] + 80)
        big_n = n > 5 and not L.v   # muchos elementos: más chicos y corridos a la derecha (lejos de Tula)
        if big_n: sz = 175; box = (560, 150, 1440, 660)
        pos = grid_positions(n, box, sz) if not L.v else [(L.W * (0.2 + 0.3 * (k % 3)), box[1] + 150 + 270 * (k // 3)) for k in range(n)]
        for i, tt in b["rpops"]:
            if t < tt: continue
            fk, nm = items[i - 1]; x, y = pos[i - 1]; y += math.sin(t * 3 + i) * 6
            paste_c(im, sprite(fk, sz), x, y, elastic((t - tt) / 0.5), math.sin(t * 2 + i) * 4)
            if t - tt > 0.3: outlined(d, (x, y + sz * 0.56), nm, font((34 if big_n else 40) if not L.v else 46), (255, 255, 255), sw=6 if big_n else 7)
        if b["confetti"] and t >= b["confetti"]: confetti(d, L, t - b["confetti"])
    elif kind == "letter":  # vocal grande: ("scene", "letter", "A") + pop 2 (minúscula)
        ch = b["args"][0]; cx = (L.stage[0] + L.stage[2]) / 2 + 20; cy = (L.stage[1] + L.stage[3]) / 2 + 40
        low = dict(b["pops"]).get(2)
        sh = ease((t - low) / 0.5) if (low is not None and t >= low) else 0.0
        paste_c(im, sprite("L_" + ch, 560), cx - 200 * sh, cy + math.sin(t * 3) * 10, elastic(bt / 0.6), math.sin(t * 2.2) * 4)
        if sh > 0:
            paste_c(im, sprite("L_" + ch.lower(), 470), cx + 230, cy + 30 + math.sin(t * 3 + 1) * 10, elastic((t - low) / 0.6), math.sin(t * 2.2 + 1) * 4)
        for k in range(6):   # estrellitas alrededor
            a = t * 0.8 + k * math.pi / 3; rr = 330 + 20 * math.sin(t * 2 + k)
            x, y = cx + rr * 1.25 * math.cos(a), cy + rr * 0.75 * math.sin(a)
            if L.stage[0] - 40 < x < L.stage[2] + 20 and bt > 0.6:
                d.polygon(star_pts(x, y, 22, 9), fill=RAINBOW[k])
    elif kind == "word":  # palabra que empieza con la vocal: ("scene", "word", objeto, "ABEJA", "A") + qmark + reveal
        ok, wd, ch = b["args"][0], b["args"][1], b["args"][2]
        cx = (L.stage[0] + L.stage[2]) / 2 + 20; cy = (L.stage[1] + L.stage[3]) / 2 + 70
        rev = b["reveal"] is not None and t >= b["reveal"]
        sc = elastic(bt / 0.5) * (1 + (0.05 * math.sin(t * 4) if rev else 0))
        paste_c(im, sprite(ok, 470), cx, cy + math.sin(t * 2.5) * 7, sc, math.sin(t * 2) * 4)
        if rev:
            rt = t - b["reveal"]
            if rt < 1.2:
                for k in range(10):
                    a = k * 36 + rt * 90; rr = 190 + rt * 250
                    d.polygon(star_pts(cx + rr * math.cos(math.radians(a)), cy + rr * math.sin(math.radians(a)), 26 * (1.2 - rt), 10 * (1.2 - rt)), fill=RAINBOW[k])
            big_word(d, L, wd, ch, rt, L.num_c[1] - 5, 130 if len(wd) <= 6 else 112)
        elif q_on(b, t):
            outlined(d, (L.W / 2 + 20, L.num_c[1] + math.sin(t * 6) * 10), "¿QUÉ ES?", font(110), COL["yellow"], sw=11)
    elif kind == "vstart":  # ¿con qué vocal empieza?: ("scene", "vstart", objeto, "OSO", "O") + qmark + reveal
        ok, wd, ch = b["args"][0], b["args"][1], b["args"][2]
        cx = (L.stage[0] + L.stage[2]) / 2 + 30
        rev = b["reveal"] is not None and t >= b["reveal"]
        if L.v: cx = L.W / 2
        # opcional: ("scene", "vstart", objeto, "MONO", "M", ["M", "P"], "¿CON QUÉ LETRA|EMPIEZA?")
        choices = b["args"][3] if len(b["args"]) > 3 else VOWELS
        hdr = b["args"][4] if len(b["args"]) > 4 else "¿CON QUÉ VOCAL|EMPIEZA?"
        nc = len(choices); few = nc <= 3
        spc = (150 if not L.v else 190) if not few else (290 if not L.v else 330)
        lsz = (175 if not L.v else 200) if not few else (230 if not L.v else 260)
        paste_c(im, sprite(ok, 330 if not L.v else 500), cx, (375 if not L.v else 760) + math.sin(t * 2.5) * 6, elastic(bt / 0.5), math.sin(t * 2) * 3)
        for k, v in enumerate(choices):
            x = (cx + 40 + (k - (nc - 1) / 2) * spc) if not L.v else (cx + (k - (nc - 1) / 2) * spc); y = (640 if not L.v else 1120) + math.sin(t * 3 + k) * 5; tt = bt - 0.4 - k * 0.15
            if tt < 0: continue
            sc = elastic(tt / 0.45); al = 1.0
            if rev:
                if v == ch:
                    rt = t - b["reveal"]; sc *= 1.25 + 0.08 * math.sin(rt * 7)
                    rr = lsz * 0.53 + 5 * math.sin(t * 6); d.ellipse([x - rr, y - rr, x + rr, y + rr], fill=(255, 255, 255, 230), outline=COL["yellow"], width=12)
                else: al = 0.35
            paste_c(im, sprite("L_" + v, lsz), x, y, sc, 0, alpha=al)
        if rev: big_word(d, L, wd, ch, t - b["reveal"], L.num_c[1] - 10, 120)
        elif not L.v: outlined(d, (L.W / 2 + 30, L.num_c[1] - 10), hdr.replace("|", " "), font(70), COL["yellow"], sw=9)
        else:
            for j, ln in enumerate(hdr.split("|")): outlined(d, (L.W / 2, L.num_c[1] - 30 + j * 86), ln, font(78), COL["yellow"], sw=9)
    elif kind == "lfind":  # ¿dónde está la...?: ("scene", "lfind", ["E","O","A"], idx, "A") + qmark + reveal
        seq, idx, ch = b["args"][0], b["args"][1], b["args"][2]
        cx = (L.stage[0] + L.stage[2]) / 2 + 30
        rev = b["reveal"] is not None and t >= b["reveal"]
        outlined(d, (L.W / 2 + 30, L.num_c[1] - 10), f"¿DÓNDE ESTÁ LA {ch}?", font(90), COL["yellow"], sw=10)
        for k, v in enumerate(seq):
            x = cx + 10 + (k - (len(seq) - 1) / 2) * 300; y = 490 + math.sin(t * 2.6 + k) * 8; tt = bt - k * 0.25
            if tt < 0: continue
            sc = elastic(tt / 0.5); al = 1.0
            if rev:
                if k == idx:
                    rt = t - b["reveal"]; sc *= 1.12 + 0.08 * math.sin(rt * 6)
                    rr = 150 + 6 * math.sin(t * 6); d.ellipse([x - rr, y - rr, x + rr, y + rr], fill=(255, 255, 255, 200), outline=COL["yellow"], width=16)
                else: al = 0.4
            paste_c(im, sprite("L_" + v, 300), x, y, sc, math.sin(t * 2 + k) * 4, alpha=al)
    elif kind == "lpattern":  # ¿qué vocal falta?: ("scene", "lpattern", ["A","E","I","O","U"], idx) + fill
        seq, miss = b["args"][0], b["args"][1]
        cx = (L.stage[0] + L.stage[2]) / 2 + 30
        if L.v: cx = L.W / 2 + 10
        outlined(d, (L.W / 2 + (30 if not L.v else 0), L.num_c[1] - 10), "¿QUÉ VOCAL FALTA?", font(96 if not L.v else 84), COL["purple"], sw=10)
        for k, v in enumerate(seq):
            x = cx - 10 + (k - 2) * (170 if not L.v else 195); y = (480 if not L.v else 800) + math.sin(t * 2.6 + k) * 6; tt = bt - k * 0.22
            if tt < 0: continue
            if k == miss and not (b["fill"] is not None and t >= b["fill"]):
                p = elastic(tt / 0.6); h = (70 if not L.v else 82) * p
                d.rounded_rectangle([x - h, y - h * 1.2, x + h, y + h * 1.2], radius=int(h * 0.3) + 1, fill=(215, 215, 228), outline=(255, 255, 255), width=8)
                outlined(d, (x, y + math.sin(t * 6) * 6), "?", font(max(1, h * 1.6)), (255, 255, 255), sw=6)
            else:
                st = (t - b["fill"]) if k == miss else tt
                paste_c(im, sprite("L_" + v, 220 if not L.v else 250), x, y, elastic(st / 0.45) * (1.15 if k == miss else 1.0))
    elif kind == "lreview":  # repaso: ("scene", "lreview", [("A", "abeja", "ABEJA")...]) + rpop i + confetti
        items = b["args"][0]; cx = (L.stage[0] + L.stage[2]) / 2 + 30
        for i, tt in b["rpops"]:
            if t < tt: continue
            ch, ok, wd = items[i - 1]; x = cx + 40 + (i - 3) * 188; ph = math.sin(t * 3 + i) * 6
            p = elastic((t - tt) / 0.5)
            paste_c(im, sprite("L_" + ch, 230 if ch in VOWELS else 175), x, 285 + ph, p)
            paste_c(im, sprite(ok, 195), x, 515 + ph, elastic((t - tt - 0.25) / 0.5), math.sin(t * 2 + i) * 4)
            if t - tt > 0.4: outlined(d, (x, 645 + ph), wd, fit_font(wd, 176, 38), (255, 255, 255), sw=6)
        if b["confetti"] and t >= b["confetti"]: confetti(d, L, t - b["confetti"])
    elif kind == "teens":  # del 11 al 20 con dos cajitas de diez: ("scene", "teens", n, objeto, visibles_al_inicio) + pop i | popall + numeral + reveal
        n, ok, init = b["args"][0], b["args"][1], b["args"][2]
        if not L.v: cs = 92; fx = [L.W / 2 - 255, L.W / 2 + 255]; fy = [500, 500]
        else: cs = 150; fx = [L.W / 2, L.W / 2]; fy = [650, 975]
        def cell(i):
            f_, j = divmod(i - 1, 10); r_, c_ = divmod(j, 5)
            return f_, fx[f_] + (c_ - 2) * cs, fy[f_] + (r_ - 0.5) * cs
        for f_ in (0, 1):   # las dos cajitas
            if f_ == 1 and n <= 10: continue
            p = elastic(bt / 0.5); x0, y0 = fx[f_] - 2.5 * cs - 12, fy[f_] - cs - 12
            if p <= 0: continue
            w2, h2 = (5 * cs + 24) * p / 2, (2 * cs + 24) * p / 2
            d.rounded_rectangle([fx[f_] - w2 + 6, fy[f_] - h2 + 9, fx[f_] + w2 + 6, fy[f_] + h2 + 9], radius=int(22 * p) + 1, fill=(60, 110, 60))
            d.rounded_rectangle([fx[f_] - w2, fy[f_] - h2, fx[f_] + w2, fy[f_] + h2], radius=int(22 * p) + 1, fill=(255, 250, 232), outline=COL["dark"], width=6)
            if p > 0.95:
                for j in range(10):
                    r_, c_ = divmod(j, 5); cx_, cy_ = fx[f_] + (c_ - 2) * cs, fy[f_] + (r_ - 0.5) * cs
                    d.rounded_rectangle([cx_ - cs / 2 + 5, cy_ - cs / 2 + 5, cx_ + cs / 2 - 5, cy_ + cs / 2 - 5], radius=12, outline=(214, 205, 185), width=3)
        if init > 0: shown = {i: b["start"] + 0.35 + 0.05 * i for i in range(1, init + 1)}
        else: shown = {i: b["popall"] + 0.07 * i for i in range(1, n + 1)} if b["popall"] else {}
        for i, tt in b["pops"]: shown[i] = tt
        spr = sprite(ok, int(cs * 0.86))
        for i in range(1, n + 1):
            if i not in shown or t < shown[i]: continue
            f_, x, y = cell(i); tt = t - shown[i]
            new = any(i == pi for pi, _ in b["pops"])
            sc = elastic(tt / 0.45) * ((1 + 0.12 * math.sin(t * 7)) if new and tt < 3 else 1)
            if new and tt < 1.0:
                for k in range(8):
                    a = math.radians(k * 45 + tt * 120); rr = cs * 0.6 + tt * cs * 1.2
                    d.polygon(star_pts(x + rr * math.cos(a), y + rr * math.sin(a), 16 * (1 - tt) + 1, 6 * (1 - tt) + 1), fill=RAINBOW[k])
            paste_c(im, spr, x, y + math.sin(t * 2.5 + i) * 2, sc, math.sin(t * 2 + i) * 4)
        if b["reveal"] is not None and t >= b["reveal"]:   # 10 + k debajo de las cajitas
            rt = t - b["reveal"]; k_ = n - 10
            if not L.v:
                ly = fy[0] + cs + 62
                outlined(d, (fx[0], ly), "10", font(78 * elastic(rt / 0.5) + 1), COL["yellow"], sw=9)
                outlined(d, (L.W / 2, ly), "+", font(78 * elastic((rt - 0.15) / 0.5) + 1), (255, 255, 255), sw=9)
                outlined(d, (fx[1], ly), str(k_), font(78 * elastic((rt - 0.3) / 0.5) + 1), COL["yellow"], sw=9)
            else:
                outlined(d, (L.W / 2, fy[1] + cs + 70), f"10 + {k_}", font(90 * elastic(rt / 0.5) + 1), COL["yellow"], sw=10)
        if q_on(b, t): qmark(d, L, t)
        if b["numeral"] and t >= b["numeral"][1]:
            numeral_disc(im, d, L, b["numeral"][0], t - b["numeral"][1])
    elif kind == "numq":  # ¿qué número es?: ("scene", "numq", n, objeto) + qmark + reveal
        n, ok = b["args"][0], b["args"][1]
        cx = L.W / 2 + (20 if not L.v else 0); cy = (L.stage[1] + L.stage[3]) / 2 + (60 if not L.v else 40)
        rev = b["reveal"] is not None and t >= b["reveal"]
        pul = (1 + 0.05 * math.sin((t - b["reveal"]) * 7)) if rev else 1
        for k, sx in enumerate((-1, 1)):
            paste_c(im, sprite(ok, 170), cx + sx * (360 if not L.v else 330), cy + 40 + math.sin(t * 2.5 + k * 2) * 10, elastic((bt - 0.4) / 0.5), math.sin(t * 2 + k) * 8)
        numeral_disc(im, d, L, n, bt, word=False, cx=cx, cy=cy + math.sin(t * 2.2) * 6, r=int(200 * pul))
        if rev:
            rt = t - b["reveal"]
            if rt < 1.2:
                for k in range(10):
                    a = math.radians(k * 36 + rt * 90); rr = 230 + rt * 260
                    d.polygon(star_pts(cx + rr * math.cos(a), cy + rr * math.sin(a), 26 * (1.2 - rt), 10 * (1.2 - rt)), fill=RAINBOW[k])
            banner(d, L, WORDS[n].upper(), rt, y=L.num_c[1] - 5, size=130, col=RAINBOW[(n - 1) % 10])
        else:
            outlined(d, (L.W / 2 + 20, L.num_c[1] - 5 + math.sin(t * 6) * 6), "¿QUÉ NÚMERO ES?", font(96 if not L.v else 80), COL["yellow"], sw=10)
    elif kind == "review20":  # contar del 1 al N (10 o 20): ("scene", "review20", N) + rpop i + confetti
        N = b["args"][0]
        last = 0
        for i, tt in b["rpops"]:
            if t < tt: continue
            last = max(last, i)
            if not L.v:
                r_, c_ = divmod(i - 1, 10); x = L.W / 2 + 20 + (c_ - 4.5) * 98; y = (430 if N <= 10 else 390 + r_ * 150)
            else:
                r_, c_ = divmod(i - 1, 4); x = L.W / 2 + (c_ - 1.5) * 220; y = 560 + r_ * 150
            numeral_disc(im, d, L, i, t - tt, word=False, cx=x, cy=y + math.sin(t * 4 + i) * 6, r=46 if not L.v else 62)
        if last:
            lt = max(tt for i, tt in b["rpops"] if i == last)
            outlined(d, (L.W / 2 + 20, L.num_c[1] - 10), WORDS[last].upper(), font(110 * elastic((t - lt) / 0.4) + 1), RAINBOW[(last - 1) % 10], sw=11)
        else:
            banner(d, L, "¡A CONTAR!", bt, y=L.num_c[1] - 10, size=120, col=COL["yellow"])
        if b["confetti"] and t >= b["confetti"]: confetti(d, L, t - b["confetti"])
    elif kind == "odd":  # ¿cuál es diferente?: ("scene", "odd", [(objeto, color|None, escala)...], idx_distinto, "TEXTO", color[, "¿PREGUNTA?"]) + qmark + reveal
        items, oi, lab, cn = b["args"][0], b["args"][1], b["args"][2], b["args"][3]
        n = len(items); rev = b["reveal"] is not None and t >= b["reveal"]
        if L.v:
            sz = 300; pos = [(L.W / 2 + (-200 if k % 2 == 0 else 200), 700 + (k // 2) * 330) for k in range(n)]
        else:
            sz = 240 if n <= 4 else 220; sp = 250 if n <= 4 else 205; pos = [(L.W / 2 + (20 if n <= 4 else -20) + (k - (n - 1) / 2) * sp, 470) for k in range(n)]
        for k, (ok, oc, osc) in enumerate(items):
            x, y = pos[k]; y += math.sin(t * 3 + k) * 7; tt = bt - 0.2 - k * 0.18
            if tt < 0: continue
            sc = elastic(tt / 0.45) * osc; al = 1.0; rot = math.sin(t * 2 + k) * 4
            if rev:
                rt = t - b["reveal"]
                if k == oi:
                    rr = sz * 0.6 + 6 * math.sin(t * 6)
                    d.ellipse([x - rr, y - rr, x + rr, y + rr], fill=(255, 255, 255, 235), outline=COL["yellow"], width=14)
                    sc *= 1.12 + 0.07 * math.sin(rt * 7)
                    if rt < 1.2:
                        for j in range(10):
                            a = j * 36 + rt * 90; r2 = sz * 0.55 + rt * 230
                            d.polygon(star_pts(x + r2 * math.cos(math.radians(a)), y + r2 * math.sin(math.radians(a)), 22 * (1.2 - rt), 9 * (1.2 - rt)), fill=RAINBOW[j])
                else: al = 0.35
            col = tuple(oc) if oc else None
            paste_c(im, sprite(ok, sz, col), x, y, sc, rot, alpha=al)
        if rev: banner(d, L, lab, t - b["reveal"], y=L.num_c[1] if L.v else L.num_c[1] - 10, size=(110 if len(lab) <= 12 else 90) if L.v else 100, col=COL[cn])
        elif bt > 0.5:
            yy = L.num_c[1] + math.sin(t * 5) * 6
            if L.v:
                if q_on(b, t): qmark(d, L, t)   # el título del Short ya dice "¿CUÁL ES DIFERENTE?"
            else: outlined(d, (L.W / 2 + 30, yy - 10), b["args"][4] if len(b["args"]) > 4 else "¿CUÁL ES DIFERENTE?", font(84), COL["yellow"], sw=10)
    elif kind == "paint":  # color nuevo: ("scene", "paint", "M_red", "ROJO", "red") + qmark + reveal (nombre)
        mk, lab, cn = b["args"][0], b["args"][1], b["args"][2]
        cx = (L.stage[0] + L.stage[2]) / 2; cy = (L.stage[1] + L.stage[3]) / 2 + (50 if not L.v else 80)
        sz = 470 if not L.v else 640; tc = COL[cn] if cn in COL else (255, 255, 255)
        if bt < 0.55:   # gotas que caen antes del ¡splash!
            for k in range(3):
                yy = cy - 520 + (bt / 0.55) ** 2 * 520 + k * 60; rr = 30 - k * 7
                d.ellipse([cx - rr, yy - rr * 1.3, cx + rr, yy + rr], fill=tc)
        else:
            st = bt - 0.55
            paste_c(im, sprite(mk, sz), cx, cy + math.sin(t * 2.5) * 6, elastic(st / 0.5) * (1 + 0.04 * math.sin(t * 3.5)), math.sin(t * 2) * 3)
            if st < 0.8:
                for k in range(12):
                    a = math.radians(k * 30 + 10); rr = sz * 0.35 + st * 420; s2 = 22 * (1 - st / 0.8)
                    x, y = cx + rr * math.cos(a), cy + rr * math.sin(a) * 0.8
                    d.ellipse([x - s2, y - s2, x + s2, y + s2], fill=tc)
        if q_on(b, t): qmark(d, L, t)
        elif b["reveal"] is not None and t >= b["reveal"]:
            banner(d, L, lab, t - b["reveal"], size=140, col=tc)
    elif kind == "colorw":  # cosas de un color: ("scene", "colorw", "ROJO", "red", [(objeto, color|None, "NOMBRE")...]) + pop i
        lab, cn, items = b["args"][0], b["args"][1], b["args"][2]; n = len(items); tc = COL[cn]
        size = 270 if not L.v else 300
        box = (L.stage[0] + 20, L.stage[1] + 70, L.stage[2] - 20, L.stage[3] - 10) if not L.v else (L.stage[0], L.stage[1] + 40, L.stage[2], L.stage[3] + 120)
        pos = grid_positions(n, box, size)
        outlined(d, (L.W / 2 + 20, L.num_c[1] - 10), lab, font(110 * elastic(bt / 0.6) + 1), tc, sw=11)
        shown = dict(b["pops"]); mk = "M_" + cn
        for i, (x, y) in enumerate(pos, 1):
            ok, oc, nm = items[i - 1]
            if i in shown and t >= shown[i]:
                tt = t - shown[i]; wob = math.sin(t * 2.5 + i) * 5
                paste_c(im, sprite(ok, size, tuple(oc) if oc else None), x, y + wob, elastic(tt / 0.45), math.sin(t * 2 + i) * 3)
                if tt > 0.3: outlined(d, (x, y + size * 0.58), nm, font(44 if len(nm) <= 9 else 36), (255, 255, 255), sw=7)
            elif bt > 0.5:
                paste_c(im, sprite(mk, int(size * 0.5)), x, y, 1.0, 0, alpha=0.35)
    elif kind == "mix":  # mezcla: ("scene", "mix", cA, cB, cR, "NARANJA") + sa + sb + qmark + reveal
        ca, cb, cr, lab = b["args"][0], b["args"][1], b["args"][2], b["args"][3]
        cy = (L.stage[1] + L.stage[3]) / 2 + (60 if not L.v else 0); sz = 250 if not L.v else 300
        if not L.v: xa, xp, xb, xe, xr = 600, 775, 950, 1110, 1280
        else: xa, xp, xb, xe, xr = 300, 540, 780, 540, 540
        ya = yb = cy; yr = cy if not L.v else cy + 190; ye = cy if not L.v else cy + 10; yp = cy
        if L.v: ya = yb = yp = cy - 170
        rev = b["reveal"] is not None and t >= b["reveal"]
        if not (L.v and rev and t - b["reveal"] > 0.5):   # en vertical, al revelar, el nombre del color ocupa el cartel
            outlined(d, (L.W / 2 + 20, L.num_c[1] - 10), "¡MAGIA DE COLORES!", font(90 if not L.v else 70), COL["purple"], sw=10)
        for key, x, y, cn in (("sa", xa, ya, ca), ("sb", xb, yb, cb)):
            if b[key] is not None and t >= b[key]:
                tt = t - b[key]
                if True:
                    paste_c(im, sprite("M_" + cn, sz), x, y + math.sin(t * 3 + x) * 6, elastic(tt / 0.5), math.sin(t * 2 + x) * 4)
        if b["sb"] is not None and t >= b["sb"]:
            outlined(d, (xp, yp), "+", font(130), (255, 255, 255), sw=10)
            outlined(d, (xe, ye if not L.v else ye), "=", font(130), (255, 255, 255), sw=10)
            if not rev:
                h = sz * 0.36
                d.rounded_rectangle([xr - h, yr - h, xr + h, yr + h], radius=int(h * 0.3), fill=(215, 215, 228), outline=(255, 255, 255), width=8)
                outlined(d, (xr, yr + math.sin(t * 6) * 6), "?", font(h * 1.4), (255, 255, 255), sw=6)
        if rev:
            rt = t - b["reveal"]
            if rt > 0.4:
                paste_c(im, sprite("M_" + cr, int(sz * (1.15 if not L.v else 1.0))), xr, yr + math.sin(t * 3) * 6, elastic((rt - 0.4) / 0.5))
                if rt < 1.6:
                    for k in range(10):
                        a = k * 36 + rt * 90; r2 = sz * 0.5 + (rt - 0.4) * 230
                        d.polygon(star_pts(xr + r2 * math.cos(math.radians(a)), yr + r2 * math.sin(math.radians(a)), 22 * (1.6 - rt), 9 * (1.6 - rt)), fill=RAINBOW[k])
                if not L.v: outlined(d, (xr, yr + sz * 0.72), lab, font(64 * elastic((rt - 0.5) / 0.5) + 1), COL[cr], sw=9)
                else: banner(d, L, lab, rt - 0.5, y=L.num_c[1] - 10, size=110, col=COL[cr])
    elif kind == "rainbow":  # arcoíris por bandas: ("scene", "rainbow", [(color, "NOMBRE")...]) + rpop i + confetti
        items = b["args"][0]; n = len(items)
        cx = L.W / 2 + 110 if not L.v else L.W / 2; cy = L.H * (0.72 if not L.v else 0.62); R0 = 380 if not L.v else 450; bw = 46 if not L.v else 52
        last = None
        for i, tt in b["rpops"]:
            if t < tt: continue
            last = (i, tt); cn = items[i - 1][0]; R = R0 - (i - 1) * bw; p = ease((t - tt) / 0.7)
            d.arc([cx - R, cy - R, cx + R, cy + R], 180, 180 + 180 * p, fill=COL[cn], width=bw + 2)
        if last and last[0] == n and t - last[1] > 0.7:
            for sx in (-1, 1):
                x = cx + sx * (R0 - n * bw / 2); y = cy + 10
                for (dx, dy, rr) in ((-70, 0, 70), (0, -35, 85), (70, 0, 70), (0, 25, 70)):
                    d.ellipse([x + dx - rr, y + dy - rr, x + dx + rr, y + dy + rr], fill=(250, 250, 255))
        if last:
            i, tt = last; cn, nm = items[i - 1]
            outlined(d, (L.W / 2 + 20, L.num_c[1] - 10), nm, font(120 * elastic((t - tt) / 0.4) + 1), COL[cn], sw=11)
        else:
            banner(d, L, "¡EL ARCOÍRIS!", bt, y=L.num_c[1] - 10, size=120, col=COL["yellow"])
        if b["confetti"] and t >= b["confetti"]: confetti(d, L, t - b["confetti"])
    elif kind == "opp":  # opuestos: ("scene", "opp", clave, "A", "B", colorA, colorB) + sa (nombre A) + qmark + sb (aparece B)
        key, la, lb, ca, cb = b["args"][:5]
        P = 400 if not L.v else 420
        if not L.v: (xa, ya), (xb, yb) = (780, 440), (1250, 440)
        else: (xa, ya), (xb, yb) = (282, 820), (798, 820)   # en el Short, lado a lado para no tapar a Tula y Pipo
        opp_card(im, d, opp_panel(key, "A", t, P), xa, ya + math.sin(t * 2) * 4, P, elastic(bt / 0.6))
        sbt = b["sb"]
        if sbt is not None and t >= sbt:
            rt = t - sbt
            opp_card(im, d, opp_panel(key, "B", t, P), xb, yb + math.sin(t * 2 + 1) * 4, P, 0.85 + 0.15 * elastic(rt / 0.5))
            sparkle(d, xb, yb, rt, P * 0.45)
            outlined(d, (xb, yb + P / 2 + 52), lb, font((66 if len(lb) <= 7 else 58) * elastic((rt - 0.2) / 0.5) + 1), COL[cb], sw=9)
            if not L.v and rt > 0.4: two_arrow(d, (xa + xb) / 2, ya, 92 * elastic((rt - 0.4) / 0.5) + 1, COL["yellow"])
            if rt > 0.9: banner(d, L, f"{la} Y {lb}", rt - 0.9, y=L.num_c[1] - 10, size=96 if len(la + lb) <= 13 else 80, col=(255, 255, 255))
        elif b["sa"] is not None and t >= b["sa"] + 0.6:
            opp_q_card(d, xb, yb, P, elastic((t - b["sa"] - 0.6) / 0.5), t)
        if b["sa"] is not None and t >= b["sa"]:
            outlined(d, (xa, ya + P / 2 + 52), la, font((66 if len(la) <= 7 else 58) * elastic((t - b["sa"]) / 0.5) + 1), COL[ca], sw=9)
        if q_on(b, t): qmark(d, L, t)
    elif kind == "opp1":  # ¿cómo está?: ("scene", "opp1", clave, "A"|"B", "¡TEXTO!", color, "¿PREGUNTA?") + qmark + reveal
        key, side, lab, cn, hdr = b["args"][:5]
        P = 470 if not L.v else 640
        cx = (L.stage[0] + L.stage[2]) / 2; cy = (L.stage[1] + L.stage[3]) / 2 + (40 if not L.v else 90)
        rev = b["reveal"] is not None and t >= b["reveal"]
        sc = elastic(bt / 0.6) * (1 + (0.05 * math.sin(t * 5) * math.exp(-(t - b["reveal"]) * 0.5) if rev else 0))
        opp_card(im, d, opp_panel(key, side, t, P), cx, cy + math.sin(t * 2) * 4, P, sc, glow=rev)
        if rev:
            rt = t - b["reveal"]; sparkle(d, cx, cy, rt, P * 0.5)
            banner(d, L, lab, rt, y=L.num_c[1] - 10, size=120 if len(lab) <= 9 else 100, col=COL[cn])
        elif bt > 0.4:
            outlined(d, (L.W / 2 + 20, L.num_c[1] - 10 + math.sin(t * 5) * 6), hdr, font(92 if not L.v else 72), COL["yellow"], sw=10)
    elif kind == "cmd":  # juego con el cuerpo: ("scene", "cmd", [("¡ARRIBA!", color, "up"|"down"|None)...]) + rpop i + confetti
        items = b["args"][0]; last = None
        for i, tt in b["rpops"]:
            if tt <= t: last = (i, tt)
        if last is None:
            hdr0 = b["args"][1] if len(b["args"]) > 1 else "¡MUÉVETE!"
            banner(d, L, hdr0, bt, y=L.H * 0.36, size=150 if len(hdr0) <= 10 else 110, col=COL["pink"])
        else:
            i, tt = last; txt, cn, ic = items[i - 1]; rt = t - tt
            cy = L.H * (0.40 if not L.v else 0.36)
            if ic == "up": cy -= ease(rt / 0.8) * 90
            if ic == "down": cy += ease(rt / 0.8) * 110
            p = elastic(rt / 0.6); f = font((160 if not L.v else 130) * p + 1)
            outlined(d, (L.W / 2 - 10, cy + math.sin(t * 6) * 8), txt, f, COL[cn], sw=max(1, int(14 * p)))
            if ic in ("up", "down") and rt > 0.3:
                ax = L.W / 2 - 10; sgn = -1 if ic == "up" else 1; ay = cy + sgn * 170 + math.sin(t * 7) * 10 * sgn
                d.polygon([(ax, ay + sgn * 70), (ax - 70, ay), (ax - 28, ay), (ax - 28, ay - sgn * 60), (ax + 28, ay - sgn * 60), (ax + 28, ay), (ax + 70, ay)],
                          fill=COL[cn], outline=COL["dark"], width=6)
            for k, (tx, cn2, _) in enumerate(items):
                x = L.W / 2 + 20 + (k - (len(items) - 1) / 2) * 70; y = L.H * (0.08 if not L.v else 0.06)
                done = any(j == k + 1 and tj <= t for j, tj in b["rpops"])
                d.ellipse([x - 20, y - 20, x + 20, y + 20], fill=COL[cn2] if done else (255, 255, 255, 150), outline=(255, 255, 255), width=4)
        if b["confetti"] and t >= b["confetti"]: confetti(d, L, t - b["confetti"])
    elif kind == "oreview":  # repaso de opuestos: ("scene", "oreview", [(clave, "A", "B")...]) + rpop i (A) + pop i (B) + confetti
        items = b["args"][0]; last = None
        for i, tt in b["rpops"]:
            if tt <= t: last = (i, tt)
        if last is None:
            banner(d, L, "¡REPASO!", bt, y=L.H * 0.36, size=150, col=COL["yellow"])
        else:
            i, tt = last; key, la, lb = items[i - 1]; P = 360
            (xa, ya), (xb, yb) = ((720, 440), (1200, 440)) if not L.v else ((540, 760), (540, 1240))
            rt = t - tt
            opp_card(im, d, opp_panel(key, "A", t, P), xa, ya, P, elastic(rt / 0.5))
            outlined(d, (xa, ya + P / 2 + 48), la, font(60 * elastic((rt - 0.1) / 0.5) + 1), COL["yellow"], sw=9)
            pb = next((tj for j, tj in b["pops"] if j == i), None)
            if pb is not None and t >= pb:
                rb = t - pb
                opp_card(im, d, opp_panel(key, "B", t, P), xb, yb, P, elastic(rb / 0.5))
                outlined(d, (xb, yb + P / 2 + 48), lb, font(60 * elastic((rb - 0.1) / 0.5) + 1), COL["cyan"], sw=9)
                if not L.v: two_arrow(d, (xa + xb) / 2, ya, 90 * elastic(rb / 0.5) + 1, COL["yellow"])
            for k in range(len(items)):
                x = L.W / 2 + 20 + (k - (len(items) - 1) / 2) * 64; y = L.num_c[1] - 40
                d.ellipse([x - 18, y - 18, x + 18, y + 18], fill=RAINBOW[k] if k < i else (255, 255, 255, 150), outline=(255, 255, 255), width=4)
        if b["confetti"] and t >= b["confetti"]: confetti(d, L, t - b["confetti"])
    elif kind == "pairs":   # contar de 2 en 2: ("scene", "pairs", npares, objeto, multicolor) + pop k (par k) | popall + numeral + qmark
        npr, ok, multi = b["args"][0], b["args"][1], b["args"][2]
        rows = 1 if npr <= 3 else 2; cols = math.ceil(npr / rows)
        x0, y0, x1, y1 = (470, 230, 1450, 800) if not L.v else (60, 560, 1020, 1250)
        tw, th = (x1 - x0) / cols, (y1 - y0) / rows
        objl = ok if isinstance(ok, list) else None   # lista: un objeto por bandeja (p. ej. animales = un par de ojos)
        single = ok == "cereza" or objl is not None
        if npr == 1: tw = min(tw, 560); th = min(th, 420)
        sz = int(min(tw * (0.8 if single else 0.56), th * 0.7, 260 if single else 270))
        if b["popall"]: shown = {k: b["popall"] + 0.18 * (k - 1) for k in range(1, npr + 1)}
        else: shown = {k: tt for k, tt in b["pops"]}
        last = 0
        for k in range(1, npr + 1):
            r_, c_ = divmod(k - 1, cols); cnt = cols if r_ < rows - 1 else npr - cols * (rows - 1)
            cx = x0 + (cols - cnt) * tw / 2 + c_ * tw + tw / 2; cy = y0 + r_ * th + th / 2 + 10
            p = elastic((bt - 0.1 - 0.05 * k) / 0.5)
            if p > 0:   # bandejita del par
                w2, h2 = tw * 0.46 * p, min(th * 0.44, sz * 0.78) * p
                d.rounded_rectangle([cx - w2 + 5, cy - h2 + 8, cx + w2 + 5, cy + h2 + 8], radius=int(24 * p) + 1, fill=(70, 130, 70))
                d.rounded_rectangle([cx - w2, cy - h2, cx + w2, cy + h2], radius=int(24 * p) + 1, fill=(255, 250, 232), outline=COL["dark"], width=5)
            col = RAINBOW[(k - 1) % 10] if multi else None
            spr = sprite(objl[k - 1] if objl else ok, sz, col)
            xs = [cx] if single else [cx - sz * 0.42, cx + sz * 0.42]
            if k not in shown or t < shown[k]:
                if not b["popall"] and bt > 0.7 and p > 0.95:
                    for j, x in enumerate(xs): paste_c(im, spr, x, cy, 0.85, 0, alpha=0.3)
                continue
            tt = t - shown[k]; last = max(last, k)
            for j, x in enumerate(xs):
                sc = elastic((tt - 0.12 * j) / 0.45)
                paste_c(im, spr, x, cy + math.sin(t * 2.6 + k + j) * 4, sc, math.sin(t * 2 + k + j) * 5 * (1 if j else -1))
            if tt < 0.9 and not b["popall"]:
                for j in range(8):
                    a = math.radians(j * 45 + tt * 120); rr = sz * 0.5 + tt * sz * 1.1
                    d.polygon(star_pts(cx + rr * math.cos(a), cy + rr * math.sin(a), 15 * (1 - tt) + 1, 6 * (1 - tt) + 1), fill=RAINBOW[j])
            if not b["popall"] or (b["numeral"] and t >= b["numeral"][1]):
                badge(d, cx + tw * 0.40, cy - min(th * 0.44, sz * 0.78) + 6, str(2 * k), r=int(36 * min(1, elastic(tt / 0.45))) + 1, col=COL["yellow"])
        if q_on(b, t): qmark(d, L, t)
        if b["numeral"] and t >= b["numeral"][1]:
            nt = t - b["numeral"][1]; nn = b["numeral"][0]
            numeral_disc(im, d, L, nn, nt, word=False, cx=L.num_c[0] - 150, r=95)
            if nt > 0.25: outlined(d, (L.num_c[0] - 30, L.num_c[1] + 4), WORDS[nn].upper(), font(90 * elastic((nt - 0.25) / 0.4) + 1), RAINBOW[(nn - 1) % 10], sw=10, anchor="lm")
        elif last and not b["popall"]:
            lt = shown[last]
            outlined(d, (L.num_c[0], L.num_c[1] - 10), str(2 * last), font(130 * elastic((t - lt) / 0.4) + 1), RAINBOW[(last - 1) % 10], sw=12)
    elif kind == "hop":   # la rana salta de 2 en 2: ("scene", "hop", N) + rpop v (cae en v) + confetti
        N = b["args"][0]
        per = 10 if not L.v else 5; rows = math.ceil(N / per)
        def spot(v):
            if v == 0: return ((500, 470 if N <= 10 else 380) if not L.v else (130, 640))
            r_, c_ = divmod(v - 1, per)
            if not L.v: return (610 + c_ * 92, (470 if N <= 10 else 380 + r_ * 230))
            return (230 + c_ * 170, 640 + r_ * 200)
        # río
        for r_ in range(rows):
            y = spot(1 + r_ * per)[1]
            d.rounded_rectangle([spot(0)[0] - 70 if r_ == 0 else spot(1)[0] - 70, y - 48, spot(min(N, (r_ + 1) * per))[0] + 70, y + 58], radius=50, fill=(90, 170, 240))
            for k in range(6):
                xx = spot(1 + r_ * per)[0] + ((t * 40 + k * 160) % (per * 92)) - 40
                d.arc([xx - 30, y + 14, xx + 30, y + 40], 200, 340, fill=(200, 235, 255), width=5)
        landed = [(v, tt) for v, tt in b["rpops"] if tt <= t]
        lv = {v: tt for v, tt in landed}
        sx_, sy_ = spot(0); d.ellipse([sx_ - 52, sy_ - 22, sx_ + 52, sy_ + 34], fill=(150, 100, 60)); outlined(d, (sx_, sy_ + 4), "0", font(40), (255, 255, 255), sw=5)
        for v in range(1, N + 1):
            x, y = spot(v); even = v % 2 == 0
            on = v in lv
            rr = (44 if even else 36) * (1 + (0.15 * elastic((t - lv[v]) / 0.5) if on else 0))
            fill = RAINBOW[(v // 2 - 1) % 10] if (on and even) else ((120, 200, 100) if even else (150, 205, 135))
            d.ellipse([x - rr, y - rr * 0.62, x + rr, y + rr * 0.62], fill=fill, outline=(60, 120, 60), width=4)
            outlined(d, (x, y + 2), str(v), font(int(rr * (0.95 if even else 0.7))), (255, 255, 255) if even else (235, 245, 230), sw=5 if even else 3)
        # rana
        fr = 150 if not L.v else 170
        if landed:
            v, tt = landed[-1]; prev = landed[-2][0] if len(landed) > 1 else 0
            if v - prev > 2 or v < prev: prev = max(0, v - 2)
            jt = clamp((t - tt + 0.42) / 0.42)   # el salto termina al decir el número
            (ax, ay), (bx, by) = spot(prev), spot(v)
            fx = ax + (bx - ax) * jt; fy = ay + (by - ay) * jt - math.sin(math.pi * jt) * 150 - 55
            sq = 1 + 0.12 * math.sin(math.pi * jt)
        else:
            fx, fy = spot(0); fy -= 55 + abs(math.sin(t * 3)) * 12; sq = 1
        # el salto empieza un poco antes del evento: mira el próximo rpop
        nxt = [(v, tt) for v, tt in b["rpops"] if tt > t]
        if nxt and nxt[0][1] - t < 0.42:
            v, tt = nxt[0]; prev = landed[-1][0] if landed else 0
            if v - prev > 2 or v < prev: prev = max(0, v - 2)
            jt = clamp(1 - (tt - t) / 0.42); sq = 1 + 0.12 * math.sin(math.pi * jt)
            (ax, ay), (bx, by) = spot(prev), spot(v)
            fx = ax + (bx - ax) * jt; fy = ay + (by - ay) * jt - math.sin(math.pi * jt) * 150 - 55
        paste_c(im, sprite("rana", fr), fx, fy, sq)
        if landed:
            v, tt = landed[-1]
            if v % 2 == 0:
                outlined(d, (L.num_c[0], L.num_c[1] - 10), WORDS[v].upper(), font(110 * elastic((t - tt) / 0.4) + 1), RAINBOW[(v // 2 - 1) % 10], sw=11)
        else:
            banner(d, L, "¡DE 2 EN 2!", bt, y=L.num_c[1] - 10, size=120, col=COL["yellow"])
        if b["confetti"] and t >= b["confetti"]: confetti(d, L, t - b["confetti"])
    elif kind == "match":   # ¿cuál es su pareja?: ("scene", "match", objeto, color, [colores], correcta, "TEXTO") + qmark + reveal
        ok, tc, opts, ci, lab = b["args"][:5]
        rev = b["reveal"] is not None and t >= b["reveal"]
        tx, ty = (680, 480) if not L.v else (540, 700)
        fr = 300 if not L.v else 340
        d.rounded_rectangle([tx - fr * 0.75 + 6, ty - fr * 0.62 + 9, tx + fr * 0.75 + 6, ty + fr * 0.62 + 9], radius=30, fill=(70, 130, 70))
        d.rounded_rectangle([tx - fr * 0.75, ty - fr * 0.62, tx + fr * 0.75, ty + fr * 0.62], radius=30, fill=(255, 250, 232), outline=COL["dark"], width=6)
        p0 = elastic((bt - 0.1) / 0.5)
        paste_c(im, sprite(ok, 210, COL[tc]), tx - fr * 0.33, ty + math.sin(t * 2.5) * 5, p0, -6)
        if not rev:
            d.rounded_rectangle([tx + fr * 0.33 - 85, ty - 100, tx + fr * 0.33 + 85, ty + 100], radius=26, outline=(190, 180, 160), width=6)
            outlined(d, (tx + fr * 0.33, ty + math.sin(t * 6) * 6), "?", font(140), COL["yellow"], sw=8)
        for k, oc in enumerate(opts):
            if not L.v: ox, oy = 1010 + k * 170, 480 + (k % 2) * 40
            else: ox, oy = 220 + k * 320, 1080
            tt = bt - 0.5 - k * 0.2
            if tt < 0: continue
            sc = elastic(tt / 0.45) * 0.8; al = 1.0
            if rev:
                rt = t - b["reveal"]
                if k == ci:
                    m = ease(rt / 0.7); ox = ox + (tx + fr * 0.33 - ox) * m; oy = oy + (ty - oy) * m; sc = 0.8 + 0.2 * m
                    if rt < 1.2:
                        for j in range(10):
                            a = math.radians(j * 36 + rt * 90); r2 = 120 + rt * 220
                            d.polygon(star_pts(ox + r2 * math.cos(a), oy + r2 * math.sin(a), 22 * (1.2 - rt), 9 * (1.2 - rt)), fill=RAINBOW[j])
                else: al = max(0.25, 1 - rt * 1.5)
            paste_c(im, sprite(ok, 210, COL[oc]), ox, oy + math.sin(t * 3 + k) * 6, sc, 6 if (rev and k == ci) else math.sin(t * 2 + k) * 6, alpha=al)
        if rev: banner(d, L, lab, t - b["reveal"], y=L.num_c[1] - 10, size=96 if len(lab) <= 16 else 80, col=COL[tc] if tc not in ("yellow",) else COL["orange"])
        elif bt > 0.5: outlined(d, (L.W / 2 + 30, L.num_c[1] - 10 + math.sin(t * 5) * 6), "¿CUÁL ES SU PAREJA?", font(84 if not L.v else 66), COL["yellow"], sw=10)
    elif kind == "seq":   # ¿qué sigue? (patrones): ("scene", "seq", [(objeto, color|None)...], idx_falta, "TEXTO", color) + qmark + reveal
        items, miss, lab, cn = b["args"][0], b["args"][1], b["args"][2], b["args"][3]; n = len(items)
        if L.v:   # vertical: filas de 3 para que el patrón se lea en renglones
            size = 260; xs = (L.W * 0.2, L.W * 0.5, L.W * 0.8)
            pos = [(xs[k % 3], 680 + (k // 3) * 310) for k in range(n)]
        else:
            sp = min(260, 1130 / n); size = int(min(230, sp * 0.9))
            pos = [(L.W / 2 - (50 if n > 4 else 0) + (k - (n - 1) / 2) * sp, (L.stage[1] + L.stage[3]) / 2 + 40) for k in range(n)]
        rev = b["reveal"] is not None and t >= b["reveal"]
        qt = next((tt for v, tt in b["q"] if v), None)
        for k, ((sk, col), (x, y)) in enumerate(zip(items, pos)):
            tt = bt - k * 0.22
            if tt < 0: continue
            bob = math.sin(t * 2.5 + k) * 5; sc = elastic(tt / 0.45)
            if qt is not None and not rev and k != miss:   # "leemos" el patrón: cada objeto salta en orden
                ph = (t - qt) - k * 0.5
                if 0 <= ph < 0.45: sc *= 1 + 0.18 * math.sin(ph / 0.45 * math.pi)
            if rev:   # ola de festejo al acertar
                ph = (t - b["reveal"]) - 0.6 - k * 0.18
                if 0 <= ph < 0.4: bob -= 30 * math.sin(ph / 0.4 * math.pi)
            if k == miss and not rev:
                h = size * 0.42 * elastic(tt / 0.6)
                d.rounded_rectangle([x - h, y - h, x + h, y + h], radius=int(h * 0.25) + 1, fill=(215, 215, 228), outline=(255, 255, 255), width=8)
                outlined(d, (x, y + math.sin(t * 6) * 6), "?", font(max(1, h * 1.4)), (255, 255, 255), sw=6)
            else:
                if k == miss:
                    sc = elastic((t - b["reveal"]) / 0.45); rr = size * 0.56
                    d.ellipse([x - rr, y - rr, x + rr, y + rr], fill=(255, 248, 210), outline=COL["yellow"], width=10)
                paste_c(im, sprite(sk, size, color=COL[col] if col else None), x, y + bob, sc)
        if q_on(b, t): qmark(d, L, t)
        elif rev: banner(d, L, lab, t - b["reveal"], size=130, col=COL[cn])
    elif kind == "week":   # la semana: ("scene", "week", hasta, falta|None, "TEXTO"|None, "names"|"count"|None) + rpop i + qmark + reveal + confetti
        upto, miss, hdr = b["args"][0], b["args"][1], b["args"][2]; mode = b["args"][3] if len(b["args"]) > 3 else None
        cw, ch_, gap = (232, 150, 16) if not L.v else (236, 170, 12)
        rows_y = (360, 560) if not L.v else (640, 850)
        def wpos(k):
            row = 0 if k < 4 else 1; n_in = 4 if row == 0 else 3; kk = k if row == 0 else k - 4
            return (L.W / 2 + (kk - (n_in - 1) / 2) * (cw + gap), rows_y[row])
        rp = {i: tt for i, tt in b["rpops"]}
        rev = b["reveal"] is not None and t >= b["reveal"]
        last = None
        for i, tt in b["rpops"]:
            if tt <= t: last = (i, tt)
        for k in range(upto):
            i = k + 1; x, y = wpos(k)
            if rp:
                if i not in rp or t < rp[i]: continue
                tt = t - rp[i]
            else: tt = bt - k * 0.16
            if tt < 0: continue
            sc = elastic(tt / 0.45); bob = math.sin(t * 2.5 + k) * 4
            hi = last is not None and last[0] == i and t - last[1] < 1.6
            if hi: sc *= 1 + 0.12 * math.sin(clamp((t - last[1]) / 0.5) * math.pi) + 0.06
            if rev and miss:   # ola de festejo
                ph = (t - b["reveal"]) - 0.5 - k * 0.12
                if 0 <= ph < 0.4: bob -= 24 * math.sin(ph / 0.4 * math.pi)
            name, cn = DAYS[k]; col = COL[cn]
            hw, hh = cw / 2 * sc, ch_ / 2 * sc
            if hw < 2: continue
            hidden = (i == miss and not rev)
            if i == miss and rev:
                rt = t - b["reveal"]; s2 = elastic(rt / 0.45); hw, hh = cw / 2 * s2, ch_ / 2 * s2
                if rt < 1.2:
                    for j in range(10):
                        a = math.radians(j * 36 + rt * 90); r2 = 90 + rt * 200
                        d.polygon(star_pts(x + r2 * math.cos(a), y + r2 * math.sin(a), 20 * (1.2 - rt), 8 * (1.2 - rt)), fill=RAINBOW[j])
            yy = y + bob
            d.rounded_rectangle([x - hw + 6, yy - hh + 9, x + hw + 6, yy + hh + 9], radius=int(26 * min(1, hw / (cw / 2))) + 1, fill=(40, 40, 60, 90))
            if hidden:
                d.rounded_rectangle([x - hw, yy - hh, x + hw, yy + hh], radius=int(26 * sc) + 1, fill=(215, 215, 228), outline=(255, 255, 255), width=7)
                outlined(d, (x, yy + math.sin(t * 6) * 5), "?", font(max(1, 120 * sc)), (255, 255, 255), sw=6)
                continue
            d.rounded_rectangle([x - hw, yy - hh, x + hw, yy + hh], radius=int(26 * hw / (cw / 2)) + 1, fill=col, outline=(255, 255, 255), width=7)
            fs = fit_font(name, cw * 0.86, 52)
            f = font(max(1, fs.size * hw / (cw / 2)))
            outlined(d, (x, yy + 18 * hh / (ch_ / 2)), name, f, (255, 255, 255), sw=max(1, int(6 * hw / (cw / 2))))
            br = 25 * hw / (cw / 2)
            if br > 4:
                d.ellipse([x - br, yy - hh * 0.62 - br, x + br, yy - hh * 0.62 + br], fill=(255, 255, 255), outline=COL["dark"], width=3)
                d.text((x, yy - hh * 0.62 + 1), str(i), font=font(br * 1.3), fill=COL["dark"], anchor="mm")
        if q_on(b, t): qmark(d, L, t)
        elif rev and miss:
            nm, cn = DAYS[miss - 1]; banner(d, L, "¡" + nm + "!", t - b["reveal"], y=L.num_c[1] - 5, size=120, col=COL[cn])
        elif last is not None and mode == "names":
            nm, cn = DAYS[last[0] - 1]
            outlined(d, (L.W / 2, L.num_c[1] - 5), nm, font(130 * elastic((t - last[1]) / 0.4) + 1), COL[cn], sw=12)
        elif last is not None and mode == "count":
            outlined(d, (L.W / 2, L.num_c[1] - 5), str(last[0]), font(150 * elastic((t - last[1]) / 0.4) + 1), RAINBOW[last[0] - 1], sw=12)
        elif hdr and bt > 0.3:
            outlined(d, (L.W / 2, L.num_c[1] - 5 + math.sin(t * 5) * 6), hdr, fit_font(hdr, L.W - 160, 96 if not L.v else 72), COL["yellow"], sw=10)
        if b["confetti"] and t >= b["confetti"]: confetti(d, L, t - b["confetti"])
    elif kind == "day":   # un día: ("scene", "day", i, [sprites (o (sprite, color))], esconder) + pop k (actividad k) + qmark + reveal + confetti
        i, objs, hide = b["args"][0], b["args"][1], (b["args"][2] if len(b["args"]) > 2 else False)
        name, cn = DAYS[i - 1]; col = COL[cn]
        rev = b["reveal"] is not None and t >= b["reveal"]
        shown = (not hide) or rev
        if not L.v: calc, csz = (720, 470), 380
        else: calc, csz = (540, 720), 420
        p0 = elastic(bt / 0.55)
        if shown:
            st = 0 if not hide else t - b["reveal"]
            sc = p0 if not hide else (0.85 + 0.15 * elastic(st / 0.5))
            paste_c(im, sprite(f"cal_{i}", csz), calc[0], calc[1] + math.sin(t * 2) * 5, sc, math.sin(t * 1.5) * 3)
            if hide and st < 1.2:
                for j in range(10):
                    a = math.radians(j * 36 + st * 90); r2 = 170 + st * 240
                    d.polygon(star_pts(calc[0] + r2 * math.cos(a), calc[1] + r2 * math.sin(a), 24 * (1.2 - st), 9 * (1.2 - st)), fill=RAINBOW[j])
        else:
            paste_c(im, sprite("cal_0", csz), calc[0], calc[1] + math.sin(t * 2) * 5, p0, math.sin(t * 1.5) * 3)
        pops = {k: tt for k, tt in b["pops"]}
        for k, o in enumerate(objs, 1):
            ok, oc = (o if isinstance(o, (list, tuple)) else (o, None))
            if not L.v:
                x = 1170 if len(objs) == 1 else 1060 + (k - 1) * 230; y = 470 + (k - 1) * 40; sz = 320 if len(objs) == 1 else 250
            else:
                x = 540 + (k - (len(objs) + 1) / 2) * 300; y = 1090; sz = 280
            if hide: tt = bt - 0.3 - k * 0.2
            elif k in pops: tt = t - pops[k]
            else: continue
            if tt < 0: continue
            paste_c(im, sprite(ok, sz, COL[oc] if oc else None), x, y + math.sin(t * 2.6 + k) * 8, elastic(tt / 0.45), math.sin(t * 2 + k) * 6)
        # fila de la semana (bolitas) para ubicar el día
        if not L.v:
            for k in range(7):
                x = 960 + (k - 3) * 70; y = 760; cur = (k + 1 == i) and shown
                rr = 30 + (4 * math.sin(t * 5) if cur else 0) if cur else 18
                c2 = COL[DAYS[k][1]] if (k + 1 <= i and shown) or (not hide and k + 1 <= i) else (225, 225, 235)
                d.ellipse([x - rr, y - rr, x + rr, y + rr], fill=c2, outline=(255, 255, 255), width=5)
                if cur: d.text((x, y + 1), str(i), font=font(rr * 1.2), fill=(255, 255, 255), anchor="mm", stroke_width=3, stroke_fill=COL["dark"])
        if q_on(b, t): qmark(d, L, t)
        elif shown:
            st = bt if not hide else t - b["reveal"]
            banner(d, L, ("¡" + name + "!") if hide else name, st, y=L.num_c[1] - 5, size=130, col=col)
        elif bt > 0.3:
            outlined(d, (L.W / 2, L.num_c[1] - 5 + math.sin(t * 5) * 6), "¿QUÉ DÍA ES?", font(96 if not L.v else 72), COL["yellow"], sw=10)
        if b["confetti"] and t >= b["confetti"]: confetti(d, L, t - b["confetti"])
    elif kind == "year":   # el año: ("scene", "year", hasta, falta|None, "TEXTO"|None, "names"|"count"|None) + rpop i + qmark + reveal + confetti
        upto, miss, hdr = b["args"][0], b["args"][1], b["args"][2]; mode = b["args"][3] if len(b["args"]) > 3 else None
        cw, ch_, gap = (214, 122, 16) if not L.v else (228, 150, 14)
        if not L.v: rows_y, per = (302, 446, 590), 4
        else: rows_y, per = (620, 790, 960, 1130), 3
        def mpos(k):
            row, kk = divmod(k, per)
            return (L.W / 2 + (10 if not L.v else 0) + (kk - (per - 1) / 2) * (cw + gap), rows_y[row])
        rp = {i: tt for i, tt in b["rpops"]}
        rev = b["reveal"] is not None and t >= b["reveal"]
        last = None
        for i, tt in b["rpops"]:
            if tt <= t: last = (i, tt)
        for k in range(upto):
            i = k + 1; x, y = mpos(k)
            if rp:
                if i not in rp or t < rp[i]: continue
                tt = t - rp[i]
            else: tt = bt - k * 0.12
            if tt < 0: continue
            sc = elastic(tt / 0.45); bob = math.sin(t * 2.5 + k) * 4
            hi = last is not None and last[0] == i and t - last[1] < 1.6
            if hi: sc *= 1 + 0.12 * math.sin(clamp((t - last[1]) / 0.5) * math.pi) + 0.06
            if rev and miss:   # ola de festejo
                ph = (t - b["reveal"]) - 0.5 - k * 0.08
                if 0 <= ph < 0.4: bob -= 22 * math.sin(ph / 0.4 * math.pi)
            name, cn = MONTHS[k]; col = COL[cn]
            hw, hh = cw / 2 * sc, ch_ / 2 * sc
            if hw < 2: continue
            hidden = (i == miss and not rev)
            if i == miss and rev:
                rt = t - b["reveal"]; s2 = elastic(rt / 0.45); hw, hh = cw / 2 * s2, ch_ / 2 * s2
                if rt < 1.2:
                    for j in range(10):
                        a_ = math.radians(j * 36 + rt * 90); r2 = 80 + rt * 190
                        d.polygon(star_pts(x + r2 * math.cos(a_), y + r2 * math.sin(a_), 20 * (1.2 - rt), 8 * (1.2 - rt)), fill=RAINBOW[j])
            yy = y + bob
            d.rounded_rectangle([x - hw + 6, yy - hh + 8, x + hw + 6, yy + hh + 8], radius=int(24 * min(1, hw / (cw / 2))) + 1, fill=(40, 40, 60, 90))
            if hidden:
                d.rounded_rectangle([x - hw, yy - hh, x + hw, yy + hh], radius=int(24 * sc) + 1, fill=(215, 215, 228), outline=(255, 255, 255), width=7)
                outlined(d, (x, yy + math.sin(t * 6) * 5), "?", font(max(1, 100 * sc)), (255, 255, 255), sw=6)
                continue
            d.rounded_rectangle([x - hw, yy - hh, x + hw, yy + hh], radius=int(24 * hw / (cw / 2)) + 1, fill=col, outline=(255, 255, 255), width=7)
            fs = fit_font(name, cw * 0.84, 44)
            f = font(max(1, fs.size * hw / (cw / 2)))
            outlined(d, (x, yy + 20 * hh / (ch_ / 2)), name, f, (255, 255, 255), sw=max(1, int(6 * hw / (cw / 2))))
            br = 23 * hw / (cw / 2)
            if br > 4:
                d.ellipse([x - br, yy - hh * 0.5 - br, x + br, yy - hh * 0.5 + br], fill=(255, 255, 255), outline=COL["dark"], width=3)
                d.text((x, yy - hh * 0.5 + 1), str(i), font=font(br * (1.3 if i < 10 else 1.05)), fill=COL["dark"], anchor="mm")
        if q_on(b, t): qmark(d, L, t)
        elif rev and miss:
            nm, cn = MONTHS[miss - 1]; banner(d, L, "¡" + nm + "!", t - b["reveal"], y=L.num_c[1] - 5, size=120 if len(nm) <= 8 else 100, col=COL[cn])
        elif last is not None and mode == "names":
            nm, cn = MONTHS[last[0] - 1]
            outlined(d, (L.W / 2, L.num_c[1] - 5), nm, font((130 if len(nm) <= 8 else 104) * elastic((t - last[1]) / 0.4) + 1), COL[cn], sw=12)
        elif last is not None and mode == "count":
            outlined(d, (L.W / 2, L.num_c[1] - 5), str(last[0]), font(150 * elastic((t - last[1]) / 0.4) + 1), COL[MONTHS[last[0] - 1][1]], sw=12)
        elif hdr and bt > 0.3:
            outlined(d, (L.W / 2, L.num_c[1] - 5 + math.sin(t * 5) * 6), hdr, fit_font(hdr, L.W - 160, 96 if not L.v else 72), COL["yellow"], sw=10)
        if b["confetti"] and t >= b["confetti"]: confetti(d, L, t - b["confetti"])
    elif kind == "month":   # un mes: ("scene", "month", i, [sprites (o (sprite, color))], esconder) + pop k + qmark + reveal + confetti
        i, objs, hide = b["args"][0], b["args"][1], (b["args"][2] if len(b["args"]) > 2 else False)
        name, cn = MONTHS[i - 1]; col = COL[cn]
        rev = b["reveal"] is not None and t >= b["reveal"]
        shown = (not hide) or rev
        if not L.v: calc, csz = (720, 470), 390
        else: calc, csz = (540, 720), 420
        p0 = elastic(bt / 0.55)
        if shown:
            st = 0 if not hide else t - b["reveal"]
            sc = p0 if not hide else (0.85 + 0.15 * elastic(st / 0.5))
            paste_c(im, sprite(f"mes_{i}", csz), calc[0], calc[1] + math.sin(t * 2) * 5, sc, math.sin(t * 1.5) * 3)
            if hide and st < 1.2:
                for j in range(10):
                    a_ = math.radians(j * 36 + st * 90); r2 = 170 + st * 240
                    d.polygon(star_pts(calc[0] + r2 * math.cos(a_), calc[1] + r2 * math.sin(a_), 24 * (1.2 - st), 9 * (1.2 - st)), fill=RAINBOW[j])
        else:
            paste_c(im, sprite("mes_0", csz), calc[0], calc[1] + math.sin(t * 2) * 5, p0, math.sin(t * 1.5) * 3)
        pops = {k: tt for k, tt in b["pops"]}
        for k, o in enumerate(objs, 1):
            ok, oc = (o if isinstance(o, (list, tuple)) else (o, None))
            if not L.v:
                x = 1170 if len(objs) == 1 else 1060 + (k - 1) * 230; y = 470 + (k - 1) * 40; sz = 320 if len(objs) == 1 else 250
            else:
                x = 540 + (k - (len(objs) + 1) / 2) * 300; y = 1090; sz = 280
            if hide: tt = bt - 0.3 - k * 0.2
            elif k in pops: tt = t - pops[k]
            else: continue
            if tt < 0: continue
            paste_c(im, sprite(ok, sz, COL[oc] if oc else None), x, y + math.sin(t * 2.6 + k) * 8, elastic(tt / 0.45), math.sin(t * 2 + k) * 6)
        if not L.v:   # fila del año (bolitas) para ubicar el mes
            for k in range(12):
                x = 1010 + (k - 5.5) * 54; y = 762; cur = (k + 1 == i) and shown
                rr = (27 + 4 * math.sin(t * 5)) if cur else 16
                c2 = COL[MONTHS[k][1]] if (k + 1 <= i and shown) or (not hide and k + 1 <= i) else (225, 225, 235)
                d.ellipse([x - rr, y - rr, x + rr, y + rr], fill=c2, outline=(255, 255, 255), width=5)
                if cur: d.text((x, y + 1), str(i), font=font(rr * (1.2 if i < 10 else 0.95)), fill=(255, 255, 255), anchor="mm", stroke_width=3, stroke_fill=COL["dark"])
        if q_on(b, t): qmark(d, L, t)
        elif shown:
            st = bt if not hide else t - b["reveal"]
            banner(d, L, ("¡" + name + "!") if hide else name, st, y=L.num_c[1] - 5, size=130 if len(name) <= 8 else 108, col=col)
        elif bt > 0.3:
            outlined(d, (L.W / 2, L.num_c[1] - 5 + math.sin(t * 5) * 6), "¿QUÉ MES ES?", font(96 if not L.v else 72), COL["yellow"], sw=10)
        if b["confetti"] and t >= b["confetti"]: confetti(d, L, t - b["confetti"])
    elif kind == "gone":   # ¿qué falta? (memoria): ("scene", "gone", [(objeto, color|None)...], idx_falta, "TEXTO", color) + sa (cierra el telón) + sb (abre: falta uno) + qmark + reveal
        items, miss, lab, cn = b["args"][0], b["args"][1], b["args"][2], b["args"][3]; n = len(items)
        if L.v:
            size = 300
            pos = ([(L.W / 2 - 215, 730), (L.W / 2 + 215, 730), (L.W / 2, 1040)] if n == 3 else
                   [(L.W / 2 + (-210 if k % 2 == 0 else 210), 720 + (k // 2) * 320) for k in range(n)])
            box = (50, 545, L.W - 50, 1215)
        else:
            sp = min(300, 1000 / n); size = int(min(250, sp * 0.85))
            pos = [(L.W / 2 + 20 + (k - (n - 1) / 2) * sp, (L.stage[1] + L.stage[3]) / 2 + 50) for k in range(n)]
            box = (L.stage[0] - 20, L.stage[1] + 60, L.stage[2] + 20, L.stage[3] + 40)
        sa, sb = b["sa"], b["sb"]
        opened = sb is not None and t >= sb
        rev = b["reveal"] is not None and t >= b["reveal"]
        for k, ((sk, col), (x, y)) in enumerate(zip(items, pos)):
            tt = bt - 0.2 - k * 0.2
            if tt < 0: continue
            bob = math.sin(t * 2.5 + k) * 6; sc = elastic(tt / 0.45); rot = math.sin(t * 2 + k) * 4
            if opened and k == miss and not rev:
                h = size * 0.40 * elastic((t - sb) / 0.6)
                d.rounded_rectangle([x - h, y - h, x + h, y + h], radius=int(h * 0.25) + 1, fill=(215, 215, 228), outline=(255, 255, 255), width=8)
                outlined(d, (x, y + math.sin(t * 6) * 6), "?", font(max(1, h * 1.4)), (255, 255, 255), sw=6)
                continue
            if rev and k == miss:
                rt = t - b["reveal"]; sc = elastic(rt / 0.45) * (1.08 + 0.06 * math.sin(rt * 7)); rr = size * 0.58
                d.ellipse([x - rr, y - rr, x + rr, y + rr], fill=(255, 248, 210, 235), outline=COL["yellow"], width=12)
                if rt < 1.2:
                    for j in range(10):
                        a = j * 36 + rt * 90; r2 = size * 0.55 + rt * 220
                        d.polygon(star_pts(x + r2 * math.cos(math.radians(a)), y + r2 * math.sin(math.radians(a)), 22 * (1.2 - rt), 9 * (1.2 - rt)), fill=RAINBOW[j])
            paste_c(im, sprite(sk, size, color=COL[col] if col else None), x, y + bob, sc, rot, alpha=0.4 if (rev and k != miss) else 1.0)
        # telón que se cierra (ojitos cerrados) y se vuelve a abrir
        cp = 0.0
        if sa is not None and t >= sa:
            cp = ease((t - sa) / 0.55) if not opened else 1 - ease((t - sb) / 0.55)
        if cp > 0.01:
            x0, y0, x1, y1 = box; mid = (x0 + x1) / 2; half = (x1 - x0) / 2 * cp
            d.rounded_rectangle([x0 - 10, y0 - 34, x1 + 10, y0 + 6], radius=14, fill=(150, 30, 60), outline=COL["dark"], width=5)
            for side in (-1, 1):
                ex = x0 + half if side < 0 else x1 - half; a0, a1 = (x0, ex) if side < 0 else (ex, x1)
                nf = 6; fw = (a1 - a0) / nf
                for f in range(nf):
                    fx = a0 + f * fw
                    d.rectangle([fx, y0, fx + fw + 1, y1], fill=(225, 50, 80) if f % 2 == 0 else (195, 35, 65))
                    d.ellipse([fx, y1 - fw * 0.35, fx + fw, y1 + fw * 0.35], fill=(225, 50, 80) if f % 2 == 0 else (195, 35, 65))
                d.line([(ex, y0), (ex, y1)], fill=COL["yellow"], width=8)
            if cp > 0.95:
                for j in range(6):
                    a = j * 60 + t * 60; rr = 150
                    d.polygon(star_pts(mid + rr * math.cos(math.radians(a)), (y0 + y1) / 2 + rr * math.sin(math.radians(a)) * 0.7, 26, 10), fill=COL["yellow"])
                f = fit_font("¡OJITOS", (x1 - x0) * 0.8, 110)
                outlined(d, (mid, (y0 + y1) / 2 - 55), "¡OJITOS", f, (255, 255, 255), sw=10)
                outlined(d, (mid, (y0 + y1) / 2 + 55), "CERRADOS!", fit_font("CERRADOS!", (x1 - x0) * 0.8, 110), (255, 255, 255), sw=10)
        # textos de arriba
        yy = L.num_c[1] + math.sin(t * 5) * 6
        if rev: banner(d, L, lab, t - b["reveal"], size=130 if len(lab) <= 10 else 105, col=COL[cn])
        elif q_on(b, t):
            if L.v: qmark(d, L, t)
            else: outlined(d, (L.W / 2 + 20, yy - 10), "¿QUÉ FALTA?", font(90), COL["yellow"], sw=10)
        elif bt > 0.5 and (sa is None or t < sa):
            outlined(d, (L.W / 2 + (0 if L.v else 20), yy - (0 if L.v else 10)), "¡MIRA BIEN!", font(100 if L.v else 90), (255, 255, 255), sw=10)
    elif kind == "story":   # cuento: ("scene", "story", fondo, [(sprite, color|None, x, y, tam, aparece_pop, desaparece_pop|None)...], [(pop, "TEXTO", color)...]) + pop k + confetti
        setting, items, caps = b["args"][0], b["args"][1], b["args"][2]
        def SX(x): return x if not L.v else 540 + (x - 960) * 0.95
        def SY(y): return y if not L.v else y + 430
        pops = {k: tt for k, tt in b["pops"]}
        if setting == "picnic":   # mantel a cuadros en perspectiva
            y0, y1, xa0, xa1, xb0, xb1 = SY(612), SY(772), SX(860), SX(1380), SX(800), SX(1440)
            rows, cols = 3, 7
            for rr in range(rows):
                ya, yb = y0 + (y1 - y0) * rr / rows, y0 + (y1 - y0) * (rr + 1) / rows
                ka, kb = rr / rows, (rr + 1) / rows
                la, ra = xa0 + (xb0 - xa0) * ka, xa1 + (xb1 - xa1) * ka
                lb, rb = xa0 + (xb0 - xa0) * kb, xa1 + (xb1 - xa1) * kb
                for cc in range(cols):
                    p0a, p1a = la + (ra - la) * cc / cols, la + (ra - la) * (cc + 1) / cols
                    p0b, p1b = lb + (rb - lb) * cc / cols, lb + (rb - lb) * (cc + 1) / cols
                    d.polygon([(p0a, ya), (p1a, ya), (p1b, yb), (p0b, yb)], fill=(235, 60, 70) if (rr + cc) % 2 == 0 else (255, 255, 255))
            d.line([(xa0, y0), (xa1, y0), (xb1, y1), (xb0, y1), (xa0, y0)], fill=(200, 40, 55), width=5)
        for k, it in enumerate(items):
            sk, cn, x, y, sz, shw, hid = it
            if shw == 0: tt = bt - 0.15 - k * 0.12
            elif shw in pops: tt = t - pops[shw]
            else: continue
            if tt < 0: continue
            sc = elastic(tt / 0.45)
            if hid is not None and hid in pops and t >= pops[hid]:
                sc *= max(0.0, 1 - (t - pops[hid]) / 0.3)
                if sc <= 0.01: continue
            mood = sk in ("carafeliz", "caratriste")
            if mood:   # globito de emoción
                rr_ = sz * 0.62 * sc
                d.ellipse([SX(x) - rr_, SY(y) - rr_, SX(x) + rr_, SY(y) + rr_], fill=(255, 255, 255, 235), outline=COL["dark"], width=5)
                d.polygon([(SX(x) - rr_ * 0.45, SY(y) + rr_ * 0.8), (SX(x) - rr_ * 0.95, SY(y) + rr_ * 1.35), (SX(x) - rr_ * 0.05, SY(y) + rr_ * 0.95)], fill=(255, 255, 255, 235))
            swing_d = None
            if "~" in sk: sk, dd_ = sk.split("~"); swing_d = float(dd_ or 0)   # "pato~130": se hamaca colgado del punto (x, y) a 130 px
            still = sk in ("arbol", "canasta", "columpio", "tobogan") or sk.startswith("ord_") or setting in ("robot", "cuerpo") or (sk.startswith("cu_") and sk not in ("cu_ojo", "cu_nariz", "cu_boca", "cu_oreja", "cu_pie"))   # robot de formas: piezas quietas
            bob = 0 if still else math.sin(t * 2.5 + k) * 6
            rot = 0 if still else math.sin(t * 2 + k) * 4
            sxo = 0
            if sk == "hamaca" or swing_d is not None:
                a_ = 0.36 * math.sin(t * 2.4); rot = math.degrees(a_); bob = 0
                if swing_d: sxo = swing_d * math.sin(a_); bob = swing_d * math.cos(a_)
            spr_ = mini_char(sk, sz) if sk in ("pipo", "tula") else sprite(sk, sz, COL[cn] if cn else None)
            paste_c(im, spr_, SX(x) + sxo, SY(y) + bob, sc, rot)
            if sk == "caratriste" and sc > 0.5:   # lagrimita
                ph = (t * 0.6) % 1; lx = SX(x) + sz * 0.22; ly = SY(y) + sz * 0.02 + ph * sz * 0.3; lr = sz * 0.05
                d.polygon([(lx, ly - lr * 1.8), (lx + lr, ly), (lx - lr, ly)], fill=(110, 180, 250, int(255 * (1 - ph))))
                d.ellipse([lx - lr, ly - lr, lx + lr, ly + lr], fill=(110, 180, 250, int(255 * (1 - ph))))
            if sk == "carafeliz" and sc > 0.5:   # corazoncitos que suben
                for j in range(3):
                    ph = (t * 0.5 + j / 3) % 1; hx = SX(x) + (j - 1) * sz * 0.45 + math.sin(t * 3 + j) * 10; hy = SY(y) - sz * 0.5 - ph * 140
                    heart(d, hx, hy, 16 + 6 * (1 - ph), COL["pink"])
        cur = None
        for pk, txt, cn in caps:
            tt = (b["start"] + 0.4) if pk == 0 else pops.get(pk)
            if tt is not None and t >= tt and (cur is None or tt >= cur[0]): cur = (tt, txt, cn)
        if q_on(b, t): qmark(d, L, t)
        elif cur: banner(d, L, cur[1], t - cur[0], y=L.num_c[1] - 5, size=(120 if len(cur[1]) <= 11 else 96 if len(cur[1]) <= 16 else 80) if not L.v else 76, col=COL[cur[2]])
        if b["confetti"] and t >= b["confetti"]: confetti(d, L, t - b["confetti"])
    elif kind == "share":   # repartir: ("scene", "share", objeto, n, [dueños], "TEXTO", color|None) + rpop i (vuela la i) o sc (reparte solo) + qmark + numeral m + confetti
        ok, n, owners, hdr = b["args"][0], b["args"][1], b["args"][2], b["args"][3]
        cn = b["args"][4] if len(b["args"]) > 4 else None
        k_ = len(owners); m = math.ceil(n / k_)
        if not L.v:
            rowy = 330; gap = min(140, 700 / max(1, n - 1)); rowx = [960 + 20 + (i - (n - 1) / 2) * gap for i in range(n)]
            platey = 700; px = {2: [790, 1190], 3: [780, 1030, 1280]}.get(k_, [960 + (j - (k_ - 1) / 2) * 260 for j in range(k_)])
            iy = 520; osz = 120 if n <= 6 else 105
        else:
            rowy = 700; gap = min(130, 820 / max(1, n - 1)); rowx = [540 + (i - (n - 1) / 2) * gap for i in range(n)]
            platey = 1130; px = {2: [330, 750], 3: [220, 540, 860]}.get(k_, [540 + (j - (k_ - 1) / 2) * 300 for j in range(k_)])
            iy = 950; osz = 115
        spr = sprite(ok, osz, COL[cn] if cn else None)
        # dueños y platos
        for j, ow in enumerate(owners):
            tt = bt - 0.2 - j * 0.15
            if tt < 0: continue
            sc = elastic(tt / 0.45)
            paste_c(im, owner_icon(ow), px[j], iy + math.sin(t * 2.4 + j) * 5, sc)
            paste_c(im, sprite("plato", 250 if k_ <= 2 else 220), px[j], platey, sc)
        # cuándo vuela cada uno
        fly = {}
        for i, tt in b["rpops"]: fly[i] = tt
        if b["sc"] is not None:
            for i in range(1, n + 1): fly.setdefault(i, b["sc"] + (i - 1) * 0.55)
        cnt = [0] * k_
        for i in range(1, n + 1):
            j = (i - 1) % k_; slot = (i - 1) // k_
            sp_ = 62 if m <= 3 else 50
            ex = px[j] + (slot - (m - 1) / 2) * sp_; ey = platey - 28 - (slot % 2) * 8
            sx_, sy_ = rowx[i - 1], rowy
            app = bt - 0.4 - (i - 1) * 0.08
            if app < 0: continue
            sc = elastic(app / 0.45)
            if i in fly and t >= fly[i]:
                p = ease((t - fly[i]) / 0.6)
                x = sx_ + (ex - sx_) * p; y = sy_ + (ey - sy_) * p - math.sin(math.pi * p) * 130
                if p >= 1: cnt[j] += 1
                paste_c(im, spr, x, y + (math.sin(t * 2.5 + i) * 3 if p >= 1 else 0), sc * (1 - 0.18 * p), math.sin(t * 2 + i) * 4)
            else:
                paste_c(im, spr, sx_, sy_ + math.sin(t * 2.5 + i) * 6, sc, math.sin(t * 2 + i) * 4)
        num = b["numeral"]
        if num and t >= num[1]:
            for j in range(k_):
                badge(d, px[j] + (115 if k_ <= 2 else 100), platey - 85, str(cnt[j] or num[0]), r=int(44 * min(1, elastic((t - num[1]) / 0.45))) + 1, col=RAINBOW[(num[0] - 1) % 10], tc=(255, 255, 255))
            banner(d, L, f"¡{num[0]} PARA CADA UNO!", t - num[1], y=L.num_c[1] - 5, size=96 if not L.v else 70, col=COL["yellow"])
        elif q_on(b, t): qmark(d, L, t)
        elif bt > 0.3:
            outlined(d, (L.W / 2 + (20 if not L.v else 0), L.num_c[1] - 5 + math.sin(t * 5) * 6), hdr, fit_font(hdr, L.W - 200, 92 if not L.v else 70), COL["yellow"], sw=10)
        if b["confetti"] and t >= b["confetti"]: confetti(d, L, t - b["confetti"])
    elif kind == "emo":   # emoción: ("scene", "emo", "emo_feliz", "¡FELIZ!", color, [sprites de situaciones]) + qmark + reveal + pop k
        fk, lab, cn = b["args"][0], b["args"][1], b["args"][2]; sits = b["args"][3] if len(b["args"]) > 3 else []
        cx = (L.stage[0] + L.stage[2]) / 2 + 10; cy = (L.stage[1] + L.stage[3]) / 2 + (55 if not L.v else 90)
        sz = 460 if not L.v else 640
        rev = b["reveal"] is not None and t >= b["reveal"]
        pops = [(k, tt) for k, tt in b["pops"] if tt <= t]
        sh = ease((t - pops[0][1]) / 0.6) if pops else 0.0
        fx = cx - (240 if not L.v else 0) * sh; fy = cy - (0 if not L.v else 170) * sh; fs = 1 - 0.22 * sh
        bounce = abs(math.sin(t * 4)) * 14 if fk == "emo_feliz" else math.sin(t * 2.5) * 6
        shake = math.sin(t * 30) * 4 if fk in ("emo_asustado", "emo_enojado") and not sh else 0
        paste_c(im, sprite(fk, sz), fx + shake, fy - bounce, elastic(bt / 0.5) * fs * (1 + (0.04 * math.sin(t * 4) if rev else 0)), math.sin(t * 2) * 3)
        if rev:
            rt = t - b["reveal"]
            if rt < 1.2:
                for k in range(10):
                    a = k * 36 + rt * 90; rr = 190 + rt * 250
                    d.polygon(star_pts(fx + rr * math.cos(math.radians(a)), fy + rr * math.sin(math.radians(a)), 26 * (1.2 - rt), 10 * (1.2 - rt)), fill=RAINBOW[k])
            banner(d, L, lab, rt, size=130 if len(lab) <= 10 else 104, col=COL[cn])
        elif q_on(b, t) and bt > 0.3:
            outlined(d, (L.W / 2 + 10, L.num_c[1] + math.sin(t * 6) * 10), "¿CÓMO SE SIENTE?", font(96 if not L.v else 80), COL["yellow"], sw=10)
        for k, tt in pops:
            sk = sits[k - 1]; ns = len(sits); ssz = (250 if ns <= 2 else 165) if not L.v else (300 if ns <= 2 else 250)
            if not L.v: x, y = cx + 250, cy + (-20 if ns <= 2 else 40) + (k - 1 - (ns - 1) / 2) * (290 if ns <= 2 else 195)
            else: x, y = L.W / 2 + (k - 1 - (ns - 1) / 2) * (380 if ns <= 2 else 310), cy + 300
            pr = elastic((t - tt) / 0.5)
            d.ellipse([x - ssz * 0.62 * pr, y - ssz * 0.62 * pr, x + ssz * 0.62 * pr, y + ssz * 0.62 * pr], fill=(255, 255, 255, 200), outline=COL[cn], width=8)
            paste_c(im, sprite(sk, ssz), x, y + math.sin(t * 3 + k) * 6, pr, math.sin(t * 2 + k) * 4)
    elif kind == "efind":   # ¿cómo se siente?: ("scene", "efind", situación, [caritas], idx, "¡TRISTE!", color) + qmark + reveal
        sk, faces, idx, lab, cn = b["args"][0], b["args"][1], b["args"][2], b["args"][3], b["args"][4]
        cx = (L.stage[0] + L.stage[2]) / 2 + 10
        rev = b["reveal"] is not None and t >= b["reveal"]
        sy = 370 if not L.v else 760; ssz = 290 if not L.v else 420; pw = ssz * 0.62
        p = elastic(bt / 0.5)
        if p > 0:
            d.rounded_rectangle([cx - pw * 1.25 * p, sy - pw * p, cx + pw * 1.25 * p, sy + pw * p], radius=int(40 * p), fill=(255, 255, 255, 215), outline=COL[cn], width=8)
            paste_c(im, sprite(sk, ssz), cx, sy + math.sin(t * 2.5) * 6, p, math.sin(t * 2) * 3)
        if rev: banner(d, L, lab, t - b["reveal"], size=120 if len(lab) <= 11 else 100, col=COL[cn])
        elif bt > 0.3: outlined(d, (L.W / 2 + 10, L.num_c[1] + (math.sin(t * 6) * 10 if q_on(b, t) else 0)), (b["args"][5] if len(b["args"]) > 5 else "¿CÓMO SE SIENTE?"), font(92 if not L.v else 80), COL["yellow"], sw=10)
        fy = 665 if not L.v else 1130; fsz = 200 if not L.v else 250; gap = 260 if not L.v else 320
        for k, fk in enumerate(faces):
            x = cx + (k - (len(faces) - 1) / 2) * gap; y = fy + math.sin(t * 2.6 + k) * 7; tt = bt - 0.6 - k * 0.22
            if tt < 0: continue
            sc = elastic(tt / 0.45); al = 1.0
            if rev:
                if k == idx:
                    rt = t - b["reveal"]; sc *= 1.18 + 0.07 * math.sin(rt * 6)
                    rr = fsz * 0.68 + 5 * math.sin(t * 6); d.ellipse([x - rr, y - rr, x + rr, y + rr], fill=(255, 255, 255, 210), outline=COL["yellow"], width=14)
                else: al = 0.35
            paste_c(im, sprite(fk, fsz), x, y, sc, math.sin(t * 2 + k) * 4, alpha=al)
    elif kind == "breathe":   # respira conmigo: ("scene", "breathe", n) + rpop i (impar: huele la flor / par: sopla la vela) + confetti
        n = b["args"][0] if b["args"] else 6; last = None
        for i, tt in b["rpops"]:
            if tt <= t: last = (i, tt)
        cx = L.W / 2 + 10; cy = (L.stage[1] + L.stage[3]) / 2 + (60 if not L.v else 100)
        if last is None:
            banner(d, L, "¡RESPIRA CONMIGO!", bt, y=L.H * 0.36, size=110 if not L.v else 80, col=COL["green"])
            paste_c(im, sprite("flor", 220), cx - 170, cy + 120, elastic((bt - 0.5) / 0.5), math.sin(t * 2) * 5)
            paste_c(im, sprite("vela", 220), cx + 170, cy + 120, elastic((bt - 0.8) / 0.5), math.sin(t * 2 + 1) * 5)
        else:
            i, tt = last; rt = t - tt; inh = i % 2 == 1
            pr = ease(rt / 3.6); R = (150 + 170 * pr) if inh else (320 - 170 * pr)
            if not L.v: R *= 0.95
            col = (255, 190, 225) if inh else (255, 220, 150)
            for k, a_ in enumerate((50, 80, 120)):
                rr = R * (1 - k * 0.14); d.ellipse([cx - rr, cy - rr, cx + rr, cy + rr], fill=col + (a_,))
            d.ellipse([cx - R, cy - R, cx + R, cy + R], outline=(255, 255, 255), width=8)
            paste_c(im, sprite("flor" if inh else "vela", 250), cx, cy + math.sin(t * 2.5) * 5, elastic(rt / 0.5), (math.sin(t * 9) * 6 * (1 - pr)) if not inh else 0)
            txt = "¡HUELE LA FLOR!" if inh else "¡SOPLA LA VELA!"
            outlined(d, (L.W / 2 + 10, L.num_c[1]), txt, font((100 if not L.v else 84) * elastic(rt / 0.5) + 1), COL["pink"] if inh else COL["orange"], sw=10)
            sub = "INHALA…" if inh else "EXHALA…"
            if rt > 0.5: outlined(d, (cx, cy + R + 50 if not L.v else cy + 380), sub, font(54), (255, 255, 255), sw=8)
            if not inh and rt < 3.2:   # soplido
                for k in range(5):
                    ph = (rt * 1.4 + k * 0.2) % 1.0; x = cx - 70 - ph * 260; y = cy - 80 + (k - 2) * 26
                    d.line([(x, y), (x - 60, y)], fill=(255, 255, 255, int(220 * (1 - ph))), width=7)
            for k in range(n):
                x = L.W / 2 + 20 + (k - (n - 1) / 2) * 70; y = 38 if not L.v else L.H * 0.06 + 30
                done = any(j == k + 1 and tj <= t for j, tj in b["rpops"])
                d.ellipse([x - 20, y - 20, x + 20, y + 20], fill=(COL["pink"] if k % 2 == 0 else COL["orange"]) if done else (255, 255, 255, 150), outline=(255, 255, 255), width=4)
        if b["confetti"] and t >= b["confetti"]: confetti(d, L, t - b["confetti"])
    elif kind == "down":   # contar hacia atrás: ("scene", "down", n, objeto, "TEXTO", color|"multi"|None) + rpop i (se va el i) + qmark + numeral m (hay/quedan m) + confetti
        n, ok = b["args"][0], b["args"][1]
        hdr = b["args"][2] if len(b["args"]) > 2 else None
        cn = b["args"][3] if len(b["args"]) > 3 else None
        size = 270 if n <= 4 else 235 if n <= 6 else 205 if n <= 8 else 185
        box = L.stage if not L.v else (L.stage[0], L.stage[1] - 60, L.stage[2], L.stage[3])
        if not L.v: box = (box[0], box[1] + 40, box[2], box[3])
        pos = grid_positions(n, box, size)
        gone = {i: tt for i, tt in b["rpops"]}
        for i, (x, y) in enumerate(pos, 1):
            app = bt - 0.2 - (i - 1) * 0.08
            if app < 0: continue
            col = RAINBOW[(i - 1) % 10] if cn == "multi" else (COL[cn] if cn else None)
            spr = sprite(ok, size, col)
            sc = elastic(app / 0.45)
            wob = math.sin(t * 2.5 + i) * (6 if ok in ("globo", "burbuja", "pez") else 3)
            rot = math.sin(t * 2 + i) * (7 if ok in ("globo", "pez") else 3)
            if i in gone and t >= gone[i]:
                lt = t - gone[i]
                if ok == "globo":   # sube volando
                    if lt < 2.2: paste_c(im, spr, x + math.sin(lt * 3) * 30, y - lt ** 1.5 * 420, sc, rot, alpha=max(0.0, 1 - max(0, lt - 1.3) / 0.9))
                elif ok == "pez":   # se va nadando
                    if lt < 1.8: paste_c(im, spr, x - lt ** 1.4 * 700, y + math.sin(lt * 8) * 14, sc, rot, alpha=max(0.0, 1 - max(0, lt - 1.0) / 0.8))
                elif ok == "burbuja":   # ¡pop!
                    if lt < 0.15: paste_c(im, spr, x, y, sc * (1 + lt * 2), 0)
                    elif lt < 0.6:
                        p = (lt - 0.15) / 0.45; r0 = size * 0.42 * (1 + p * 0.6); ln = 34 * (1 - p) + 8
                        for a in range(8):
                            ang = a * math.pi / 4; ca, sa = math.cos(ang), math.sin(ang)
                            d.line([(x + ca * r0, y + sa * r0), (x + ca * (r0 + ln), y + sa * (r0 + ln))], fill=(255, 255, 255), width=8)
                elif ok == "estrella":   # estrella fugaz
                    if lt < 1.6: paste_c(im, spr, x + lt * 320, y - lt ** 1.3 * 500, sc * max(0.2, 1 - lt * 0.4), lt * 360, alpha=max(0.0, 1 - max(0, lt - 0.9) / 0.7))
                else:   # se lo comen: gira y se achica (¡ñam!)
                    if lt < 0.6: paste_c(im, spr, x, y, sc * (1 - lt / 0.6), lt * 300)
                continue
            paste_c(im, spr, x, y + wob, sc, rot)
        last_gone = max([tt for i, tt in b["rpops"] if tt <= t], default=-1.0)
        num = b["numeral"]
        if q_on(b, t): qmark(d, L, t)
        elif num and t >= num[1] and num[1] >= last_gone:
            m = num[0]; before = any(tt <= num[1] for i, tt in b["rpops"])
            txt = (f"¡QUEDAN {m}!" if m > 1 else "¡QUEDA 1!" if m == 1 else "¡CERO! ¡NINGUNO!") if before else f"¡HAY {m}!"
            banner(d, L, txt, t - num[1], y=L.num_c[1] - 5, size=120 if not L.v else 90, col=COL["yellow"] if m else COL["pink"])
        elif hdr and bt > 0.3:
            outlined(d, (L.W / 2 + (20 if not L.v else 0), L.num_c[1] - 5 + math.sin(t * 5) * 6), hdr, fit_font(hdr, L.W - 200, 100 if not L.v else 72), COL["cyan"], sw=10)
        if b["confetti"] and t >= b["confetti"]: confetti(d, L, t - b["confetti"])
    elif kind == "syl":   # sílabas: ("scene", "syl", "M", ["A","E","I","O","U"]) + rpop i (la vocal i se junta con la consonante) + confetti
        cons, vows = b["args"][0], b["args"][1]
        cx = (L.stage[0] + L.stage[2]) / 2 + 30 if not L.v else L.W / 2
        cy = (L.stage[1] + L.stage[3]) / 2 - (10 if not L.v else 40)
        sz = 280 if not L.v else 300; done = [(i, tt) for i, tt in b["rpops"] if t >= tt]
        cur = done[-1] if done else None
        off = ease((t - done[0][1]) / 0.5) if done else 0.0
        paste_c(im, sprite("L_" + cons, sz), cx - sz * 0.5 * off, cy + math.sin(t * 3) * 8, elastic(bt / 0.6), math.sin(t * 2.2) * 3)
        nv = len(vows); rs = 140 if not L.v else 175; ry = (L.stage[3] - 25) if not L.v else (L.stage[3] + 40); rsz = 120 if not L.v else 145
        for k, v in enumerate(vows):
            rx = cx + (70 if not L.v else 0) + (k - (nv - 1) / 2) * rs; tt = bt - 0.5 - k * 0.12
            if tt < 0: continue
            if cur and cur[0] == k + 1:   # la vocal actual vuela hasta la consonante
                p = ease((t - cur[1]) / 0.5); x = rx + (cx + sz * 0.5 - rx) * p; y = ry + (cy - ry) * p - math.sin(p * math.pi) * 90
                paste_c(im, sprite("L_" + v, rsz), x, y + math.sin(t * 3 + 1) * 8 * p, (1 + (sz / rsz - 1) * p) * (1 + 0.05 * math.sin((t - cur[1]) * 7) * p))
                continue
            used = any(i == k + 1 for i, _ in done)
            paste_c(im, sprite("L_" + v, rsz), rx, ry + math.sin(t * 3 + k) * 5, elastic(tt / 0.45), 0, alpha=0.35 if used else 1.0)
        if cur:
            rt = t - cur[1] - 0.45
            if 0 < rt < 1.1:
                for k in range(10):
                    a = k * 36 + rt * 90; rr = 160 + rt * 260
                    d.polygon(star_pts(cx + rr * math.cos(math.radians(a)), cy + rr * 0.8 * math.sin(math.radians(a)), 24 * (1.1 - rt), 9 * (1.1 - rt)), fill=RAINBOW[k])
            if rt > 0: syl_text(d, L.W / 2 + (30 if not L.v else 0), L.num_c[1] - 5, cons, vows[cur[0] - 1], 170 if not L.v else 150, elastic(rt / 0.5), t)
        elif bt > 0.4:
            outlined(d, (L.W / 2 + (30 if not L.v else 0), L.num_c[1] - 5 + math.sin(t * 5) * 6), f"¡LA {cons} Y LAS VOCALES!", fit_font(f"¡LA {cons} Y LAS VOCALES!", L.W - 260, 90 if not L.v else 70), COL["cyan"], sw=10)
        if b["confetti"] and t >= b["confetti"]: confetti(d, L, t - b["confetti"])
    elif kind == "sylq":   # ¿cómo suena?: ("scene", "sylq", "P", "O") + qmark + reveal
        cons, v = b["args"][0], b["args"][1]
        cx = (L.stage[0] + L.stage[2]) / 2 + 30 if not L.v else L.W / 2; cy = (L.stage[1] + L.stage[3]) / 2 + (30 if not L.v else 0)
        sz = 290 if not L.v else 320; rev = b["reveal"] is not None and t >= b["reveal"]
        bump = (0.08 * math.sin((t - b["reveal"]) * 7) * max(0, 1 - (t - b["reveal"]) / 1.5)) if rev else 0
        paste_c(im, sprite("L_" + cons, sz), cx - sz * 0.52, cy + math.sin(t * 3) * 8, elastic(bt / 0.5) * (1 + bump), math.sin(t * 2) * 3)
        paste_c(im, sprite("L_" + v, sz), cx + sz * 0.52, cy + math.sin(t * 3 + 1) * 8, elastic((bt - 0.35) / 0.5) * (1 + bump), math.sin(t * 2 + 1) * 3)
        if rev:
            rt = t - b["reveal"]
            if rt < 1.2:
                for k in range(10):
                    a = k * 36 + rt * 90; rr = 200 + rt * 260
                    d.polygon(star_pts(cx + rr * math.cos(math.radians(a)), cy + rr * 0.8 * math.sin(math.radians(a)), 26 * (1.2 - rt), 10 * (1.2 - rt)), fill=RAINBOW[k])
            syl_text(d, L.W / 2 + (30 if not L.v else 0), L.num_c[1] - 5, cons, v, 170 if not L.v else 150, elastic(rt / 0.5), t)
        elif q_on(b, t) or bt > 0.8:
            outlined(d, (L.W / 2 + (30 if not L.v else 0), L.num_c[1] - 5 + math.sin(t * 6) * 8), "¿CÓMO SUENA?", font(110 if not L.v else 90), COL["yellow"], sw=11)
    elif kind == "sylword":   # palabras con sílabas: ("scene", "sylword", ["MA", "MÁ"], "MAMÁ", icono|None, "M") + rpop i (aparece la sílaba i) + reveal (se juntan)
        sy, wd, ic, ch = b["args"][0], b["args"][1], b["args"][2], b["args"][3]
        cx = (L.stage[0] + L.stage[2]) / 2 + 30 if not L.v else L.W / 2; cy = (L.stage[1] + L.stage[3]) / 2 - (30 if not L.v else 60)
        rev = b["reveal"] is not None and t >= b["reveal"]; j = ease((t - b["reveal"]) / 0.5) if rev else 0.0
        shown = dict(b["rpops"]); n = len(sy); cw, chh = (250, 200) if not L.v else (260, 210)
        for k, s in enumerate(sy):
            if (k + 1) not in shown or t < shown[k + 1]: continue
            p = elastic((t - shown[k + 1]) / 0.5); sep = (cw + 70) * (1 - j) + cw * j
            x = cx + (k - (n - 1) / 2) * sep; y = cy + math.sin(t * 3 + k) * 8 * (1 - j)
            w2, h2 = cw / 2 * p, chh / 2 * p; col = COL[VCOL.get(ch, "red")] if k == 0 else COL[["orange", "green", "purple"][k % 3]]
            d.rounded_rectangle([x - w2, y - h2, x + w2, y + h2], radius=int(36 * p) + 1, fill=(255, 255, 255), outline=col, width=max(1, int(12 * p)))
            outlined(d, (x, y + 4), s, font(max(1, 118 * p)), col, sw=max(1, int(8 * p)))
        if rev:
            rt = t - b["reveal"]
            big_word(d, L, wd, ch, rt - 0.3, L.num_c[1] - 5, 150 if not L.v else 120)
            if ic:
                spr_ = owner_icon("pipo") if ic == "pipo" else sprite(ic, 210 if not L.v else 240)
                paste_c(im, spr_, cx, cy + (chh / 2 + 140 if not L.v else chh / 2 + 170) + math.sin(t * 3) * 6, elastic((rt - 0.5) / 0.5), math.sin(t * 2) * 4)
            if rt < 1.3:
                for k in range(12):
                    a = k * 30 + rt * 80; rr = 220 + rt * 280
                    d.polygon(star_pts(cx + rr * math.cos(math.radians(a)), cy + rr * 0.7 * math.sin(math.radians(a)), 24 * (1.3 - rt), 9 * (1.3 - rt)), fill=RAINBOW[k % 10])
        if b["confetti"] and t >= b["confetti"]: confetti(d, L, t - b["confetti"])
    elif kind == "veh":   # vehículo que llega: ("scene", "veh", sprite, "¡BIP, BIP!", "AUTO", color, "road"|"rail"|"water"|"air"|"up") + qmark (¿qué es?) + reveal (nombre) + sa (sonido)
        vk, snd, name, cn, mode = b["args"][:5]
        cx = (L.stage[0] + L.stage[2]) / 2 + 20
        sz = 470 if not L.v else 640; rr_ = 0.324 * sz
        gy = 715 if not L.v else 1200
        if mode == "road":
            d.rectangle([0, gy - 58, L.W, gy + 58], fill=(112, 112, 128))
            for yy in (gy - 58, gy + 50): d.rectangle([0, yy, L.W, yy + 8], fill=(240, 240, 245))
            for x in range(-40, L.W + 160, 170): d.rounded_rectangle([x, gy - 6, x + 95, gy + 6], radius=5, fill=(255, 226, 90))
        elif mode == "rail":
            d.rectangle([0, gy - 30, L.W, gy + 40], fill=(186, 160, 120))
            for x in range(-20, L.W + 60, 62): d.rounded_rectangle([x, gy - 22, x + 30, gy + 32], radius=4, fill=(130, 85, 50))
            d.rectangle([0, gy - 30, L.W, gy - 16], fill=(150, 150, 168)); d.rectangle([0, gy - 18, L.W, gy - 14], fill=(110, 110, 125))
        elif mode == "water":
            pts = [(x, gy - 40 + 12 * math.sin(x / 70 + t * 2)) for x in range(0, L.W + 20, 20)]
            d.polygon(pts + [(L.W, L.H), (0, L.H)], fill=(80, 160, 235))
            d.line(pts, fill=(200, 235, 255), width=8)
        p = ease(bt / 1.3)
        if mode in ("road", "rail", "water"):
            x = -sz * 0.7 + (cx + sz * 0.7) * p
            cy = (gy + 4 - 0.96 * rr_) if mode == "road" else (gy - 30 - 1.0 * rr_) if mode == "rail" else (gy + 28 - 0.85 * rr_)
            bob = (abs(math.sin(t * 12)) * -4 if p < 0.98 else math.sin(t * 3) * 1.5) if mode != "water" else math.sin(t * 2.2) * 6
            rot = math.sin(t * 2.2 + 1) * 2.5 if mode == "water" else 0
        elif mode == "air":
            x = -sz * 0.7 + (cx + sz * 0.7) * p; cy = (430 if not L.v else 820) - 160 * (1 - p)
            bob = math.sin(t * 2.2) * 12; rot = math.sin(t * 1.8) * 3 + 8 * (1 - p)
        else:   # up: el cohete sube desde abajo y despega con sa
            x = cx; cy = (440 if not L.v else 820) + (L.H + 200) * (1 - p); bob = math.sin(t * 2.5) * 6; rot = 0
            if b["sa"] is not None and t >= b["sa"]:
                lt = t - b["sa"]; cy -= min(1.0, lt / 2.2) ** 2 * (L.H + 900)
                for j in range(8):   # humo del despegue
                    ph = (lt * 0.8 + j / 8) % 1 if lt < 3 else 1
                    if ph >= 1: continue
                    sx_ = cx + (j - 3.5) * 55 * (0.5 + ph); sy_ = (440 if not L.v else 820) + sz * 0.5 + 40 - ph * 30; rr3 = 40 + ph * 50
                    d.ellipse([sx_ - rr3, sy_ - rr3, sx_ + rr3, sy_ + rr3], fill=(245, 245, 250, int(230 * (1 - ph))))
        if b["sa"] is not None and 0 <= t - b["sa"] < 1.4:
            x += math.sin((t - b["sa"]) * 45) * 7 * (1 - (t - b["sa"]) / 1.4)
        if p < 0.98 and mode != "up":   # líneas de velocidad
            for k in range(3):
                yy = cy + bob + (k - 1) * sz * 0.16; xx = x - sz * 0.5 - k * 25
                d.rounded_rectangle([xx - 140, yy - 5, xx, yy + 5], radius=5, fill=(255, 255, 255, 200))
        if mode == "up":   # llama del cohete
            fl = 0.8 + 0.25 * math.sin(t * 30)
            fy = cy + bob + 0.42 * sz
            d.polygon([(x - sz * 0.12, fy), (x + sz * 0.12, fy), (x, fy + sz * 0.42 * fl)], fill=COL["orange"])
            d.polygon([(x - sz * 0.07, fy), (x + sz * 0.07, fy), (x, fy + sz * 0.26 * fl)], fill=COL["yellow"])
        paste_c(im, sprite(vk, sz), x, cy + bob, 1.0, rot)
        if mode == "water":   # olitas por delante del casco
            pts = [(xx, gy - 8 + 10 * math.sin(xx / 55 + t * 2.6 + 1)) for xx in range(0, L.W + 20, 20)]
            d.polygon(pts + [(L.W, L.H), (0, L.H)], fill=(60, 140, 225))
            d.line(pts, fill=(220, 242, 255), width=7)
        if b["sa"] is not None and t >= b["sa"]:
            st = t - b["sa"]; p2 = elastic(st / 0.5)
            if st < 2.6:   # ondas de sonido
                fx = x + sz * (0.0 if mode == "up" else 0.5); fy = cy + bob - sz * (0.5 if mode == "up" else 0.05)
                for k in range(3):
                    ph = (st * 1.4 + k / 3) % 1; r2 = 40 + ph * 130
                    a0, a1 = (-130, -50) if mode == "up" else (-45, 45)
                    d.arc([fx - r2, fy - r2, fx + r2, fy + r2], a0, a1, fill=(255, 255, 255, int(255 * (1 - ph))), width=9)
            if p2 > 0:
                sy = (cy + bob - sz * 0.48 - 30) if mode in ("road", "rail", "water") else (cy + bob + sz * 0.5 + 40)
                if mode == "up": sx, sy = cx, (440 if not L.v else 820) + 20
                else: sx = cx
                outlined(d, (sx, sy + math.sin(t * 8) * 6), snd, font(max(1, 96 * p2)), COL["yellow"], sw=max(1, int(11 * p2)))
        if b["reveal"] is not None and t >= b["reveal"]:
            banner(d, L, name, t - b["reveal"], size=130 if len(name) <= 10 else 100, col=COL[cn])
        elif q_on(b, t):
            outlined(d, (L.W / 2 + 20, L.num_c[1] - 5 + math.sin(t * 5) * 6), "¿QUÉ ES?", font(110 if not L.v else 96), COL["yellow"], sw=11)
    elif kind in ("where", "home"):   # ¿por dónde va? (tierra/agua/aire) o ¿dónde vive? (granja/mar/selva): ("scene", kind, sprite, zona 0|1|2, "¡POR EL AIRE!", color) + qmark + reveal
        vk, zone, lab, cn = b["args"][:4]
        HOME = kind == "home"; PANEL = home_panel if HOME else zone_panel
        ZN = ("GRANJA", "MAR", "SELVA") if HOME else ("TIERRA", "AGUA", "AIRE"); QQ = "¿DÓNDE VIVE?" if HOME else "¿POR DÓNDE VA?"
        if not L.v: px0, pw, gap, py0, ph_ = 610, 262, 20, 425, 280; vx, vy, vs = 1000, 285, 240
        else: px0, pw, gap, py0, ph_ = 55, 310, 20, 830, 330; vx, vy, vs = L.W / 2, 600, 330
        rev = b["reveal"] is not None and t >= b["reveal"]
        for k in range(3):
            x0 = px0 + k * (pw + gap); tt = bt - 0.15 - k * 0.15
            if tt < 0: continue
            s = ease(tt / 0.4)
            key = ("home" if HOME else "zone", k, pw, ph_)
            if key not in _sp: _sp[key] = PANEL(k, pw, ph_)
            al = 1.0 if not rev or k == zone else 0.45
            pnl = _sp[key]
            if al < 1:
                a_ = pnl.getchannel("A").point(lambda v: int(v * al)); pnl = pnl.copy(); pnl.putalpha(a_)
            yoff = (1 - s) * 60
            im.alpha_composite(pnl, (int(x0), int(py0 + yoff)))
            hl = rev and k == zone
            d.rounded_rectangle([x0, py0 + yoff, x0 + pw, py0 + ph_ + yoff], radius=28, outline=COL["yellow"] if hl else (255, 255, 255),
                                width=int(14 + 4 * math.sin(t * 7)) if hl else 8)
            outlined(d, (x0 + pw / 2, py0 + yoff + 42), ZN[k], font(48 if not L.v else 50), (255, 255, 255), sw=7)
        if not rev:
            paste_c(im, sprite(vk, vs), vx, vy + math.sin(t * 2.5) * 8, elastic(bt / 0.5), math.sin(t * 2) * 3)
        else:
            rt = t - b["reveal"]; q = ease(rt / 0.7)
            tx = px0 + zone * (pw + gap) + pw / 2; ty = py0 + ph_ * 0.6
            paste_c(im, sprite(vk, vs), vx + (tx - vx) * q, vy + (ty - vy) * q - math.sin(q * math.pi) * 60 + math.sin(t * 2.5) * 5,
                    1 - 0.2 * q, math.sin(t * 2) * 3)
            if 0.5 < rt < 1.7:
                for j in range(10):
                    a = j * 36 + rt * 90; r2 = 120 + (rt - 0.5) * 230
                    d.polygon(star_pts(tx + r2 * math.cos(math.radians(a)), ty + r2 * 0.8 * math.sin(math.radians(a)), 22 * (1.7 - rt), 9 * (1.7 - rt)), fill=RAINBOW[j])
            banner(d, L, lab, rt, y=L.num_c[1] - 10 if not L.v else None, size=110 if not L.v else 96, col=COL[cn])
        if not rev and bt > 0.4 and not (L.v and SHORT_TITLE):
            outlined(d, (L.W / 2 + (20 if not L.v else 0), L.num_c[1] - 10 + math.sin(t * 5) * 6), QQ, font(96 if not L.v else 84), COL["yellow"], sw=11)
    elif kind == "wx":   # el tiempo: ("scene", "wx", tipo, "¡HACE SOL!", color, [objetos]) tipo sol|nublado|lluvia|tormenta|viento|nieve + qmark + reveal + pop k + sa (sonido / rayo) + confetti
        tipo, lab, cn = b["args"][0], b["args"][1], b["args"][2]; objs = b["args"][3] if len(b["args"]) > 3 else []
        cx = (L.stage[0] + L.stage[2]) / 2 + 10; cy = (L.stage[1] + L.stage[3]) / 2 + (40 if not L.v else 60)
        pops = [(k, tt) for k, tt in b["pops"] if tt <= t]
        sh = ease((t - pops[0][1]) / 0.6) if pops else 0.0
        fx = cx - (240 if not L.v else 0) * sh; fy = cy - (0 if not L.v else 170) * sh; fs = 1 - 0.22 * sh
        wx_fx(im, L, tipo, t, bt, b, (fx, fy))
        d = ImageDraw.Draw(im)
        sz = 430 if not L.v else 600; rev = b["reveal"] is not None and t >= b["reveal"]
        rot = math.sin(t * 2) * 4
        sway = math.sin(t * 7) * 10 if tipo == "viento" else 0
        paste_c(im, sprite(WX_ICON[tipo], sz), fx + sway, fy + math.sin(t * 2.5) * 8, elastic(bt / 0.5) * fs * (1 + (0.04 * math.sin(t * 4) if rev else 0)), rot)
        if rev:
            rt = t - b["reveal"]
            if rt < 1.2:
                for k in range(10):
                    a = k * 36 + rt * 90; rr = 200 + rt * 250
                    d.polygon(star_pts(fx + rr * math.cos(math.radians(a)), fy + rr * math.sin(math.radians(a)), 26 * (1.2 - rt), 10 * (1.2 - rt)), fill=RAINBOW[k])
            banner(d, L, lab, rt, size=130 if len(lab) <= 11 else 104, col=COL[cn])
        elif q_on(b, t) and bt > 0.3:
            outlined(d, (L.W / 2 + 10, L.num_c[1] + math.sin(t * 6) * 10), "¿QUÉ TIEMPO HACE?", font(92 if not L.v else 76), COL["yellow"], sw=10)
        for k, tt in pops:
            sk = objs[k - 1]; ns = len(objs); ssz = (250 if ns <= 2 else 165) if not L.v else (300 if ns <= 2 else 250)
            if not L.v: x, y = cx + 250, cy + (-20 if ns <= 2 else 40) + (k - 1 - (ns - 1) / 2) * (290 if ns <= 2 else 195)
            else: x, y = L.W / 2 + (k - 1 - (ns - 1) / 2) * (380 if ns <= 2 else 310), cy + 300
            pr = elastic((t - tt) / 0.5)
            d.ellipse([x - ssz * 0.62 * pr, y - ssz * 0.62 * pr, x + ssz * 0.62 * pr, y + ssz * 0.62 * pr], fill=(255, 255, 255, 200), outline=COL[cn], width=8)
            paste_c(im, sprite(sk, ssz), x, y + math.sin(t * 3 + k) * 6, pr, math.sin(t * 2 + k) * 4)
        if b["confetti"] and t >= b["confetti"]: confetti(d, L, t - b["confetti"])
    elif kind == "sea":   # animal del mar: ("scene", "sea", sprite, "¡EL PULPO!", color, [objetos o "#8"], "¿QUIÉN ES?") + qmark + reveal (sombra -> color) + sa (acción) + pop k + confetti
        sk, lab, cn = b["args"][0], b["args"][1], b["args"][2]; objs = b["args"][3] if len(b["args"]) > 3 else []
        qtxt = b["args"][4] if len(b["args"]) > 4 else "¿QUIÉN ES?"
        cx = (L.stage[0] + L.stage[2]) / 2 + 10; cy = (L.stage[1] + L.stage[3]) / 2 + (50 if not L.v else 60)
        pops = [(k, tt) for k, tt in b["pops"] if tt <= t]
        sh = ease((t - pops[0][1]) / 0.6) if pops else 0.0
        fx = cx - (240 if not L.v else 0) * sh; fy = cy - (0 if not L.v else 170) * sh; fs = 1 - 0.22 * sh
        sz = 470 if not L.v else 620; mv = SEA_MOVE.get(sk, "bob")
        p = ease(bt / 1.3); x = fx + (L.W * 0.75) * (1 - p) * (-1 if mv == "walk" else 1); y = fy; rot = 0; sx = sy = 1.0
        if mv == "bob": y += math.sin(t * 2.2) * 16; rot = math.sin(t * 1.7) * 5
        elif mv == "pulse": y += math.sin(t * 1.6) * 22; sy = 1 + 0.06 * math.sin(t * 3.2); sx = 1 - 0.04 * math.sin(t * 3.2)
        elif mv == "walk": x += math.sin(t * 2.0) * 26; y += -abs(math.sin(t * 8)) * 6 * (1 if p < 0.98 else 0.4); rot = math.sin(t * 8) * 3
        elif mv == "swim": y += math.sin(t * 2.0) * 12; rot = math.sin(t * 2.0 + 1) * 5
        else: rot = math.sin(t * 1.5) * 10
        if b["sa"] is not None and 0 <= t - b["sa"] < 1.6:   # acción: salto con burbujas
            st = t - b["sa"]; y -= math.sin(math.pi * st / 1.6) * (150 if mv in ("swim",) else 70)
            if mv == "swim": rot += math.sin(math.pi * st / 1.6) * 14
            for j in range(12):
                ph = (st * 0.9 + j / 12) % 1; bx = x + math.cos(j * 2.1) * (120 + ph * 160); by = y - ph * 260 + 120
                rr = 10 + 10 * ((j * 7) % 3)
                d.ellipse([bx - rr, by - rr, bx + rr, by + rr], outline=(255, 255, 255, int(230 * (1 - ph))), width=4)
        rev = b["reveal"] is not None and t >= b["reveal"]
        hide = b["reveal"] is not None and not rev
        if hide:
            key = ("sil", sk, sz)
            if key not in _sp: _sp[key] = silhouette(sprite(sk, sz), (40, 70, 120))
            spr = _sp[key]
        else: spr = sprite(sk, sz)
        scl = fs * (1 + (0.04 * math.sin(t * 4) if rev else 0))
        if abs(sx - 1) > 0.005 or abs(sy - 1) > 0.005: spr = spr.resize((int(spr.width * sx), int(spr.height * sy)), Image.BILINEAR)
        if mv == "walk" and p < 0.98: pass
        paste_c(im, spr, x, y, scl, rot)
        d = ImageDraw.Draw(im)
        if hide and bt > 0.9: outlined(d, (x, y + 10 + math.sin(t * 6) * 8), "?", font(220), (255, 255, 255), sw=12)
        if rev:
            rt = t - b["reveal"]
            if rt < 1.2:
                for k in range(10):
                    a = k * 36 + rt * 90; rr = 200 + rt * 250
                    d.polygon(star_pts(x + rr * math.cos(math.radians(a)), y + rr * math.sin(math.radians(a)), 26 * (1.2 - rt), 10 * (1.2 - rt)), fill=RAINBOW[k])
            banner(d, L, lab, rt, size=130 if len(lab) <= 11 else 100 if len(lab) <= 16 else 84, col=COL[cn])
        elif q_on(b, t) and bt > 0.3:
            outlined(d, (L.W / 2 + 10, L.num_c[1] + math.sin(t * 6) * 10), qtxt, font(96 if not L.v else 78), COL["yellow"], sw=10)
        for k, tt in pops:
            ok = objs[k - 1]; ns = len(objs); ssz = (250 if ns <= 2 else 165) if not L.v else (300 if ns <= 2 else 250)
            if not L.v: ox, oy = cx + 250, cy + (-20 if ns <= 2 else 40) + (k - 1 - (ns - 1) / 2) * (290 if ns <= 2 else 195)
            else: ox, oy = L.W / 2 + (k - 1 - (ns - 1) / 2) * (380 if ns <= 2 else 310), cy + 300
            pr = elastic((t - tt) / 0.5)
            d.ellipse([ox - ssz * 0.62 * pr, oy - ssz * 0.62 * pr, ox + ssz * 0.62 * pr, oy + ssz * 0.62 * pr], fill=(255, 255, 255, 210), outline=COL[cn], width=8)
            if ok.startswith("#"):
                outlined(d, (ox, oy + 6 + math.sin(t * 3 + k) * 6), ok[1:], font(max(1, ssz * 0.85 * pr)), COL[cn], sw=max(1, int(10 * pr)))
            else:
                paste_c(im, sprite(ok, int(ssz * 0.9)), ox, oy + math.sin(t * 3 + k) * 6, pr, math.sin(t * 2 + k) * 4)
        if b["confetti"] and t >= b["confetti"]: confetti(d, L, t - b["confetti"])
    elif kind == "more":   # ¿dónde hay más / menos?: ("scene", "more", objA, nA, objB, nB, "mas"|"menos"|"igual", "¿PREGUNTA?", "¡TEXTO!", color|"multi"|None) + qmark + sa (cuentas) + reveal + confetti
        oa, na, ob, nb, mode_, qtxt, lab = b["args"][:7]
        cn = b["args"][7] if len(b["args"]) > 7 else None
        rev = b["reveal"] is not None and t >= b["reveal"]
        win = {"mas": (0 if na > nb else 1,), "menos": (0 if na < nb else 1,), "igual": (0, 1)}[mode_]
        if L.v: trays = [(300, 860, 420, 620), (780, 860, 420, 620)]
        else: trays = [(720, 480, 400, 560), (1180, 480, 400, 560)]
        for s, (ok, n) in enumerate(((oa, na), (ob, nb))):
            cx, cy, tw_, th_ = trays[s]
            tt = bt - 0.1 - s * 0.25
            if tt < 0: continue
            p = elastic(tt / 0.5); won = rev and s in win; al = 0.38 if (rev and not won) else 1.0
            rt = (t - b["reveal"]) if rev else 0.0
            pul = (1.0 + 0.03 * math.sin(rt * 7)) if won else 1.0
            hw, hh = tw_ / 2 * p * pul, th_ / 2 * p * pul
            d.rounded_rectangle([cx - hw + 7, cy - hh + 10, cx + hw + 7, cy + hh + 10], radius=40, fill=(70, 130, 70))
            d.rounded_rectangle([cx - hw, cy - hh, cx + hw, cy + hh], radius=40, fill=(255, 250, 232) if al == 1.0 else (222, 220, 212),
                                outline=COL["yellow"] if won else COL["dark"], width=16 if won else 6)
            if p < 0.6: continue
            cols = 1 if n == 1 else 2; rows = math.ceil(n / cols)
            cw, ch_ = (tw_ - 40) / cols, (th_ - 90) / rows
            size = int(min(210, cw * 0.9, ch_ * 0.9))
            for i in range(n):
                r_, c_ = divmod(i, cols); cnt = cols if r_ < rows - 1 else n - cols * (rows - 1)
                off = (cols - cnt) * cw / 2
                x = cx - (tw_ - 40) / 2 + off + c_ * cw + cw / 2
                y = cy - (th_ - 90) / 2 - 20 + r_ * ch_ + ch_ / 2
                at_ = tt - 0.35 - i * 0.12
                if at_ < 0: continue
                col = RAINBOW[(i + s * 3) % 10] if cn == "multi" else (COL[cn] if cn else None)
                wob = math.sin(t * 2.5 + i + s) * (7 if ok in ("globo", "burbuja", "pez") else 3)
                paste_c(im, sprite(ok, size, col), x, y + wob, elastic(at_ / 0.45) * (1.08 if won else 1.0), math.sin(t * 2 + i) * 5, alpha=al)
            if b["sa"] is not None and t >= b["sa"]:   # número de cada bandeja
                st = t - b["sa"] - s * 0.35
                if st > 0:
                    pp = elastic(st / 0.5); rr = 62 * pp; by = cy + th_ / 2
                    d.ellipse([cx - rr, by - rr, cx + rr, by + rr], fill=RAINBOW[(n - 1) % 10], outline=(255, 255, 255), width=8)
                    outlined(d, (cx, by + 3), str(n), font(max(1, rr * 1.3)), (255, 255, 255), sw=max(1, int(6 * pp)))
            if won and rt < 1.2:
                for j in range(10):
                    a = math.radians(j * 36 + rt * 90); r2 = 160 + rt * 260
                    d.polygon(star_pts(cx + r2 * math.cos(a), cy + r2 * math.sin(a), 24 * (1.2 - rt), 10 * (1.2 - rt)), fill=RAINBOW[j])
        hy = L.num_c[1] + (40 if L.v else 0)
        if rev: banner(d, L, lab, t - b["reveal"], y=hy, size=104 if len(lab) <= 12 else 86, col=COL["yellow"] if mode_ != "igual" else COL["pink"])
        elif bt > 0.4:
            outlined(d, (L.W / 2, hy + math.sin(t * 5) * 6), qtxt, fit_font(qtxt, L.W - 120, 88 if L.v else 96), COL["cyan"], sw=10)
        if b["confetti"] and t >= b["confetti"]: confetti(d, L, t - b["confetti"])
    elif kind == "tree":   # decorar el árbol: ("scene", "tree", [grupos ya puestos], grupo_nuevo|None, [(sprite, color|None, x, y, tam, aparece_pop, desaparece_pop|None)...], [(pop|"fill"|"reveal", "TEXTO", color)...]) + pop i (vuela el adorno i; extras desde pop 11) + cd i + fill (se encienden las luces) + reveal (Pipo pone la estrella) + qmark + confetti
        have, new, extras, caps = b["args"][:4]; pops = {k: tt for k, tt in b["pops"] if tt <= t}
        lon = b["fill"] if (b["fill"] is not None and t >= b["fill"]) else (-99 if ("luces" in have and "apagadas" not in have) else None)
        st_ = b["reveal"] if (b["reveal"] is not None and t >= b["reveal"]) else None
        draw_tree(im, L, t, have, new, pops, lon, st_); d = ImageDraw.Draw(im)
        for k, (sk, cn, x, y, sz, shw, hid) in enumerate(extras):
            if shw == 0: tt = bt - 0.2 - k * 0.1
            elif shw in pops: tt = t - pops[shw]
            else: continue
            if tt < 0: continue
            sc = elastic(tt / 0.45)
            if hid is not None and hid in pops:
                sc *= max(0.0, 1 - (t - pops[hid]) / 0.3)
                if sc <= 0.01: continue
            still = sk == "regalo"
            if sk in ("carafeliz", "caratriste"):
                q = sz * 0.62 * sc; d.ellipse([x - q, y - q, x + q, y + q], fill=(255, 255, 255), outline=COL["dark"], width=5)
            paste_c(im, sprite(sk, sz, COL[cn] if cn else None), x, y + (0 if still else math.sin(t * 2.5 + k) * 5), sc, 0 if still else math.sin(t * 2 + k) * 4)
        cur = None
        for tr_, txt, cn in caps:
            tt = b["start"] + 0.4 if tr_ == 0 else b[tr_] if isinstance(tr_, str) else pops.get(tr_)
            if tt is not None and t >= tt and (cur is None or tt >= cur[0]): cur = (tt, txt, cn)
        cd = [(i, tt) for i, tt in b["cd"] if tt <= t]
        if cd and b["fill"] is not None and t < b["fill"]: numeral_disc(im, d, L, cd[-1][0], t - cd[-1][1], word=False, cx=1010, cy=150, r=95)
        elif q_on(b, t): qmark(d, L, t)
        elif cur: banner(d, L, cur[1], t - cur[0], y=L.num_c[1] + 8, size=110 if len(cur[1]) <= 12 else 90 if len(cur[1]) <= 18 else 74, col=COL[cur[2]])
        if lon is not None and lon > 0 and t - lon < 1.5:
            rt = t - lon
            for k in range(16):
                a = math.radians(k * 22.5 + rt * 60); r2 = 200 + rt * 360; d.polygon(star_pts(TREE_X + r2 * math.cos(a), 500 + r2 * 0.8 * math.sin(a), 30 * (1.5 - rt), 11 * (1.5 - rt)), fill=RAINBOW[k % 10])
        if b["confetti"] and t >= b["confetti"]: confetti(d, L, t - b["confetti"])
    elif kind == "gift":   # ¿qué hay en el regalo?: ("scene", "gift", color_caja, sprite, "¡UNA PELOTA!", color) + sa (se mueve y suena) + qmark + reveal (se abre)
        bc, sk, lab, cn = b["args"][:4]; cx, cy = (1010, 590) if not L.v else (540, 960); sz = 460 if not L.v else 620
        rev = b["reveal"] is not None and t >= b["reveal"]; rt = t - b["reveal"] if rev else 0.0
        p = elastic(bt / 0.5); shk = 0.0
        if b["sa"] is not None and 0 <= t - b["sa"] < 1.5: shk = math.sin((t - b["sa"]) * 34) * 9 * (1 - (t - b["sa"]) / 1.5)
        o = ease(rt / 0.5) if rev else 0.0; hop = abs(math.sin(t * 3)) * 8 * (0 if rev else 1)
        lidy = cy - sz * 0.36 - hop; R = sz * 0.36
        if rev and rt < 1.6:   # rayos de luz
            for k in range(12):
                a = math.radians(k * 30 + rt * 40); r2 = 420 * ease(rt / 0.5); w = 0.10 * (1 - rt / 1.6)
                d.polygon([(cx, cy - 120), (cx + r2 * math.cos(a - w), cy - 120 + r2 * math.sin(a - w)), (cx + r2 * math.cos(a + w), cy - 120 + r2 * math.sin(a + w))], fill=(255, 240, 150))
        if rev:
            q = elastic((rt - 0.15) / 0.6)
            paste_c(im, sprite(sk, int(sz * 0.68)), cx, cy - sz * 0.40 * ease((rt - 0.15) / 0.5) + math.sin(t * 2.5) * 6, max(0.0, q), math.sin(t * 2) * 5)
        paste_c(im, sprite("cajab", sz, COL[bc]), cx + shk, cy - hop + sz * 0.1 * o, p * (1 - 0.1 * o), shk * 0.5)
        if not rev: paste_c(im, sprite("cajat", sz, COL[bc]), cx + shk, lidy, p, shk * 0.7)
        elif rt < 1.2: paste_c(im, sprite("cajat", sz, COL[bc]), cx + rt * 380, lidy - 420 * rt + 330 * rt * rt, 1.0, -rt * 190, alpha=max(0.0, 1 - max(0, rt - 0.7) / 0.5))
        d = ImageDraw.Draw(im)
        if not rev and bt > 0.5: outlined(d, (cx + shk - sz * 0.0, cy + sz * 0.1 - hop), "?", font(150), (255, 255, 255), sw=11)
        if rev: banner(d, L, lab, rt, y=L.num_c[1] + 8, size=120 if len(lab) <= 13 else 96, col=COL[cn])
        elif bt > 0.4: outlined(d, (L.W / 2 + 40, L.num_c[1] + 8 + math.sin(t * 5) * 6), "¿QUÉ HAY ADENTRO?", font(92 if not L.v else 80), COL["yellow"], sw=10)
    elif kind == "eat":   # ¿qué come?: ("scene", "eat", animal, [op1, op2, op3], idx_correcta, "¿PREGUNTA?", "¡RESPUESTA!", color) + qmark + reveal (la comida vuela a la boca y se la come) + confetti
        ani, ops, ok_, qtxt, lab, cn = b["args"][:6]
        rev = b["reveal"] is not None and t >= b["reveal"]; rt = t - b["reveal"] if rev else 0.0
        if L.v: acx, acy, asz = 540, 690, 520; slots = [(195, 1075, 140), (540, 1075, 140), (885, 1075, 140)]
        else: acx, acy, asz = 1030, 440, 420; slots = [(790, 800, 108), (1030, 800, 108), (1270, 800, 108)]
        if ani == "conejo": acy += 28   # orejas largas: que no tapen la pregunta
        mx, my = acx, acy + asz * 0.15; EATS = (0.65, 1.1, 1.55)   # tres mordidas
        chew = max((1 - abs(rt - e_ - 0.12) / 0.2 for e_ in EATS), default=0) if rev else 0; chew = clamp(chew)
        p = elastic(bt / 0.55)
        if rev and rt > 0.3:   # brillo detrás del animal
            q = ease((rt - 0.3) / 0.5); n_ = 14
            for k in range(n_):
                a = math.radians(k * 360 / n_ + t * 25); r2 = asz * 0.56 * q; w = 0.13
                d.polygon([(acx, acy), (acx + r2 * math.cos(a - w), acy + r2 * math.sin(a - w)), (acx + r2 * math.cos(a + w), acy + r2 * math.sin(a + w))], fill=(255, 240, 150))
        spr_ = sprite(ani, asz)
        if chew > 0.01: spr_ = spr_.resize((int(asz * (1 + 0.06 * chew)), int(asz * (1 - 0.07 * chew))), Image.BILINEAR)
        hop = -abs(math.sin((rt - 2.0) * 6)) * 26 if rev and 2.0 < rt < 4.0 else math.sin(t * 2.4) * 6
        paste_c(im, spr_, acx, acy + hop, p, math.sin(t * 2) * 3)
        for k, (ok, (x, y, rr)) in enumerate(zip(ops, slots)):
            tt = bt - 0.45 - k * 0.22
            if tt < 0: continue
            won = rev and k == ok_; al = 0.3 if rev and not won else 1.0; q = elastic(tt / 0.5); R_ = rr * q
            bob = math.sin(t * 3 + k * 1.3) * 5 if not rev else 0
            d.ellipse([x - R_ + 5, y - R_ + 9 + bob, x + R_ + 5, y + R_ + 9 + bob], fill=(70, 130, 70))
            d.ellipse([x - R_, y - R_ + bob, x + R_, y + R_ + bob], fill=(255, 250, 232) if al == 1.0 else (214, 222, 206), outline=COL["yellow"] if won else (255, 255, 255), width=14 if won else 9)
            fs_ = int(rr * 1.75)
            if not won: paste_c(im, sprite(ok, fs_), x, y + bob, q, math.sin(t * 2 + k) * 5, alpha=al)
            elif rt > 0.35:   # tilde en el lugar vacío
                v = elastic((rt - 0.35) / 0.5); d.line([(x - 48 * v, y + 4 * v), (x - 12 * v, y + 42 * v), (x + 54 * v, y - 40 * v)], fill=COL["green"], width=max(1, int(26 * v)), joint="curve")
        if rev:
            x0, y0, rr = slots[ok_]; fs_ = int(rr * 1.75); u = ease(rt / 0.55)
            left = 1.0 - sum(0.34 for e_ in EATS if rt > e_ + 0.12)
            if left > 0.05:
                paste_c(im, sprite(ops[ok_], fs_), x0 + (mx - x0) * u, y0 + (my - y0) * u - math.sin(math.pi * u) * 90 + 40 * u, 0.35 + 0.65 * left, math.sin(rt * 14) * 7)
            rn = random.Random(11)
            for j, e_ in enumerate(EATS):   # miguitas
                ct = rt - e_ - 0.12
                if 0 <= ct < 0.7:
                    for k in range(9):
                        a = rn.uniform(-math.pi, 0); sp = rn.uniform(160, 420); sz_ = rn.uniform(12, 22) * (1 - ct / 0.7)
                        x, y = mx + sp * ct * math.cos(a), my + 40 + sp * ct * math.sin(a) + 900 * ct * ct
                        d.ellipse([x - sz_, y - sz_, x + sz_, y + sz_], fill=COL[cn])
                if 0 <= ct < 0.75:
                    side = (-1, 1, -1)[j]; v = elastic(ct / 0.35)
                    outlined(d, (acx + side * asz * (0.62 if L.v else 0.68), acy - 90 + j * 55), "¡ÑAM!", font(max(1, 70 * v)), (255, 255, 255), sw=max(1, int(9 * v)))
        hy = L.num_c[1] + (10 if L.v else 0)
        if rev: banner(d, L, lab, rt, y=hy, size=108 if len(lab) <= 13 else 90, col=COL[cn])
        elif bt > 0.35: outlined(d, (L.W / 2, hy + math.sin(t * 5) * 6), qtxt, fit_font(qtxt, L.W - 120, 92), COL["cyan"], sw=10)
        if b["confetti"] and t >= b["confetti"]: confetti(d, L, t - b["confetti"])
    elif kind == "instr":   # instrumento: ("scene", "instr", sprite, "¡EL TAMBOR!", color, "¡PUM, PUM!"[, "¿QUÉ ES?"]) + play (suena) + qmark + reveal (sombra -> color)
        sk, lab, cn, ono = b["args"][:4]; qtxt = b["args"][4] if len(b["args"]) > 4 else "¿QUÉ INSTRUMENTO ES?"
        cx = (L.stage[0] + L.stage[2]) / 2 + 20; cy = (L.stage[1] + L.stage[3]) / 2 + (20 if not L.v else 60); sz = 470 if not L.v else 640
        pn = play_notes(b, t); rev = b["reveal"] is not None and t >= b["reveal"]; hide = b["reveal"] is not None and not rev
        near = [n for n in pn if -0.05 <= t - n[0] < max(.45, n[2])]
        if rev or not hide:
            d.ellipse([cx - sz * .56, cy - sz * .5, cx + sz * .56, cy + sz * .5], fill=(255, 250, 225))
            live_instr(im, sk, cx, cy + 12, int(sz * .92), t, pn); d = ImageDraw.Draw(im)
        else:
            key = ("sil", sk, sz)
            if key not in _sp: _sp[key] = silhouette(sprite(sk, sz))
            hp = max((math.exp(-(t - n[0]) / .12) for n in pn if n[0] <= t), default=0)
            paste_c(im, _sp[key], cx, cy + math.sin(t * 2.5) * 6, elastic(bt / .5) * (1 + .06 * min(1, hp)), math.sin(t * 3) * 3 + 3 * hp * math.sin(t * 40))
            for j, n in enumerate(pn):
                q = t - n[0]
                if 0 <= q < 1.2: paste_c(im, sprite("nota", 74, color=RAINBOW[j % 8]), cx + ((j * 137) % 440 - 220), cy - 130 - q * 170, elastic(q / .3), math.sin(q * 6 + j) * 14, 1 - ease((q - .6) / .6) if q > .6 else 1)
            d = ImageDraw.Draw(im)
            if bt > .4: outlined(d, (cx, cy + 10 + math.sin(t * 6) * 8), "?", font(220), (255, 255, 255), sw=12)
        if rev:
            rt = t - b["reveal"]
            if rt < 1.2:
                for k in range(10):
                    a = k * 36 + rt * 90; rr = 200 + rt * 250
                    d.polygon(star_pts(cx + rr * math.cos(math.radians(a)), cy + rr * math.sin(math.radians(a)), 26 * (1.2 - rt), 10 * (1.2 - rt)), fill=RAINBOW[k])
            banner(d, L, lab, rt, size=130 if len(lab) <= 11 else 112, col=COL[cn], y=L.num_c[1] - 10)
            pv = b.get("plays", []); on = [p_ for p_ in pv if p_[0] <= t < p_[0] + INS.dur(p_[1], p_[2])]
            if on: outlined(d, (cx + 30, (865 if not L.v else L.stage[3] + 60) + math.sin(t * 9) * 5), ono, fit_font(ono, 660, 92), (255, 255, 255), sw=10)
        elif any(p_[0] - .3 <= t < p_[0] + INS.dur(p_[1], p_[2]) for p_ in b.get("plays", [])): outlined(d, (L.W / 2 + 20, L.num_c[1] + math.sin(t * 6) * 8), "¡ESCUCHA!", font(110), COL["cyan"], sw=11)
        elif q_on(b, t): outlined(d, (L.W / 2 + 20, L.num_c[1] + math.sin(t * 6) * 10), qtxt, fit_font(qtxt, 1150, 96), COL["yellow"], sw=10)
        if b["confetti"] and t >= b["confetti"]: confetti(d, L, t - b["confetti"])
    elif kind == "echo":   # repite el ritmo: ("scene", "echo", sprite, [tiempos de los golpes]) + beat (toca el tambor) + turn (te toca a ti, con palmas)
        pat = b["args"][1]; n = len(pat); bts = [x for x in b.get("beats", []) if x[1] <= t]; cur_b = bts[-1] if bts else None
        cx = L.W / 2 + 30; ry = 690 if not L.v else 1080; gp = min(190, 720 / n); rr = min(78, gp * .42)
        nts = [(t0 + x, 0, .3, 1.0, "tambor") for k_, t0 in b.get("beats", []) if k_ == "beat" for x in pat]
        live_instr(im, b["args"][0], cx, 400 if not L.v else 720, 330 if not L.v else 480, t, nts); d = ImageDraw.Draw(im)
        for k in range(n):
            x = cx + (70 if not L.v else 0) + (k - (n - 1) / 2) * gp; lit = cur_b is not None and t >= cur_b[1] + pat[k]; q = t - cur_b[1] - pat[k] if lit else 9
            R_ = rr * (1 + .28 * math.exp(-q / .12) if lit else 1) * elastic((bt - .3 - k * .1) / .4)
            if R_ <= 1: continue
            mine = cur_b is not None and cur_b[0] == "turn"
            d.ellipse([x - R_, ry - R_, x + R_, ry + R_], fill=((COL["green"] if mine else COL["blue"]) if lit else (255, 255, 255)), outline=COL["dark"], width=6)
            paste_c(im, sprite("mano" if mine else "tambornp", int(R_ * 1.7)), x, ry, 1, 0, 1.0 if lit else .35); d = ImageDraw.Draw(im)
        if cur_b is None: tx, cl = "¡REPITE EL RITMO!", "yellow"
        elif cur_b[0] == "beat": tx, cl = "¡ESCUCHA!", "cyan"
        else: tx, cl = "¡TE TOCA A TI!", "green"
        outlined(d, (L.W / 2 + 20, L.num_c[1] - 10 + math.sin(t * 6) * 6), tx, font(105 if not L.v else 92), COL[cl], sw=11)
        if b["confetti"] and t >= b["confetti"]: confetti(d, L, t - b["confetti"])
    elif kind == "vol":   # fuerte y suave: ("scene", "vol", sprite, "fuerte"|"suave") + play (con volumen) + qmark + reveal
        sk, goal = b["args"][:2]; pn = play_notes(b, t); rev = b["reveal"] is not None and t >= b["reveal"]; cx = L.W / 2 + 30; cy = 440 if not L.v else 760
        past = [n for n in pn if n[0] <= t]; big = 1.0 if goal == "fuerte" else 0.0
        for n in past[-6:]:
            q = t - n[0]
            if q < .8:
                R_ = (130 + (560 if big else 150) * q / .8); w_ = max(1, int((20 if big else 8) * (1 - q / .8)))
                d.ellipse([cx - R_, cy - R_ * .75, cx + R_, cy + R_ * .75], outline=(255, 255, 255), width=w_)
        live_instr(im, sk, cx, cy, int((400 if big else 250) * (1 if not L.v else 1.3)), t, pn, fly=bool(big)); d = ImageDraw.Draw(im)
        for j, (lab, cn, fs_, x) in enumerate((("¡FUERTE!", "red", 104, cx - 45), ("suave", "cyan", 76, cx + 345))):
            if not (b["q"] and t >= b["q"][0][1]): break
            ok_ = (j == 0) == bool(big); y = 790 if not L.v else 1120 + j * 110; xx = x if not L.v else L.W / 2
            if rev and not ok_: continue
            rt = t - b["reveal"] if rev else 0; s_ = 1 + (.18 * elastic(rt / .5) if rev else 0)
            outlined(d, ((xx if not rev else cx + 20), y + math.sin(t * 5 + j) * 6), lab, font(int(fs_ * s_ * (1.15 if rev else 1))), COL[cn], sw=10)
        outlined(d, (L.W / 2 + 20, L.num_c[1] - 10 + math.sin(t * 6) * 6), "¿FUERTE O SUAVE?" if not rev else ("¡SUENA FUERTE!" if big else "¡SUENA SUAVE!"), font(98 if not L.v else 84), COL["yellow"] if not rev else (255, 255, 255), sw=11)
    elif kind == "listen":   # ¿qué instrumento suena?: ("scene", "listen", [op1, op2, op3], idx, "¡EL PIANO!", color) + play + qmark + reveal
        ops, oi, lab, cn = b["args"][:4]; n = len(ops); pn = play_notes(b, t); rev = b["reveal"] is not None and t >= b["reveal"]; rt = t - b["reveal"] if rev else 0
        sz = 250 if not L.v else 290; pos = [(L.W / 2 + 30 + (k - (n - 1) / 2) * 300, 500) for k in range(n)] if not L.v else [(L.W / 2 + (k - (n - 1) / 2) * 330, 860) for k in range(n)]
        for k, ok in enumerate(ops):
            x, y = pos[k]; p = elastic((bt - .2 - k * .18) / .45); won = rev and k == oi
            if p <= 0 or won: continue
            h = 138 * p; al = .35 if rev else 1.0
            d.rounded_rectangle([x - h, y - h, x + h, y + h], radius=36, fill=(255, 250, 232) if not rev else (214, 226, 216), outline=(255, 255, 255), width=9)
            paste_c(im, sprite(ok, int(sz * .92)), x, y + math.sin(t * 3 + k) * 5, p, math.sin(t * 2 + k) * 3, al); d = ImageDraw.Draw(im)
        if rev:
            x, y = pos[oi]; h = 138 * (1 + .22 * elastic(rt / .5)); d.rounded_rectangle([x - h, y - h, x + h, y + h], radius=40, fill=(255, 248, 205), outline=COL["yellow"], width=14)
            live_instr(im, ops[oi], x, y + 6, int(sz * 1.1), t, [n_ for n_ in pn if n_[0] >= b["reveal"] - .1]); d = ImageDraw.Draw(im)
            if rt < 1.2:
                for j in range(10): a = j * 36 + rt * 90; r2 = 150 + rt * 230; d.polygon(star_pts(x + r2 * math.cos(math.radians(a)), y + r2 * math.sin(math.radians(a)), 22 * (1.2 - rt), 9 * (1.2 - rt)), fill=RAINBOW[j])
            banner(d, L, lab, rt, size=118, col=COL[cn], y=L.num_c[1] - 10)
        else:
            on = any(p_[0] - .2 <= t < p_[0] + INS.dur(p_[1], p_[2]) for p_ in b.get("plays", []))
            for j, n_ in enumerate(pn):   # las notas salen de un signo de pregunta, sin dar pistas
                q = t - n_[0]
                if 0 <= q < 1.2: paste_c(im, sprite("nota", 80, color=RAINBOW[j % 8]), L.W / 2 + 30 + ((j * 211) % 800 - 400), 330 - q * 90 if not L.v else 640 - q * 120, elastic(q / .3), math.sin(q * 6 + j) * 14, 1 - ease((q - .6) / .6) if q > .6 else 1)
            d = ImageDraw.Draw(im)
            outlined(d, (L.W / 2 + 20, L.num_c[1] - 10 + math.sin(t * 6) * 8), "¡ESCUCHA!" if on or not q_on(b, t) else "¿QUÉ INSTRUMENTO SUENA?", fit_font("¿QUÉ INSTRUMENTO SUENA?", 1200, 92) if not on and q_on(b, t) else font(110), COL["cyan"] if on or not q_on(b, t) else COL["yellow"], sw=11)
    elif kind == "xylo":   # do, re, mi...: ("scene", "xylo") + play xilofono n1..n8 | sube | baja
        NM = ("DO", "RE", "MI", "FA", "SOL", "LA", "SI", "DO"); pn = play_notes(b, t); sz = 640 if not L.v else 900; cx, cy = L.W / 2 + 60, (510 if not L.v else 860); u = sz * .36
        live_instr(im, "xilofono", cx, cy, sz, t, pn, fly=False); d = ImageDraw.Draw(im); past = [n for n in pn if n[0] <= t]
        for k, (x, h) in enumerate(XB):
            if any(INS.SCALE.index(n[1]) == k for n in past): outlined(d, (cx + u * x, cy + u * .42), NM[k], font(31 if not L.v else 44), (255, 255, 255), sw=5)
        if past and t - past[-1][0] < 1.6:
            k = INS.SCALE.index(past[-1][1]); outlined(d, (L.W / 2 + 60, L.num_c[1] - 5), NM[k], font(max(1, 190 * elastic((t - past[-1][0]) / .3))), COL[XCOL[k]], sw=12)
        elif bt > .3: outlined(d, (L.W / 2 + 40, L.num_c[1] - 10 + math.sin(t * 5) * 6), "¡LAS NOTAS MUSICALES!", font(84 if not L.v else 70), COL["yellow"], sw=10)
        if b["confetti"] and t >= b["confetti"]: confetti(d, L, t - b["confetti"])
    elif kind == "orch":   # orquesta: ("scene", "orch", [sprites]) + rpop i (entra el instrumento i y sigue tocando) + confetti
        ops = b["args"][0]; n = len(ops); sz = 215 if not L.v else 300; rp = dict(b["rpops"]); t0_ = min(rp.values()) if rp else 1e9
        pos = grid_positions(n, (630, 215, 1460, 750), sz) if not L.v else [(L.W * (.28 + .44 * (k % 2)), 600 + 250 * (k // 2)) for k in range(n)]
        if "_on" not in b: b["_on"] = {i: INS.orch_notes(ops[i - 1], t0_, tt, b["end"]) for i, tt in rp.items()}
        for i, (x, y) in enumerate(pos, 1):
            if bt < .3 + i * .06: continue
            if i not in rp or t < rp[i]: paste_c(im, sprite(ops[i - 1], sz), x, y, 1, 0, .28); continue
            p = elastic((t - rp[i]) / .5); R_ = sz * .5 * p; d = ImageDraw.Draw(im); d.ellipse([x - R_, y - R_, x + R_, y + R_], fill=(255, 250, 225), outline=RAINBOW[i - 1], width=9)
            live_instr(im, ops[i - 1], x, y + 4, max(8, int(sz * .84 * p)), t, b["_on"][i], fly=False, seed=i)
        d = ImageDraw.Draw(im)
        if b["confetti"] and t >= b["confetti"]: confetti(d, L, t - b["confetti"]); notes(d, L, t - b["confetti"])
        outlined(d, (L.W / 2 + 10, L.num_c[1] - 25 + math.sin(t * 5) * 6), "¡LA ORQUESTA!", font(120 if not L.v else 100), COL["pink"], sw=12)
    elif kind == "bug":   # bichito: ("scene", "bug", sprite, "¡LA ABEJA!", color, [objetos o "#6"], "¿QUIÉN ES?"|None, noche) + qmark + reveal (sombra -> color) + sa (acción) + pop k + confetti
        sk, lab, cn = b["args"][0], b["args"][1], b["args"][2]; objs = b["args"][3] if len(b["args"]) > 3 else []
        qtxt = (b["args"][4] if len(b["args"]) > 4 else None) or "¿QUIÉN ES?"; night = len(b["args"]) > 5 and b["args"][5]
        if night:
            i_ = b["idx"]; nk = 1.0 if (i_ > 0 and BLOCKS[i_ - 1]["kind"] == "bug" and len(BLOCKS[i_ - 1]["args"]) > 5 and BLOCKS[i_ - 1]["args"][5]) else clamp(bt / 0.7)
            nk *= clamp((b["end"] - t) / 0.4) if not (i_ + 1 < len(BLOCKS) and BLOCKS[i_ + 1]["kind"] == "bug" and len(BLOCKS[i_ + 1]["args"]) > 5 and BLOCKS[i_ + 1]["args"][5]) else 1.0
            ov = night_layer(L.W, L.H)
            if nk < 0.999: ov = ov.copy(); ov.putalpha(ov.getchannel("A").point(lambda v: int(v * nk)))
            im.alpha_composite(ov)
            rnd = random.Random(5)
            for j in range(16):   # lucecitas que flotan
                x = (rnd.uniform(0, L.W) + 40 * math.sin(t * 0.7 + j)) % L.W; y = L.H * rnd.uniform(0.35, 0.85) + 30 * math.sin(t * 0.9 + j * 1.7)
                a_ = (0.35 + 0.65 * max(0, math.sin(t * 2.2 + j * 1.3))) * nk
                paste_c(im, glow_spr(90), x, y, 1.0, 0, alpha=a_)
            d = ImageDraw.Draw(im)
        cx = (L.stage[0] + L.stage[2]) / 2 + 10; cy = (L.stage[1] + L.stage[3]) / 2 + (50 if not L.v else 60)
        pops = [(k, tt) for k, tt in b["pops"] if tt <= t]
        sh = ease((t - pops[0][1]) / 0.6) if pops else 0.0
        fx = cx - (240 if not L.v else 0) * sh; fy = cy - (0 if not L.v else 170) * sh; fs = 1 - 0.22 * sh
        sz = 460 if not L.v else 620; mv = BUG_MOVE.get(sk, "walk")
        flyer = mv in ("fly", "flap", "hop")
        p = ease(bt / (2.4 if mv == "slow" else 1.3)); x = fx + (L.W * 0.75) * (1 - p) * (1 if flyer else -1); y = fy - (220 * (1 - p) if flyer and mv != "hop" else 0)
        rot = 0; sx = sy = 1.0
        if mv == "fly": x += 30 * math.sin(t * 1.3); y += 22 * math.sin(t * 2.6); rot = 5 * math.sin(t * 2.6); x += 3 * math.sin(t * 41); y += 3 * math.sin(t * 37)
        elif mv == "flap": sx = 0.72 + 0.28 * abs(math.cos(t * 6.5)); y += 20 * math.sin(t * 1.8); x += 25 * math.sin(t * 0.9)
        elif mv == "walk": x += 18 * math.sin(t * 0.9) * p; y -= abs(math.sin(t * 7)) * 5; rot = math.sin(t * 7) * 2
        elif mv == "slow": x += 6 * math.sin(t * 0.5); sx = 1 + 0.02 * math.sin(t * 2)
        elif mv == "wiggle": sx = 1 + 0.07 * math.sin(t * 4); sy = 1 - 0.05 * math.sin(t * 4); rot = 3 * math.sin(t * 2)
        elif mv == "hop":
            ph = (t - b["start"]) % 2.4
            if ph < 0.55: y -= math.sin(math.pi * ph / 0.55) * 70
        if b["sa"] is not None and 0 <= t - b["sa"] < 1.6:   # acción
            u = (t - b["sa"]) / 1.6
            if mv in ("fly", "flap"): x += 150 * math.sin(2 * math.pi * u); y -= 110 * (1 - math.cos(2 * math.pi * u)) / 2 * 1.6
            elif mv == "hop": y -= math.sin(math.pi * u) * 240; rot += math.sin(math.pi * u) * 12
            else: y -= math.sin(math.pi * u) * 60
            for j in range(8):
                ph = (u * 1.4 + j / 8) % 1; a = j * 45 + u * 200
                d.polygon(star_pts(x + math.cos(math.radians(a)) * (160 + 90 * ph), y + math.sin(math.radians(a)) * (130 + 80 * ph), 22 * (1 - ph) + 2, 8 * (1 - ph) + 1), fill=RAINBOW[j])
        rev = b["reveal"] is not None and t >= b["reveal"]
        hide = b["reveal"] is not None and not rev
        if sk == "luciernaga" and not hide or (sk == "luciernaga" and night):
            gl = 0.6 + 0.4 * math.sin(t * 3.0)
            paste_c(im, glow_spr(int(sz * 1.4)), x + (-1) * 0 + sz * 0.36 * 0.5 * fs, y + sz * 0.36 * 0.15 * fs, fs, 0, alpha=gl)
        if hide:
            key = ("silb", sk, sz, bool(night))
            if key not in _sp: _sp[key] = silhouette(sprite(sk, sz), (70, 80, 150) if night else (40, 70, 120))
            spr = _sp[key]
        else: spr = sprite(sk, sz)
        scl = fs * (1 + (0.04 * math.sin(t * 4) if rev else 0))
        if abs(sx - 1) > 0.005 or abs(sy - 1) > 0.005: spr = spr.resize((max(1, int(spr.width * sx)), max(1, int(spr.height * sy))), Image.BILINEAR)
        paste_c(im, spr, x, y, scl, rot)
        d = ImageDraw.Draw(im)
        if hide and bt > 0.9: outlined(d, (x, y + 10 + math.sin(t * 6) * 8), "?", font(220), (255, 255, 255), sw=12)
        if rev:
            rt = t - b["reveal"]
            if rt < 1.2:
                for k in range(10):
                    a = k * 36 + rt * 90; rr = 200 + rt * 250
                    d.polygon(star_pts(x + rr * math.cos(math.radians(a)), y + rr * math.sin(math.radians(a)), 26 * (1.2 - rt), 10 * (1.2 - rt)), fill=RAINBOW[k])
            banner(d, L, lab, rt, size=130 if len(lab) <= 11 else 100 if len(lab) <= 16 else 84, col=COL[cn])
        elif q_on(b, t) and bt > 0.3:
            outlined(d, (L.W / 2 + 10, L.num_c[1] + math.sin(t * 6) * 10), qtxt, font(96 if not L.v else 78), COL["yellow"], sw=10)
        for k, tt in pops:
            ok = objs[k - 1]; ns = len(objs); ssz = (250 if ns <= 2 else 165) if not L.v else (300 if ns <= 2 else 250)
            if not L.v: ox, oy = cx + 250, cy + (-20 if ns <= 2 else 40) + (k - 1 - (ns - 1) / 2) * (290 if ns <= 2 else 195)
            else: ox, oy = L.W / 2 + (k - 1 - (ns - 1) / 2) * (380 if ns <= 2 else 310), cy + 300
            pr = elastic((t - tt) / 0.5)
            d.ellipse([ox - ssz * 0.62 * pr, oy - ssz * 0.62 * pr, ox + ssz * 0.62 * pr, oy + ssz * 0.62 * pr], fill=(255, 255, 255), outline=COL[cn], width=8)
            if ok.startswith("#"):
                outlined(d, (ox, oy + 6 + math.sin(t * 3 + k) * 6), ok[1:], font(max(1, ssz * 0.85 * pr)), COL[cn], sw=max(1, int(10 * pr)))
            else:
                paste_c(im, sprite(ok, int(ssz * 0.9)), ox, oy + math.sin(t * 3 + k) * 6, pr, math.sin(t * 2 + k) * 4)
        if b["confetti"] and t >= b["confetti"]: confetti(d, L, t - b["confetti"])
    elif kind == "spots":   # puntitos de la mariquita: ("scene", "spots", n, "count"|"quiz") + rpop i (aparece el puntito i) | popall + qmark + numeral + confetti
        n, mode_ = b["args"][0], b["args"][1]
        sz = 560 if not L.v else 760; x = (L.stage[0] + L.stage[2]) / 2 + 20 + 14 * math.sin(t * 0.8); y = (L.stage[1] + L.stage[3]) / 2 + (95 if not L.v else 80) + 8 * math.sin(t * 2.1)
        p = elastic(bt / 0.7); rot = 3 * math.sin(t * 1.3)
        paste_c(im, sprite("mariquita_0", sz), x, y, p, rot); d = ImageDraw.Draw(im)
        rr_ = sz * 0.36 * p
        if mode_ == "count": shown = {i: tt for i, tt in b["rpops"]}
        else: shown = {i + 1: b["popall"] + i * 0.12 for i in range(n)} if b["popall"] else {}
        ca, sa_ = math.cos(math.radians(-rot)), math.sin(math.radians(-rot))
        for i in range(1, n + 1):
            if i not in shown or t < shown[i]: continue
            px, py = SPOT_POS[i - 1]; px, py = px * rr_, py * rr_
            qx, qy = x + px * ca - py * sa_, y + px * sa_ + py * ca
            q = rr_ * 0.12 * elastic((t - shown[i]) / 0.45)
            d.ellipse([qx - q, qy - q, qx + q, qy + q], fill=COL["dark"])
            if mode_ == "count": badge(d, qx + rr_ * 0.2, qy - rr_ * 0.2, str(i), r=26)
        if q_on(b, t): qmark(d, L, t)
        if b["numeral"] and t >= b["numeral"][1]:
            numeral_disc(im, d, L, b["numeral"][0], t - b["numeral"][1], cy=118 if not L.v else None, r=78 if not L.v else 110)
        elif mode_ == "count" and b["rpops"]:
            last = max([i for i, tt in b["rpops"] if tt <= t] or [0])
            if last: outlined(d, (L.num_c[0], 118 if not L.v else L.num_c[1]), str(last), font(130), (255, 255, 255), sw=12)
        if b["confetti"] and t >= b["confetti"]: confetti(d, L, t - b["confetti"])
    elif kind == "bye":
        banner(d, L, "¡ADIÓS!", bt, size=160, col=COL["orange"])
    if kind in ("card", "size", "bye", "animal", "fruit", "bowl", "word", "letter", "shape", "spattern", "teens", "odd", "paint", "colorw", "mix", "gone", "home") and b["confetti"] and t >= b["confetti"]: confetti(d, L, t - b["confetti"])
    # ----- personajes -----
    tw = env if who == "tula" else 0.0; pw_ = env if who == "pipo" else 0.0
    tsp = draw_tula(t, tw, danc); psp = draw_pipo(t, pw_, danc)
    sc_t = 0.95 if not L.v else 1.0; sc_p = 0.85 if not L.v else 0.9
    im.alpha_composite(tsp.resize((int(tsp.width * sc_t), int(tsp.height * sc_t)), Image.BILINEAR), (int(L.tula[0]), int(L.tula[1])))
    im.alpha_composite(psp.resize((int(psp.width * sc_p), int(psp.height * sc_p)), Image.BILINEAR), (int(L.pipo[0]), int(L.pipo[1])))
    if L.v and SHORT_TITLE:
        f = font(76)
        for k, line in enumerate(SHORT_TITLE.split("|")):
            outlined(d, (L.W / 2, 150 + k * 96), line, f, COL["yellow"] if k == 0 else (255, 255, 255), sw=11)
    return im

def mini_char(name, sz):   # Tula o Pipo en chiquito, dentro de un cuento (alto = sz)
    key = ("mini", name, sz)
    if key not in _sp:
        im_ = draw_pipo(0.2, 0.0) if name == "pipo" else draw_tula(0.5, 0.0); bb = im_.getbbox(); im_ = im_.crop(bb)
        k_ = sz / im_.height; _sp[key] = im_.resize((max(1, int(im_.width * k_)), max(1, int(sz))), Image.LANCZOS)
    return _sp[key]

_icons = {}
def owner_icon(name):
    if name not in _icons:
        if name == "tula": im_ = draw_tula(0.5, 0.0); _icons[name] = im_.resize((int(im_.width * 0.30), int(im_.height * 0.30)), Image.LANCZOS)
        elif name == "pipo": im_ = draw_pipo(0.2, 0.0); _icons[name] = im_.resize((int(im_.width * 0.42), int(im_.height * 0.42)), Image.LANCZOS)
        else: _icons[name] = sprite(name, 150)
    return _icons[name]

SHORT_TITLE = None
def main():
    global SHORT_TITLE
    mode = sys.argv[1]
    frames_only = None
    for a in sys.argv:
        if a.startswith("--frames="): frames_only = [float(x) for x in a.split("=")[1].split(",")]
        if a.startswith("--title="): SHORT_TITLE = a.split("=", 1)[1]
    args = [a for a in sys.argv[2:] if not a.startswith("--")]
    if mode == "long":
        W, H = 1920, 1080; t0 = 0.0; t1 = TOTAL; out = "kids_long.mp4"
        nfr = int(math.ceil(TOTAL * FPS)); f0, f1 = 0, nfr
        if len(args) >= 3: f0, f1, out = int(args[0]), min(nfr, int(args[1])), args[2]
        frames = range(f0, f1)
    else:
        W, H = 1080, 1920; t0, t1, out = float(args[0]), float(args[1]), args[2]
        frames = range(int(t0 * FPS), int(t1 * FPS))
    L = Layout(W, H); scen = Scenery(W, H)
    if frames_only:
        for t in frames_only:
            draw_frame(L, scen, t).convert("RGB").save(f"kprev_{mode}_{t:07.2f}.jpg", quality=85)
        return
    ff = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS),
                           "-i", "-", "-c:v", "libx264", "-preset", "veryfast", "-crf", "19", "-pix_fmt", "yuv420p", out], stdin=subprocess.PIPE)
    for k, fr in enumerate(frames):
        t = fr / FPS
        ff.stdin.write(draw_frame(L, scen, t).convert("RGB").tobytes())
        if k % 250 == 0: print(out, k, len(frames), flush=True)
    ff.stdin.close(); ff.wait(); print("done", out)

if __name__ == "__main__":
    main()
