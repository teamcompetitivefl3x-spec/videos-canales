# Pulso IA · Short: por miedo a los ciberataques con IA, las empresas vuelven al papel (Xerox se dispara, Kodak revive el microfilm).
# Fuentes: Fast Company (23 dic. 2026), Techzine (23 dic.), Yahoo Finance/BeInCrypto (22 dic.), Business Today (24 dic.),
# Gizmodo (9 dic.), The Hill (9 dic.), Business Insurance (11 dic.), WSJ citado por Fast Company (18 dic.).
# "at" = índice de frase.
import math
import engine as E
from engine import C, rgba, ease, clamp, font, fit, rrect, tokens, wrap_tokens, draw_rich, fmt_num

CHAPTERS = ["SHORT"]

def _sheet(d, x, y, w, h, a, rot_lines=6, col=None):
    rrect(d, (x, y, x + w, y + h), 14, rgba(col or (245, 246, 250), a), outline=rgba(C["line"], a), width=2)
    for k in range(rot_lines):
        ly = y + h * (0.18 + k * 0.12)
        lw = w * (0.72 if k % 3 else 0.5)
        d.rounded_rectangle([x + w * 0.12, ly, x + w * 0.12 + lw, ly + h * 0.035], radius=4, fill=rgba((170, 176, 196), a))

def sc_paper(ctx, L, sc, t, dur):
    """Pantalla con alerta + hojas de papel que caen y se apilan; texto grande abajo."""
    s = ctx.s; d = L.d
    E.pill(d, ctx.cx, ctx.top - 10 * s, sc["kicker"], s, sc.get("kick_col", "accent"))
    sw, sh = 520 * s, 300 * s
    sx, sy = ctx.cx - sw / 2, ctx.top + 70 * s
    pa = 255 * (1 - 0.6 * ease((t - 1.2) / 0.6))
    rrect(d, (sx, sy, sx + sw, sy + sh), 26 * s, rgba(C["card"], pa), outline=rgba(C["red"], pa), width=int(5 * s))
    blink = 0.55 + 0.45 * math.sin(t * 9)
    E.icon(d, "warning", ctx.cx, sy + sh * 0.42, 62 * s, "red", pa * blink)
    d.text((ctx.cx, sy + sh * 0.82), "ATAQUE CON IA", font=font("black", 42 * s), fill=rgba(C["red"], pa), anchor="mm")
    base_y = ctx.top + 690 * s
    pw, ph = 300 * s, 390 * s
    n = 7
    for k in range(n):
        st = 0.5 + k * 0.28
        q = ease((t - st) / 0.45)
        if q <= 0: continue
        off = (k % 2 * 2 - 1) * 26 * s * (1 - k / n)
        x = ctx.cx - pw / 2 + off + (1 - q) * (k % 2 * 2 - 1) * 160 * s
        y = base_y - ph - k * 10 * s - (1 - q) * 420 * s
        _sheet(d, x, y, pw, ph, 255 * min(1, q * 1.5))
    f = font("black", 92 * s)
    lines = wrap_tokens(tokens(sc["text"]), f, ctx.maxw)
    draw_rich(d, lines, f, ctx.cx, base_y + 30 * s, 100 * s, reveal=clamp((t - 0.2) / 1.0))

def sc_stock(ctx, L, sc, t, dur):
    """Gráfico de acción que se dispara (ilustrativo) + cifra enorme."""
    s = ctx.s; d = L.d
    E.pill(d, ctx.cx, ctx.top - 10 * s, sc["kicker"], s)
    gx0, gx1 = ctx.cx - ctx.maxw / 2 + 20 * s, ctx.cx + ctx.maxw / 2 - 20 * s
    gy0, gy1 = ctx.top + 340 * s, ctx.bot - 30 * s
    a0 = 255 * ease(t / 0.4)
    rrect(d, (gx0 - 20 * s, gy0 - 30 * s, gx1 + 20 * s, gy1 + 20 * s), 30 * s, rgba(C["card"], 200 * a0 / 255))
    for k in range(4):
        yy = gy0 + (gy1 - gy0) * k / 3
        d.line([(gx0, yy), (gx1, yy)], fill=rgba(C["line"], a0 * 0.6), width=2)
    vals = sc["vals"]; n = len(vals); vmin, vmax = min(vals), max(vals)
    pts = [(gx0 + (gx1 - gx0) * i / (n - 1), gy1 - 30 * s - (gy1 - gy0 - 60 * s) * (v - vmin) / (vmax - vmin)) for i, v in enumerate(vals)]
    p = clamp((t - 0.3) / max(1.0, dur * 0.55)) * (n - 1)
    k = min(int(p), n - 1); fr = p - k
    shown = pts[: k + 1]
    if k + 1 < n:
        (x0, y0), (x1, y1) = pts[k], pts[k + 1]
        shown = shown + [(x0 + (x1 - x0) * fr, y0 + (y1 - y0) * fr)]
    if len(shown) > 1:
        poly = shown + [(shown[-1][0], gy1), (shown[0][0], gy1)]
        d.polygon(poly, fill=rgba(C["teal"], 45))
        d.line(shown, fill=rgba(C["teal"]), width=int(9 * s), joint="curve")
    hx, hy = shown[-1]
    r = 16 * s * (1 + 0.15 * math.sin(t * 8))
    d.ellipse([hx - r, hy - r, hx + r, hy + r], fill=rgba(C["teal"]))
    d.text((gx1, gy1 + 45 * s), "gráfico ilustrativo", font=font("m", 28 * s), fill=rgba(C["muted"], 170 * a0 / 255), anchor="rm")
    q = ease((t - 0.2) / 1.2)
    big = "+" + fmt_num(sc["value"] * q) + " %"
    fn = fit("black", 200 * s, "+" + fmt_num(sc["value"]) + " %", ctx.maxw)
    d.text((ctx.cx, ctx.top + 160 * s), big, font=fn, fill=rgba(C["teal"], a0), anchor="mm")
    fl = font("b", 48 * s)
    draw_rich(d, wrap_tokens(tokens(sc["label"]), fl, ctx.maxw), fl, ctx.cx, ctx.top + 265 * s, 58 * s, alpha=255 * ease((t - 0.5) / 0.4))

def sc_reel(ctx, L, sc, t, dur):
    """Bobina de microfilm girando + contador de años."""
    s = ctx.s; d = L.d
    E.pill(d, ctx.cx, ctx.top - 10 * s, sc["kicker"], s)
    p = ease(t / 0.5)
    cx, cy, R = ctx.cx - 200 * s, ctx.top + 290 * s, 190 * s
    fy0, fy1 = cy + R - 120 * s, cy + R - 10 * s
    fx1 = ctx.cx + ctx.maxw / 2
    d.rectangle([cx, fy0, fx1, fy1], fill=rgba((60, 44, 20), 255 * p))
    fw = 90 * s; off = (t * 120 * s) % fw
    x = cx + R * 0.6 - off
    while x < fx1:
        xa, xb = max(x + 8 * s, cx + R * 0.6), min(x + fw - 8 * s, fx1)
        if xb > xa + 1:
            d.rectangle([xa, fy0 + 16 * s, xb, fy1 - 16 * s], fill=rgba((200, 160, 90), 200 * p))
        x += fw
    for edge in (fy0 + 4 * s, fy1 - 10 * s):
        xx = cx - (off / 2) % (26 * s)
        while xx < fx1 - 12 * s:
            d.rectangle([xx, edge, xx + 12 * s, edge + 6 * s], fill=rgba(C["dark"], 255 * p)); xx += 26 * s
    d.ellipse([cx - R, cy - R, cx + R, cy + R], fill=rgba(C["card2"], 255 * p), outline=rgba(C["accent"], 255 * p), width=int(8 * s))
    d.ellipse([cx - R * 0.72, cy - R * 0.72, cx + R * 0.72, cy + R * 0.72], fill=rgba((90, 66, 30), 255 * p))
    ang = t * 1.6
    for k in range(3):
        a = ang + k * 2 * math.pi / 3
        hx, hy = cx + math.cos(a) * R * 0.45, cy + math.sin(a) * R * 0.45
        hr = R * 0.17
        d.ellipse([hx - hr, hy - hr, hx + hr, hy + hr], fill=rgba(C["dark"], 255 * p))
    d.ellipse([cx - R * 0.14, cy - R * 0.14, cx + R * 0.14, cy + R * 0.14], fill=rgba(C["accent"], 255 * p))
    q = ease((t - 0.4) / 1.6)
    yrs = int(round(sc["value"] * q))
    yb = ctx.top + 640 * s
    d.text((ctx.cx, yb), fmt_num(yrs), font=font("black", 230 * s), fill=rgba(C["accent"], 255 * ease((t - 0.3) / 0.3)), anchor="mm")
    fl = font("b", 52 * s)
    draw_rich(d, wrap_tokens(tokens(sc["label"]), fl, ctx.maxw), fl, ctx.cx, yb + 130 * s, 62 * s, alpha=255 * ease((t - 0.6) / 0.4))

E.sc_paper = sc_paper
E.sc_stock = sc_stock
E.sc_reel = sc_reel

SCENES = [
 dict(at=0, type="paper", kicker="DICIEMBRE 2026", text="Las empresas vuelven al *papel*"),
 dict(at=1, type="stock", kicker="XEROX · LAS FOTOCOPIADORAS", value=42, label="en *un solo día*",
      vals=[0.62, 0.55, 0.51, 0.56, 0.60, 0.68, 0.75, 1.07]),
 dict(at=2, type="number", value=127, prefix="+", suffix=" %", color="teal", kicker="EN 5 DÍAS · FAST COMPANY", label="más que *duplicó* su valor"),
 dict(at=3, type="headline", icon="warning", icon_col="red", kicker="EL MOTIVO", text="Miedo a los *ciberataques con IA*", size=100),
 dict(at=4, type="quote", text="Imprimir lo *importante*", author="lo que piden algunos directores ejecutivos, según el Wall Street Journal", size=84),
 dict(at=5, type="reel", kicker="KODAK REVIVE EL MICROFILM", value=500, label="años puede *durar*"),
 dict(at=6, type="stats", title="EL MICROFILM", cards=[("Sin software", "no necesita actualizaciones", "teal"), ("Sin enchufe", "no gasta energía guardado", "teal"), ("Sin internet", "nadie entra a distancia", "teal")], stagger=1.3),
 dict(at=7, type="headline", icon="search", kicker="PERO OJO", text="Xerox no informó *más pedidos*", size=104),
 dict(at=8, type="number", value=47, prefix="≈", suffix=" %", color="red", kicker="APUESTAS A LA BAJA", label="de sus acciones en circulación"),
 dict(at=9, type="number", value=94, prefix="−", suffix=" %", color="red", kicker="EN 5 AÑOS", label="vale *mucho menos* que antes"),
 dict(at=10, type="headline", icon="chat", text="¿Tú *imprimirías* lo importante?", size=110),
 dict(at=11, type="headline", text="Más en *Pulso IA*", size=110),
]

SHORTS = [
 dict(name="short_papel", title="La IA nos devuelve al papel", sents=list(range(12)),
      end_text="Suscríbete a *Pulso IA*", end_button="SUSCRÍBETE"),
]
