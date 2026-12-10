# Pulso IA · Short: una IA buscó el Planeta 9 y halló un candidato a planeta enano (TESS TNO-2).
# Fuentes: Anthropic (8 dic. 2026, "new-dwarf-planet-hidden-in-public-data"); Universe Magazine (8 dic.); DataCamp (9 dic.);
# Han et al. (MIT), arXiv 2610.40106. "at" = índice de frase.
import math, random
import engine as E
from engine import C, rgba, ease, clamp, font, rrect, tokens, wrap_tokens, draw_rich

CHAPTERS = ["SHORT"]

# ---------- escenas propias ----------
_ST = {}
def _stars(ctx):
    k = (ctx.W, ctx.H)
    if k not in _ST:
        rnd = random.Random(11)
        x0, x1 = ctx.cx - ctx.maxw / 2, ctx.cx + ctx.maxw / 2
        y0, y1 = ctx.top - 20 * ctx.s, ctx.bot + 20 * ctx.s
        _ST[k] = [(rnd.uniform(x0, x1), rnd.uniform(y0, y1), rnd.uniform(1.2, 4.2), rnd.uniform(0, 6.28)) for _ in range(170)]
    return _ST[k]

def _field(ctx, d, t, a=1.0):
    s = ctx.s
    x0, x1 = ctx.cx - ctx.maxw / 2, ctx.cx + ctx.maxw / 2
    y0, y1 = ctx.top - 20 * s, ctx.bot + 20 * s
    rrect(d, (x0 - 14 * s, y0 - 14 * s, x1 + 14 * s, y1 + 14 * s), 36 * s, rgba(C["dark"], 235 * a), outline=rgba(C["line"], 255 * a), width=int(3 * s))
    for k, (x, y, r, ph) in enumerate(_stars(ctx)):
        q = ease((t * 3 - k * 0.01) / 0.6) * a
        tw = 0.65 + 0.35 * math.sin(t * 2.2 + ph)
        rr = r * s * 0.8
        d.ellipse([x - rr, y - rr, x + rr, y + rr], fill=rgba(C["text"], 200 * tw * q))
    return x0, x1, y0, y1

def _title(ctx, L, t, text, y, size=78, delay=0.0):
    s = ctx.s; f = font("black", size * s)
    lines = wrap_tokens(tokens(text), f, ctx.maxw * 0.92)
    lh = size * 1.12 * s; th = len(lines) * lh
    def dr(dd, oy):
        draw_rich(dd, lines, f, ctx.cx, y - th / 2 + oy, lh)
    E.group(ctx, L, t, delay, dr, dy=24)

def sc_sky(ctx, L, sc, t, dur):
    """Campo de estrellas. mode: planet9 (¿dónde está?) | scan (prueba trayectorias + contador) | found (aparece el objeto)."""
    s = ctx.s; d = L.d
    mode = sc.get("mode", "planet9")
    x0, x1, y0, y1 = _field(ctx, d, t)
    W_, H_ = x1 - x0, y1 - y0
    if mode == "planet9":
        cx, cy = ctx.cx, y0 + H_ * 0.45
        p = ease((t - 0.3) / 1.0)
        for k in range(3):
            r = (90 + 70 * k + 18 * math.sin(t * 2 + k)) * s
            d.ellipse([cx - r, cy - r, cx + r, cy + r], outline=rgba(C["blue"], 140 * p / (k + 1)), width=int(4 * s))
        d.text((cx, cy), "?", font=font("black", 200 * s), fill=rgba(C["accent"], 255 * p), anchor="mm")
        if t > 0.15:
            E.pill(d, cx, y0 + 30 * s, sc.get("kicker", "PLANETA 9"), s, "accent")
        if sc.get("title"):
            _title(ctx, L, t, sc["title"], y1 - 110 * s, 70, 0.5)
    elif mode == "scan":
        ox, oy = x0 + W_ * 0.5, y0 + H_ * 0.40
        n = 60
        prog = clamp(t / max(1.0, dur * 0.85))
        rnd = random.Random(3)
        for i in range(n):
            ang = rnd.uniform(0, 2 * math.pi); ln = rnd.uniform(0.15, 0.30) * min(W_, H_)
            q = clamp(prog * n - i)
            if q <= 0: break
            ex, ey = ox + math.cos(ang) * ln * q, oy + math.sin(ang) * ln * q
            last = i >= int(prog * n) - 3
            d.line([(ox, oy), (ex, ey)], fill=rgba(C["accent"] if last else C["blue"], 230 if last else 80), width=int((4 if last else 2) * s))
        d.ellipse([ox - 9 * s, oy - 9 * s, ox + 9 * s, oy + 9 * s], fill=rgba(C["accent"]))
        val = int(25000 * ease(clamp(t / max(1.0, dur * 0.8))))
        E.pill(d, ctx.cx, y0 + 30 * s, sc.get("kicker", "EN CADA ZONA DEL CIELO"), s, "teal")
        rrect(d, (ctx.cx - ctx.maxw * 0.45, y1 - 260 * s, ctx.cx + ctx.maxw * 0.45, y1 - 24 * s), 30 * s, rgba(C["card"], 240))
        d.text((ctx.cx, y1 - 175 * s), "hasta " + E.fmt_num(val), font=font("black", 112 * s), fill=rgba(C["accent"]), anchor="mm")
        d.text((ctx.cx, y1 - 80 * s), "trayectorias posibles", font=font("b", 50 * s), fill=rgba(C["text"]), anchor="mm")
    elif mode == "found":
        ox, oy = x0 + W_ * 0.62, y0 + H_ * 0.38
        p = ease((t - 0.3) / 0.7)
        r = (240 - 180 * p) * s
        col = rgba(C["accent"], 255 * clamp(t / 0.3))
        d.ellipse([ox - r, oy - r, ox + r, oy + r], outline=col, width=int(5 * s))
        for a_ in range(4):
            ang = a_ * math.pi / 2
            d.line([(ox + math.cos(ang) * (r + 10 * s), oy + math.sin(ang) * (r + 10 * s)),
                    (ox + math.cos(ang) * (r + 50 * s), oy + math.sin(ang) * (r + 50 * s))], fill=col, width=int(5 * s))
        g = ease((t - 0.8) / 0.6)
        if g > 0:
            for k in range(3, 0, -1):
                rr = (10 + 12 * k) * s * g
                d.ellipse([ox - rr, oy - rr, ox + rr, oy + rr], fill=rgba(C["accent"], 45 * g))
            rr = 13 * s * g
            d.ellipse([ox - rr, oy - rr, ox + rr, oy + rr], fill=rgba(C["text"], 255 * g))
        if sc.get("title"):
            _title(ctx, L, t, sc["title"], y1 - 110 * s, 84, 0.2)

def sc_size(ctx, L, sc, t, dur):
    """Plutón vs. el candidato (≈ 1/3 del diámetro)."""
    s = ctx.s; d = L.d
    R = ctx.maxw * 0.27
    cy = ctx.mid - 20 * s
    px, nx = ctx.cx - ctx.maxw * 0.16, ctx.cx + ctx.maxw * 0.33
    p = ease(t / 0.6); q = ease((t - 0.9) / 0.6)
    if t > 0.1:
        E.pill(d, ctx.cx, ctx.top - 10 * s, sc.get("kicker", "TAMAÑO ESTIMADO"), s, "accent")
    if p > 0:
        r = R * p
        d.ellipse([px - r, cy - r, px + r, cy + r], fill=rgba((150, 130, 115), 255))
        d.ellipse([px - r * 0.55, cy - r * 0.05, px + r * 0.05, cy + r * 0.55], fill=rgba((235, 225, 210), 220 * p))
        d.text((px, cy + R + 60 * s), "Plutón", font=font("black", 56 * s), fill=rgba(C["text"], 255 * p), anchor="mm")
        d.text((px, cy + R + 116 * s), "≈ 2.377 km", font=font("m", 40 * s), fill=rgba(C["muted"], 255 * p), anchor="mm")
    if q > 0:
        r = R / 3 * q
        for k in range(3, 0, -1):
            rr = r + 14 * k * s
            d.ellipse([nx - rr, cy - rr, nx + rr, cy + rr], fill=rgba(C["accent"], 30 * q))
        d.ellipse([nx - r, cy - r, nx + r, cy + r], fill=rgba(C["accent"]))
        d.text((nx, cy + R + 60 * s), "Candidato", font=font("black", 56 * s), fill=rgba(C["accent"], 255 * q), anchor="mm")
        d.text((nx, cy + R + 116 * s), "700–900 km", font=font("m", 40 * s), fill=rgba(C["muted"], 255 * q), anchor="mm")
    g = ease((t - 2.0) / 0.5)
    if g > 0:
        d.text((ctx.cx, cy + R + 220 * s), "≈ 1/3 del diámetro", font=font("black", 70 * s), fill=rgba(C["text"], 255 * g), anchor="mm")

def _ellipse_pts(cx, cy, a, b, n=180, upto=1.0):
    return [(cx + a * math.cos(math.pi + 2 * math.pi * i / n), cy + b * math.sin(math.pi + 2 * math.pi * i / n)) for i in range(int(n * upto) + 1)]

def sc_orbit(ctx, L, sc, t, dur):
    """Órbitas esquemáticas: Plutón vs. el candidato (afelio ≈ 2× el de Plutón)."""
    s = ctx.s; d = L.d
    if t > 0.1:
        E.pill(d, ctx.cx, ctx.top - 10 * s, sc.get("kicker", "SU PUNTO MÁS LEJANO"), s, "accent")
    # unidades: UA. Plutón q=29.7 Q=49.3; candidato: afelio ≈ 2× (esquema; perihelio ilustrativo)
    pq, pQ = 29.7, 49.3
    nq, nQ = 38.0, 95.0
    span = nQ + nq
    k = ctx.maxw * 0.90 / span
    sx = ctx.cx + (nQ - span / 2) * k   # el Sol (foco)
    sy = ctx.mid
    def orb(q_, Q_, col, width, upto, alpha):
        a = (q_ + Q_) / 2; c = (Q_ - q_) / 2; b = math.sqrt(a * a - c * c)
        pts = _ellipse_pts(sx - c * k, sy, a * k, b * k, upto=upto)
        if len(pts) > 1:
            d.line(pts, fill=rgba(col, alpha), width=int(width * s))
    p1 = ease(t / 1.0); p2 = ease((t - 0.8) / 1.4)
    orb(pq, pQ, C["blue"], 4, p1, 230)
    if p2 > 0:
        orb(nq, nQ, C["accent"], 5, p2, 255)
    for r_, al in ((34, 70), (24, 110), (16, 255)):
        rr = r_ * s
        d.ellipse([sx - rr, sy - rr, sx + rr, sy + rr], fill=rgba((255, 190, 60), al))
    d.text((sx, sy + 62 * s), "Sol", font=font("b", 40 * s), fill=rgba(C["text"]), anchor="mm")
    if p1 > 0.95:
        xp = sx - pQ * k
        d.ellipse([xp - 12 * s, sy - 12 * s, xp + 12 * s, sy + 12 * s], fill=rgba(C["blue"]))
        d.text((xp + 6 * s, sy + 44 * s), "Plutón", font=font("b", 36 * s), fill=rgba(C["blue"]), anchor="mm")
    if p2 > 0.95:
        xn = sx - nQ * k
        d.ellipse([xn - 14 * s, sy - 14 * s, xn + 14 * s, sy + 14 * s], fill=rgba(C["accent"]))
        d.text((xn + 24 * s, sy - 46 * s), "Candidato", font=font("b", 36 * s), fill=rgba(C["accent"]), anchor="lm")
    g = ease((t - 2.4) / 0.5)
    if g > 0:
        yb = ctx.bot - 20 * s
        d.text((ctx.cx, yb), "casi ×2 de lejos", font=font("black", 74 * s), fill=rgba(C["text"], 255 * g), anchor="mm")
        d.text((ctx.cx, yb + 62 * s), "esquema ilustrativo", font=font("m", 32 * s), fill=rgba(C["muted"], 200 * g), anchor="mm")

E.sc_sky = sc_sky; E.sc_size = sc_size; E.sc_orbit = sc_orbit

SCENES = [
 dict(at=0, type="sky", mode="planet9", kicker="EL PLANETA 9", title="Una IA salió a *buscarlo*…"),
 dict(at=1, type="headline", icon="search", kicker="UNIVERSIDAD DE TORONTO", text="Estudia *galaxias*", size=120, sub="y nunca había buscado un planeta enano"),
 dict(at=2, type="quote", text="Por favor, encuentra el *Planeta 9*.", author="Su pedido a Claude, la IA de Anthropic", size=84),
 dict(at=3, type="headline", icon="code", kicker="DATOS PÚBLICOS · NASA", text="Escribió su propio *programa*", size=100, sub="y revisó imágenes del telescopio TESS"),
 dict(at=4, type="sky", mode="scan"),
 dict(at=5, type="sky", mode="found", title="En menos de *5 horas*"),
 dict(at=6, type="headline", icon="cross", icon_col="red", text="No era el *Planeta 9*", size=118),
 dict(at=7, type="size"),
 dict(at=8, type="orbit"),
 dict(at=9, type="headline", icon="clock", kicker="EN LOS DATOS DESDE", text="*2019*", size=220, sub="y nadie lo había visto"),
 dict(at=10, type="headline", icon="check", icon_col="teal", kicker="DESCUBRIMIENTO INDEPENDIENTE", text="Un equipo del *MIT* también lo halló", size=96),
 dict(at=11, type="headline", icon="warning", text="Aún es *candidato*", size=120, sub="falta la confirmación oficial"),
 dict(at=12, type="headline", text="Más en *Pulso IA*", size=100),
]

SHORTS = [
 dict(name="short_planeta_enano", title="Una IA buscó el Planeta 9", sents=list(range(13)),
      end_text="Suscríbete a *Pulso IA*", end_button="SUSCRÍBETE"),
]
