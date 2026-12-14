# Pulso IA · Short: cuánta agua y electricidad gasta una consulta a ChatGPT (informe de OpenAI, 9 dic. 2026; datos de julio de 2026).
# Fuentes: ABC News (11 dic. 2026), Interesting Engineering (9 dic.), Smart Water Magazine (dic. 2026). "at" = índice de frase.
import math
import engine as E
from engine import C, rgba, ease, clamp, font, rrect, tokens, wrap_tokens, draw_rich

CHAPTERS = ["SHORT"]

WATER = (80, 170, 255)

def _drop_pts(cx, cy, r, n=90):
    """Contorno de gota: círculo abajo y punta arriba (cy = centro del círculo)."""
    pts = []
    for i in range(n + 1):
        a = -math.pi / 2 + 2 * math.pi * i / n
        x = math.cos(a); y = math.sin(a)
        if y < 0:
            k = -y
            x *= (1 - k) ** 0.9
            y = -k * 1.9
        pts.append((cx + x * r, cy + y * r))
    return pts

def _drop(d, cx, cy, r, a=1.0):
    pts = _drop_pts(cx, cy, r)
    d.polygon(pts, fill=rgba(WATER, 235 * a))
    hr = r * 0.22
    d.ellipse([cx - r * 0.45 - hr, cy - r * 0.15 - hr, cx - r * 0.45 + hr, cy - r * 0.15 + hr], fill=rgba((235, 245, 255), 170 * a))

def _title(ctx, L, t, text, y, size=84, delay=0.0):
    s = ctx.s; f = font("black", size * s)
    lines = wrap_tokens(tokens(text), f, ctx.maxw * 0.92)
    lh = size * 1.12 * s; th = len(lines) * lh
    E.group(ctx, L, t, delay, lambda dd, oy: draw_rich(dd, lines, f, ctx.cx, y - th / 2 + oy, lh), dy=24)

def sc_drop(ctx, L, sc, t, dur):
    """mode ask: gota grande con '?' | seed: gota diminuta junto a una semilla de sésamo (ampliadas)."""
    s = ctx.s; d = L.d
    mode = sc.get("mode", "ask")
    if mode == "ask":
        p = ease(t / 0.7)
        cy = ctx.mid - 35 * s
        r = 190 * s * (0.6 + 0.4 * p) * (1 + 0.02 * math.sin(t * 3))
        _drop(d, ctx.cx, cy, r, p)
        d.text((ctx.cx, cy + 10 * s), "?", font=font("black", 250 * s), fill=rgba(C["dark"], 255 * p), anchor="mm")
        if t > 0.1:
            E.pill(d, ctx.cx, ctx.top - 20 * s, sc.get("kicker", "UNA PREGUNTA A CHATGPT"), s, "accent")
        _title(ctx, L, t, sc.get("title", "¿Cuánta *agua*?"), ctx.bot - 60 * s, 86, 0.3)
    else:
        if t > 0.1:
            E.pill(d, ctx.cx, ctx.top - 20 * s, sc.get("kicker", "AGUA EN EL CENTRO DE DATOS"), s, "teal")
        p = ease((t - 0.1) / 0.6)
        d.text((ctx.cx, ctx.top + 150 * s), E.fmt_num(0.002 * p, 3) + " mL", font=E.fit("black", 190 * s, "0,002 mL", ctx.maxw),
               fill=rgba(C["accent"], 255 * ease(t / 0.3)), anchor="mm")
        q = ease((t - 1.2) / 0.7)
        cy = ctx.mid + 150 * s
        if q > 0:
            _drop(d, ctx.cx - 170 * s, cy + 20 * s, 66 * s, q)
            sx, sy = ctx.cx + 170 * s, cy
            w_, h_ = 62 * s, 112 * s
            pts = []
            for i in range(61):
                a = 2 * math.pi * i / 60
                x = math.sin(a); y = -math.cos(a)
                x *= (0.55 + 0.45 * (y + 1) / 2)
                pts.append((sx + x * w_, sy + y * h_))
            d.polygon(pts, fill=rgba((238, 222, 180), 255 * q), outline=rgba((200, 180, 130), 255 * q))
            d.text((ctx.cx, cy), "≈", font=font("black", 110 * s), fill=rgba(C["accent"], 255 * q), anchor="mm")
            d.text((ctx.cx - 170 * s, cy + 160 * s), "la gota", font=font("b", 42 * s), fill=rgba(C["text"], 255 * q), anchor="mm")
            d.text((sx, cy + 160 * s), "sésamo", font=font("b", 42 * s), fill=rgba(C["text"], 255 * q), anchor="mm")
            d.text((ctx.cx, cy + 225 * s), "imagen ampliada", font=font("m", 30 * s), fill=rgba(C["muted"], 200 * q), anchor="mm")

def sc_tv(ctx, L, sc, t, dur):
    """Una tele encendida con un contador de segundos hasta 15."""
    s = ctx.s; d = L.d
    p = ease(t / 0.5)
    w_ = ctx.maxw * 0.82; h_ = w_ * 9 / 16
    x0, y0 = ctx.cx - w_ / 2, ctx.mid - h_ / 2 - 40 * s
    if t > 0.1:
        E.pill(d, ctx.cx, ctx.top - 20 * s, sc.get("kicker", "ES COMO…"), s, "accent")
    d.line([(ctx.cx - 90 * s, y0 + h_ + 20 * s), (ctx.cx - 140 * s, y0 + h_ + 90 * s)], fill=rgba(C["card2"], 255 * p), width=int(14 * s))
    d.line([(ctx.cx + 90 * s, y0 + h_ + 20 * s), (ctx.cx + 140 * s, y0 + h_ + 90 * s)], fill=rgba(C["card2"], 255 * p), width=int(14 * s))
    rrect(d, (x0 - 22 * s, y0 - 22 * s, x0 + w_ + 22 * s, y0 + h_ + 22 * s), 34 * s, rgba(C["card2"], 255 * p))
    on = ease((t - 0.3) / 0.4)
    rrect(d, (x0, y0, x0 + w_, y0 + h_), 18 * s, rgba((int(15 + 35 * on), int(22 + 60 * on), int(45 + 110 * on)), 255 * p))
    sec = int(15 * clamp((t - 0.4) / max(1.0, dur * 0.7)))
    if on > 0:
        d.text((ctx.cx, y0 + h_ / 2), f"{sec} s", font=font("black", 180 * s), fill=rgba(C["accent"], 255 * on), anchor="mm")
    g = ease((t - 0.6) / 0.5)
    if g > 0:
        txt = "≈ 15 segundos de tele"
        d.text((ctx.cx, y0 + h_ + 180 * s), txt, font=E.fit("black", 76 * s, txt, ctx.maxw), fill=rgba(C["text"], 255 * g), anchor="mm")

E.sc_drop = sc_drop; E.sc_tv = sc_tv

SCENES = [
 dict(at=0, type="drop", mode="ask", title="¿Cuánta *agua* gasta?"),
 dict(at=1, type="headline", icon="chat", kicker="INFORME DE OPENAI · 9 DIC.", text="Sus propias *cifras*", size=120, sub="con datos reales de julio de 2026"),
 dict(at=2, type="number", value=0.33, dec=2, suffix=" Wh", kicker="CONSULTA TÍPICA", label="de *electricidad*", color="accent"),
 dict(at=3, type="tv"),
 dict(at=4, type="headline", icon="search", kicker="EN EL CENTRO DE DATOS", text="¿Y el *agua*?", size=150),
 dict(at=5, type="drop", mode="seed"),
 dict(at=6, type="bars", title="Electricidad por consulta (Wh)", items=[("típica", 0.33, "blue", "0,33"), ("promedio", 2.9, "accent", "2,9")]),
 dict(at=6.55, type="headline", icon="warning", kicker="CASI ×9", text="Unas pocas tareas *pesadas* se llevan la mayor parte", size=84),
 dict(at=7, type="compare", title="Agua por consulta típica", left=("solo en el centro de datos", "0,002 mL", "blue"),
      right=("sumando el agua para producir la electricidad", "≈ 0,9 mL", "accent"), stagger=1.6),
 dict(at=8, type="headline", icon="cross", icon_col="red", kicker="LO QUE NO INCLUYE", text="El *entrenamiento* de los modelos", size=104,
      sub="y cubre solo una parte de sus centros de datos"),
 dict(at=9, type="headline", icon="chart_down", text="La cuenta *completa* todavía no está", size=104),
 dict(at=10, type="headline", text="Más en *Pulso IA*", size=120),
]

SHORTS = [
 dict(name="short_agua_chatgpt", title="¿Cuánta agua gasta ChatGPT?", sents=list(range(11)),
      end_text="Suscríbete a *Pulso IA*", end_button="SUSCRÍBETE"),
]
