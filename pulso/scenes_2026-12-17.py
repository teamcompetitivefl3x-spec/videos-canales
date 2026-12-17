# Pulso IA · La IA perfecta en matemáticas que no te gana leyendo un reloj (explicador, 17 dic. 2026). "at" = índice de frase.
import math, random
import engine as E
from PIL import Image, ImageDraw
from engine import C, rgba, ease, ease_io, clamp, font, rrect, tokens, wrap_tokens, draw_rich

CHAPTERS = ["INTRO", "EL GENIO", "EL RELOJ", "SIEMPRE LAS 10:10", "VE LO QUE ESPERA VER", "LA PARADOJA", "DE 13 A 88", "QUÉ HACER CON ESTO", "CIERRE"]

# ---------- utilidades ----------
SS = 2  # supermuestreo para bordes suaves
ROM = ["XII", "I", "II", "III", "IV", "V", "VI", "VII", "VIII", "IX", "X", "XI"]

def tile(w, h):
    im = Image.new("RGBA", (int(w * SS), int(h * SS)), (0, 0, 0, 0)); return im, ImageDraw.Draw(im)

def paste(L, im, x, y, a=1.0):
    im = im.resize((im.width // SS, im.height // SS), Image.LANCZOS)
    L.im.alpha_composite(E.apply_alpha(im, a), (max(0, int(x)), max(0, int(y)))) if x >= 0 and y >= 0 else None

def clock(L, cx, cy, r, h, m, style="plain", a=1.0, hands=1.0, ring="text"):
    """Reloj de agujas. style: plain | roman | mirror | arrow | color | dots. hands: 0..1 las agujas giran hasta su lugar."""
    if a <= 0.01: return
    R = r * 1.08; im, d = tile(2 * R, 2 * R); c = R * SS; q = r * SS
    face = {"color": (70, 48, 120), "roman": (244, 236, 214), "arrow": (30, 60, 74)}.get(style, (244, 246, 252))
    dark = style in ("color", "arrow"); ink = C["text"] if dark else C["dark"]
    d.ellipse([c - q * 1.06, c - q * 1.06, c + q * 1.06, c + q * 1.06], fill=rgba(C[ring] if ring != "text" else C["line"]))
    d.ellipse([c - q * 0.97, c - q * 0.97, c + q * 0.97, c + q * 0.97], fill=rgba(face))
    if style == "color":
        for k in range(12):
            col = [C["red"], C["teal"], C["blue"], C["accent"]][k % 4]
            d.pieslice([c - q * .97, c - q * .97, c + q * .97, c + q * .97], k * 30 - 90, k * 30 - 60, fill=(*[int(v * .62) for v in col], 255))
    sg = -1 if style == "mirror" else 1
    for k in range(60):
        th = math.radians(k * 6 - 90); big = k % 5 == 0
        if style == "dots" and not big: continue
        r0, r1 = q * (0.86 if big else 0.91), q * 0.95
        d.line([(c + r0 * math.cos(th), c + r0 * math.sin(th)), (c + r1 * math.cos(th), c + r1 * math.sin(th))], fill=rgba(ink), width=max(1, int(q * (0.022 if big else 0.009))))
    if style != "dots" and r > 40:
        for k in range(12):
            th = math.radians(k * 30 - 90); x, y = c + sg * q * 0.71 * math.cos(th), c + q * 0.71 * math.sin(th)
            s_ = ROM[k] if style == "roman" else str(k or 12)
            ft = font("b", q * (0.135 if style == "roman" else 0.17))
            if style in ("roman", "mirror"):   # números girados / espejados
                w = int(q * 0.36); g = Image.new("RGBA", (w, w), (0, 0, 0, 0)); ImageDraw.Draw(g).text((w / 2, w / 2), s_, font=ft, fill=rgba(ink), anchor="mm")
                g = g.transpose(Image.FLIP_LEFT_RIGHT) if style == "mirror" else g.rotate(-k * 30, Image.BICUBIC)
                im.alpha_composite(g, (int(x - w / 2), int(y - w / 2)))
            else:
                d.text((x, y), s_, font=ft, fill=rgba(ink), anchor="mm")
    p = ease_io(hands); tot = (h % 12) * 60 + m
    ah, am = math.radians(tot * 0.5 * p - 90), math.radians((m * 6) * p + 0 - 90)
    for ang, ln, w, col in ((ah, 0.46, 0.065, ink), (am, 0.74, 0.042, C["red"] if not dark else C["accent"])):
        x1, y1 = c + sg * q * ln * math.cos(ang), c + q * ln * math.sin(ang)
        x0, y0 = c - sg * q * 0.12 * math.cos(ang), c - q * 0.12 * math.sin(ang)
        d.line([(x0, y0), (x1, y1)], fill=rgba(col), width=int(q * w))
        if style == "arrow":
            ux, uy = sg * math.cos(ang), math.sin(ang); t_ = q * 0.13
            d.polygon([(x1 + ux * t_, y1 + uy * t_), (x1 - uy * t_ * .7, y1 + ux * t_ * .7), (x1 + uy * t_ * .7, y1 - ux * t_ * .7)], fill=rgba(col))
        else:
            for xx, yy in ((x1, y1), (x0, y0)):
                d.ellipse([xx - q * w / 2, yy - q * w / 2, xx + q * w / 2, yy + q * w / 2], fill=rgba(col))
    d.ellipse([c - q * .055, c - q * .055, c + q * .055, c + q * .055], fill=rgba(ink))
    paste(L, im, cx - R, cy - R, a)

def caption(ctx, L, sc, t, size=60):
    """Texto al pie del área útil; devuelve la y superior del bloque."""
    if not sc.get("text"): return ctx.bot
    s = ctx.s; f = font("black", sc.get("size", size) * s); ln = wrap_tokens(tokens(sc["text"]), f, ctx.maxw)
    h = len(ln) * f.size * 1.15; y = ctx.bot - h
    draw_rich(L.d, ln, f, ctx.cx, y, f.size * 1.15, alpha=255 * ease((t - sc.get("text_at", 0.3)) / 0.5))
    return y

def sc_clock(ctx, L, sc, t, dur):
    """Un reloj grande. times: lista de (etiqueta, color) a la derecha que aparecen en says_at."""
    s = ctx.s; yb = caption(ctx, L, sc, t)
    r = min((yb - ctx.top) / 2 - 24 * s, 340 * s); cy = (ctx.top + yb) / 2 - 8 * s
    says = sc.get("says", []); cx = ctx.cx - (330 * s if says else 0)
    hh, mm = sc.get("time", (7, 22))
    clock(L, cx, cy, r, hh, mm, sc.get("style", "plain"), ease(t / 0.4), 1 if sc.get("still") else clamp(t / 1.0), sc.get("ring", "accent"))
    for i, (lab, val, col) in enumerate(says):
        at = sc.get("says_at", [0.6, 1.8])[i]; q = ease((t - at) / 0.4)
        if q <= 0: continue
        bh = 210 * s; y = cy - (len(says) * (bh + 30 * s) - 30 * s) / 2 + i * (bh + 30 * s); x = ctx.cx + 120 * s
        rrect(L.d, (x, y, x + 620 * s, y + bh), 30 * s, rgba(C["card"], 255 * q), outline=rgba(C[col], 255 * q), width=int(4 * s))
        L.d.text((x + 40 * s, y + 52 * s), lab, font=font("sb", 34 * s), fill=rgba(C["muted"], 255 * q), anchor="lm")
        L.d.text((x + 40 * s, y + 132 * s), val, font=E.fit("black", 96 * s, val, 540 * s), fill=rgba(C[col], 255 * q), anchor="lm")

def sc_clocks(ctx, L, sc, t, dur):
    """Grilla de relojes. mode: mix (estilos y horas variadas) | ten (pct de ellos a las 10:10) | three (3 grandes)."""
    s = ctx.s; yb = caption(ctx, L, sc, t); mode = sc.get("mode", "mix"); rnd = random.Random(sc.get("seed", 4))
    if mode == "three":
        r = min(200 * s, (yb - ctx.top) / 2 - 30 * s); cy = (ctx.top + yb) / 2
        ts = sc.get("times", [(10, 10)] * 3); rings = sc.get("rings", ["accent"] * 3)
        for k in range(3):
            clock(L, ctx.cx + (k - 1) * r * 2.5, cy, r, *ts[k], ["plain", "roman", "arrow"][k], ease((t - k * .18) / .4), clamp((t - k * .18) / .9), rings[k])
        return
    cols, rows = sc.get("grid", (9, 4)); cell = min(ctx.maxw * 1.05 / cols, (yb - ctx.top - 20 * s) / rows); r = cell * 0.41
    x0 = ctx.cx - cols * cell / 2; y0 = (ctx.top + yb) / 2 - rows * cell / 2 - 6 * s; n = cols * rows
    order = list(range(n)); rnd.shuffle(order); ten = set(order[:round(n * sc.get("pct", .67))]) if mode == "ten" else set()
    st_ = ["plain", "roman", "color", "dots", "mirror", "arrow"]
    for k in range(n):
        j, i = divmod(k, cols); hh, mm = rnd.randrange(12), rnd.randrange(0, 60, 1); sty = st_[rnd.randrange(6)] if mode == "mix" else ["plain", "roman", "arrow"][k % 3]
        if k in ten: hh, mm = 10, 10
        q = ease((t - (i + j) * .05) / .35)
        clock(L, x0 + (i + .5) * cell, y0 + (j + .5) * cell, r, hh, mm, sty, q * (1 if mode == "mix" or k in ten else .45), 1, "accent" if k in ten else "text")

def sc_animal(ctx, L, sc, t, dur):
    """Animal genérico con n patas: kind 'dog' (cuadrúpedo) o 'bird'. La pata extra aparece en extra_at."""
    s = ctx.s; yb = caption(ctx, L, sc, t); kind = sc.get("kind", "dog"); says = sc.get("says")
    H = yb - ctx.top - 20 * s; W_ = H * 1.5; im, d = tile(W_, H); u = H * SS / 10; a = ease(t / .4)
    ox = W_ * SS / 2; body = rgba(C["blue"]); shade = rgba((66, 104, 196)); hot = rgba(C["accent"]); dk = rgba(C["dark"])
    ex = ease((t - sc.get("extra_at", 1.0)) / .5) if sc.get("extra", True) else 0
    def leg(x, y0, y1, w, col): rrect(d, (ox + x * u - w * u / 2, y0 * u, ox + x * u + w * u / 2, y1 * u), w * u / 2.2, col)
    d.ellipse([ox - 5.2 * u, 9.25 * u, ox + 5.2 * u, 9.75 * u], fill=rgba(C["dark"], 130))
    if kind == "dog":
        leg(-2.35, 5, 9.4, .8, shade); leg(2.0, 5, 9.4, .8, shade)
        if ex > 0: leg(-.1, 5, 5 + 4.4 * ex, .85, hot)
        rrect(d, (ox - 3.7 * u, 3.5 * u, ox + 3.3 * u, 6.6 * u), 1.4 * u, body)
        leg(-3.15, 5, 9.5, .85, body); leg(2.8, 5, 9.5, .85, body)
        d.line([(ox - 3.4 * u, 4.2 * u), (ox - 4.5 * u, 3.1 * u), (ox - 4.7 * u, 1.9 * u)], fill=body, width=int(.5 * u), joint="curve")
        rrect(d, (ox + 2.5 * u, 1.2 * u, ox + 4.9 * u, 4.2 * u), 1.0 * u, body)
        rrect(d, (ox + 4.0 * u, 2.5 * u, ox + 6.0 * u, 3.9 * u), .6 * u, body)
        d.ellipse([ox + 5.6 * u, 2.5 * u, ox + 6.15 * u, 3.0 * u], fill=dk); d.ellipse([ox + 4.1 * u, 2.0 * u, ox + 4.5 * u, 2.45 * u], fill=dk)
        d.polygon([(ox + 2.6 * u, 1.6 * u), (ox + 3.6 * u, 1.3 * u), (ox + 2.7 * u, 3.7 * u), (ox + 2.1 * u, 3.3 * u)], fill=shade)
    else:
        org = rgba(C["red"])
        for x, col, k in ((-.9, org, 1), (.9, org, 1), (0, hot, ex)):
            if k <= 0: continue
            leg(x, 6.4, 6.4 + 2.7 * k, .34, col)
            if k > .9:
                for dx in (-.6, 0, .6): d.line([(ox + x * u, 9.0 * u), (ox + (x + dx) * u, 9.5 * u)], fill=col, width=int(.25 * u))
        wh = rgba((240, 243, 252)); d.ellipse([ox - 2.9 * u, 3.0 * u, ox + 2.3 * u, 7.2 * u], fill=wh)
        d.polygon([(ox - 2.6 * u, 4.4 * u), (ox - 4.2 * u, 2.6 * u), (ox - 3.7 * u, 5.4 * u), (ox - 2.2 * u, 6.2 * u)], fill=wh)
        rrect(d, (ox + .8 * u, 1.0 * u, ox + 2.6 * u, 5.4 * u), .9 * u, wh); d.ellipse([ox - 1.9 * u, 4.2 * u, ox + .8 * u, 6.3 * u], fill=rgba((205, 212, 232)))
        for k in range(3): d.ellipse([ox + (.9 + k * .5) * u, .45 * u, ox + (1.6 + k * .5) * u, 1.35 * u], fill=org)
        d.polygon([(ox + 2.5 * u, 1.9 * u), (ox + 3.5 * u, 2.3 * u), (ox + 2.5 * u, 2.7 * u)], fill=hot); d.ellipse([ox + 1.75 * u, 1.65 * u, ox + 2.1 * u, 2.0 * u], fill=dk)
    cx = ctx.cx - (300 * s if says else 0); paste(L, im, cx - W_ / 2, ctx.top, a)
    for i, (lab, val, col) in enumerate(says or []):
        q = ease((t - sc.get("says_at", [.6, 1.8])[i]) / .4)
        if q <= 0: continue
        bh = 200 * s; x = ctx.cx + 260 * s; y = (ctx.top + yb) / 2 - bh - 15 * s + i * (bh + 30 * s)
        rrect(L.d, (x, y, x + 480 * s, y + bh), 30 * s, rgba(C["card"], 255 * q), outline=rgba(C[col], 255 * q), width=int(4 * s))
        L.d.text((x + 40 * s, y + 50 * s), lab, font=font("sb", 34 * s), fill=rgba(C["muted"], 255 * q), anchor="lm")
        L.d.text((x + 40 * s, y + 126 * s), val, font=E.fit("black", 100 * s, val, 400 * s), fill=rgba(C[col], 255 * q), anchor="lm")

def sc_stripes(ctx, L, sc, t, dur):
    """Emblema genérico (inventado): tres barras horizontales en un círculo, y una cuarta que aparece."""
    s = ctx.s; yb = caption(ctx, L, sc, t); H = yb - ctx.top - 30 * s; im, d = tile(H, H); u = H * SS / 10; c = 5 * u
    d.ellipse([.2 * u, .2 * u, 9.8 * u, 9.8 * u], fill=rgba(C["blue"])); d.ellipse([.7 * u, .7 * u, 9.3 * u, 9.3 * u], fill=rgba(C["card"]))
    for k in range(4):
        q = 1 if k < 3 else ease((t - sc.get("extra_at", 1.1)) / .5)
        if q > 0: rrect(d, (c - 2.5 * u, (2.35 + k * 1.45) * u, c - 2.5 * u + 5 * u * q, (3.2 + k * 1.45) * u), .4 * u, rgba(C["text"] if k < 3 else C["accent"]))
    paste(L, im, ctx.cx - H / 2, ctx.top, ease(t / .4))

def sc_curve(ctx, L, sc, t, dur):
    """Progreso en ClockBench con la línea del promedio humano."""
    s = ctx.s; d = L.d; pts = sc["points"]; show = sc.get("show", len(pts)); new = sc.get("new", True)
    f = font("xb", 50 * s); draw_rich(d, wrap_tokens(tokens(sc["title"]), f, ctx.maxw), f, ctx.cx, ctx.top, 60 * s, alpha=255 * ease(t / .4))
    x0, x1, y0, y1 = ctx.cx - 620 * s, ctx.cx + 560 * s, ctx.top + 120 * s, ctx.bot - 70 * s
    Y = lambda v: y1 - (y1 - y0) * v / 100; XS = [x0 + 140 * s + (x1 - x0 - 280 * s) * p[3] for p in pts]
    d.line([(x0, y1), (x1, y1)], fill=rgba(C["line"]), width=int(4 * s))
    if sc.get("human"):
        q = ease((t - sc.get("human_at", .2)) / .8); yy = Y(90.7); x = x0
        while x < x0 + (x1 - x0) * q:
            d.line([(x, yy), (min(x + 26 * s, x1), yy)], fill=rgba(C["teal"]), width=int(6 * s)); x += 44 * s
        d.text((x0, yy - 16 * s), "Promedio humano: 90,7 %", font=font("b", 38 * s), fill=rgba(C["teal"], 255 * q), anchor="ls")
    for i in range(show):
        last = i == show - 1 and new; q = ease((t - .3) / .9) if last else 1; col = C["accent"] if i == show - 1 else C["muted"]
        lab, v, disp, _ = pts[i]
        if i:
            ax, ay, bx, by = XS[i - 1], Y(pts[i - 1][1]), XS[i], Y(v)
            d.line([(ax, ay), (ax + (bx - ax) * q, ay + (by - ay) * q)], fill=rgba(C["accent"]), width=int(10 * s))
        if i and q < .95: continue
        r = 20 * s; d.ellipse([XS[i] - r, Y(v) - r, XS[i] + r, Y(v) + r], fill=rgba(C["accent"]), outline=rgba(C["dark"]), width=int(5 * s))
        below = v > 80; d.text((XS[i] + (0 if below else -40 * s), Y(v) + (48 if below else -40) * s), disp, font=font("black", 76 * s), fill=rgba(col), anchor="ma" if below else "ms")
        d.text((XS[i], y1 + 18 * s), lab, font=font("sb", 34 * s), fill=rgba(C["muted"]), anchor="ma")

def sc_cups(ctx, L, sc, t, dur):
    """Tazas de café con y sin vapor."""
    s = ctx.s; yb = caption(ctx, L, sc, t); steam = [1, 0, 1, 0, 0, 1, 0]; n = len(steam); w = ctx.maxw / n; cy = (ctx.top + yb) / 2 + 70 * s; hot = t > sc.get("mark_at", 2.6)
    k_ = 0
    for i, on in enumerate(steam):
        q = ease((t - i * .08) / .4); cx = ctx.cx + (i - (n - 1) / 2) * w; r = w * .3
        if q <= 0: continue
        im, d = tile(w, w * 1.9); c = w * SS / 2; y = w * SS * 1.15; R = r * SS
        col = C["text"]
        d.arc([c + R * .55, y - R * .1, c + R * 1.45, y + R * .9], -100, 100, fill=rgba(col), width=int(R * .2))
        d.rounded_rectangle([c - R, y - R * .35, c + R, y + R * 1.25], radius=int(R * .45), fill=rgba(col)); d.rectangle([c - R, y - R * .35, c + R, y + R * .2], fill=rgba(col))
        d.ellipse([c - R, y - R * .6, c + R, y - R * .1], fill=rgba((214, 220, 238))); d.ellipse([c - R * .84, y - R * .52, c + R * .84, y - R * .18], fill=rgba((96, 58, 38)))
        if on:
            for dx in (-.45, 0, .45):
                pts = [(c + dx * R + math.sin(j * .5 + t * 4 + dx * 5) * R * .12, y - R * .75 - j * R * .11) for j in range(14)]
                d.line(pts, fill=rgba(C["muted"], 200), width=int(R * .1), joint="curve")
        paste(L, im, cx - w / 2, cy - w * 1.15, q)
        if not on:
            k_ += 1; g = ease((t - sc.get("mark_at", 2.6) - k_ * .25) / .3)
            if g > 0:
                L.d.ellipse([cx - 34 * s, cy - w * .95, cx + 34 * s, cy - w * .95 + 68 * s], fill=rgba(C["accent"], 255 * g))
                L.d.text((cx, cy - w * .95 + 34 * s), str(k_), font=font("black", 42 * s), fill=rgba(C["dark"], 255 * g), anchor="mm")

def sc_sixteen(ctx, L, sc, t, dur):
    """4 versiones x 4 intentos. bad: índice del fallo (o None)."""
    s = ctx.s; d = L.d; yb = caption(ctx, L, sc, t, 56); rows = cols = 4; ch = (yb - ctx.top - 70 * s) / 4; cw = 190 * s
    x0 = ctx.cx - 2 * cw + 130 * s; y0 = ctx.top + 46 * s; bad = sc.get("bad")
    for c in range(4): d.text((x0 + (c + .5) * cw, y0 - 26 * s), f"Intento {c + 1}", font=font("sb", 30 * s), fill=rgba(C["muted"], 255 * ease((t - .2) / .4)), anchor="mm")
    for r in range(4):
        d.text((x0 - 30 * s, y0 + (r + .5) * ch), f"Versión {r + 1}", font=font("b", 36 * s), fill=rgba(C["text"], 255 * ease((t - r * .12) / .4)), anchor="rm")
        for c in range(4):
            k = r * 4 + c; q = ease((t - sc.get("t0", .5) - k * sc.get("step", .16)) / .25); x, y = x0 + (c + .5) * cw, y0 + (r + .5) * ch
            rrect(d, (x - cw * .44, y - ch * .42, x + cw * .44, y + ch * .42), 18 * s, rgba(C["card"]), outline=rgba(C["red"] if k == bad and q > .5 else C["line"]), width=int(3 * s))
            if q > 0: E.icon(d, "cross" if k == bad else "check", x, y, ch * .28 * (.5 + .5 * q), "red" if k == bad else "teal", 255 * q)

def sc_crowd(ctx, L, sc, t, dur):
    """666 puntos con 7 destacados."""
    s = ctx.s; yb = caption(ctx, L, sc, t); cols, rows, n = 37, 18, 666; cell = min(ctx.maxw / cols, (yb - ctx.top - 30 * s) / rows)
    x0, y0 = ctx.cx - cols * cell / 2, ctx.top; hl = {47, 130, 214, 333, 402, 519, 610}; g = ease((t - sc.get("hl_at", .6)) / .6)
    for i in range(n):
        r_, c_ = divmod(i, cols); x, y = x0 + (c_ + .5) * cell, y0 + (r_ + .5) * cell; on = i in hl; r = cell * .3 * (1 + (.75 * g if on else 0))
        q = 1 if sc.get("full") else ease((t * 450 - i) / 60)
        if q > 0: L.d.ellipse([x - r, y - r, x + r, y + r], fill=rgba(C["accent"] if on and g > .05 else C["blue"], 255 * q * (1 if on else 1 - .6 * g)))

for _n in ("clock", "clocks", "animal", "stripes", "curve", "cups", "sixteen", "crowd"): setattr(E, "sc_" + _n, globals()["sc_" + _n])

PTS = [("Sept. 2025", 13.3, "13 %", 0.0), ("Informe 2026", 50.6, "50 %", 0.5), ("Dic. 2026", 87.8, "88 %", 1.0)]

SCENES = [
 # ---------- GANCHO ----------
 dict(at=0, type="clock", text="¿Qué hora *es*?", size=84, text_at=0.1, ring="accent"),
 dict(at=1, type="clock", still=True, text="Las *7:22*", size=96, text_at=0.0),
 dict(at=2, type="headline", icon="clock", text="Tardaste *un segundo*", size=130),
 dict(at=3, type="number", value=42, suffix=" / 42", kicker="OLIMPIADA DE MATEMÁTICAS 2026", label="puntaje *perfecto* de una inteligencia artificial"),
 dict(at=4, type="compare", title="Leer relojes de agujas", left=("la mejor IA", "87,8 %", "red"), right=("persona promedio", "90,7 %", "teal"), stagger=2.4),
 dict(at=5, type="compare", left=("matemática de élite", "Genio", "accent"), right=("¿qué hora es?", "Tropieza", "red"), stagger=1.6),
 dict(at=6, type="headline", text="¿Cuándo *confiar* en la IA… y cuándo no?", size=110),
 # ---------- EL GENIO ----------
 dict(at=7, type="chapter", num="01", title="El *genio*"),
 dict(at=8, type="headline", kicker="CADA AÑO", text="Olimpiada Internacional de *Matemática*", size=110),
 dict(at=9, type="stats", title="EL EXAMEN", cards=[("6 problemas", "para toda la prueba", "accent"), ("2 días", "horas por cada problema", "blue")], stagger=1.3),
 dict(at=10, type="number", value=35, suffix=" / 42", kicker="2025 · GOOGLE Y OPENAI", label="primer nivel de *medalla de oro* para una IA"),
 dict(at=11, type="headline", text="5 de *6* problemas", size=150),
 dict(at=12, type="crowd", text="Shanghái 2026: *666* participantes, 117 países", size=60, hl_at=99),
 dict(at=13, type="crowd", full=True, text="Solo *7* humanos con puntaje perfecto", size=60, hl_at=0.2),
 dict(at=14, type="headline", kicker="XIAOHONGSHU Y HUAWEI ANUNCIAN", text="Sus IA también: *42 de 42*", size=120),
 dict(at=15, type="headline", icon="check", icon_col="teal", text="Corregidas por la organización, *según las compañías*", size=88),
 dict(at=16, type="headline", text="Demostraciones que casi *nadie* puede escribir", size=110),
 dict(at=17, type="clock", time=(4, 48), text="¿Y leer la hora? Debería ser un *trámite*", size=62),
 # ---------- EL RELOJ ----------
 dict(at=18, type="chapter", num="02", title="El *reloj*"),
 dict(at=18.45, type="headline", kicker="SEPTIEMBRE DE 2025 · ALEK SAFAR", text="Una prueba llamada *ClockBench*", size=110),
 dict(at=19, type="clocks", text="*180* relojes, 36 diseños", size=62),
 dict(at=20, type="number", value=89.1, dec=1, suffix=" %", color="teal", kicker="5 PERSONAS, SIN ENTRENAMIENTO", label="de acierto, en promedio"),
 dict(at=21, type="headline", icon="robot", text="Turno de *11* modelos de IA", size=120),
 dict(at=22, type="number", value=13.3, dec=1, suffix=" %", color="red", kicker="EL MEJOR MODELO, EN 2025", label="de acierto"),
 dict(at=23, type="bars", title="Relojes bien leídos (2025)", items=[("Personas", 89.1, "teal", "89 %"), ("Mejor IA", 13.3, "red", "13 %")]),
 dict(at=24, type="headline", icon="search", text="¿*Cómo* se equivocaban?", size=130),
 dict(at=25, type="clock", time=(7, 22), still=True, says=[("Error típico de una persona", "3 minutos", "teal")], says_at=[1.6]),
 dict(at=26, type="clock", time=(7, 22), still=True, says=[("Error típico de una persona", "3 minutos", "teal"), ("Mejor IA de entonces", "1 hora", "red")], says_at=[-1, 1.4]),
 dict(at=27, type="number", value=3, prefix="+", suffix=" horas", color="red", label="el error típico de la *peor* IA", size=200),
 dict(at=28, type="headline", kicker="POLITÉCNICA DE MADRID · MILÁN · VALLADOLID", text="¿*Por qué* fallan?", size=130),
 dict(at=29, type="list", title="LEER UN RELOJ", items=["*Encontrar* las agujas", "Ver hacia dónde *apuntan*", "*Combinar* todo eso"], stagger=1.3),
 dict(at=30, type="clock", time=(1, 37), text="Lo más difícil: hacia dónde *apuntan*", size=62),
 dict(at=31, type="clocks", mode="three", times=[(1, 37), (1, 37), (1, 37)], rings=["teal", "accent", "red"], text="Cambia el *diseño*… y empeora", size=64),
 dict(at=32, type="number", value=5000, prefix="+", kicker="MÁS ENTRENAMIENTO", label="imágenes extra… y *mejoraron*"),
 dict(at=33, type="clocks", seed=9, grid=(7, 3), text="Relojes nuevos: *volvieron a caer*", size=64),
 dict(at=34, type="compare", left=("esos relojes", "Memorizar", "red"), right=("a leer la hora", "Aprender", "teal"), stagger=1.6),
 # ---------- 10:10 ----------
 dict(at=35, type="chapter", num="03", title="Siempre las *10:10*"),
 dict(at=36, type="chat", title="Haz la prueba", msgs=[("user", "Dibuja un reloj de agujas"), ("bot", "¡Listo! Mira qué hora marca…")], stagger=1.5),
 dict(at=37, type="clock", time=(10, 10), text="Las *10:10*", size=90, text_at=1.2),
 dict(at=38, type="headline", kicker="OCTUBRE DE 2026", text="*52* modelos que generan imágenes", size=115),
 dict(at=39, type="clocks", mode="three", text="Escenas con *tres relojes*", size=64, times=[(10, 10)] * 3),
 dict(at=40, type="clocks", mode="ten", pct=.67, grid=(10, 4), text="Sin pedir hora: *67 %* con todo a las 10:10", size=60),
 dict(at=41, type="clocks", mode="three", times=[(3, 40), (10, 10), (10, 10)], rings=["teal", "red", "red"], text="Pidiendo la hora: bien solo *1 de cada 3* imágenes", size=58, text_at=2.8),
 dict(at=42, type="headline", icon="clock", text="¿*Por qué* las 10:10?", size=130),
 dict(at=43, type="headline", icon="money", text="Muchísimas fotos de relojes son *publicidad*", size=105),
 dict(at=44, type="clock", time=(10, 10), still=True, text="Abiertas, como una *sonrisa*", size=70),
 dict(at=45, type="clocks", mode="ten", pct=1, grid=(10, 4), text="Para ella, un reloj *es eso*", size=66, text_at=3.0),
 dict(at=46, type="quote", text="No dibuja la hora que le pides: dibuja el reloj que *recuerda*.", author="Pulso IA", size=70),
 # ---------- VE LO QUE ESPERA VER ----------
 dict(at=47, type="chapter", num="04", title="Ve lo que *espera* ver"),
 dict(at=48, type="headline", kicker="COREA DEL SUR · EE. UU. · CANADÁ", text="Un experimento *con trampa*", size=120),
 dict(at=49, type="headline", icon="search", text="Imágenes famosas, *un solo detalle* cambiado", size=105),
 dict(at=50, type="animal", kind="dog", text="¿Cuántas *patas* ves?", size=66, extra_at=1.1),
 dict(at=51, type="animal", kind="bird", text="¿Y *aquí*?", size=66, extra_at=0.4),
 dict(at=52, type="stripes", text="Tres franjas… *más una*", size=66, extra_at=1.4),
 dict(at=53, type="number", value=100, suffix=" %", color="teal", kicker="IMÁGENES ORIGINALES", label="de aciertos al contar"),
 dict(at=54, type="number", value=17, suffix=" %", color="red", kicker="IMÁGENES MODIFICADAS", label="de aciertos, en promedio"),
 dict(at=55, type="animal", kind="dog", extra_at=-1, text="Aciertos con 5 patas: apenas *2,5 %*", size=64, text_at=1.6),
 dict(at=56, type="animal", kind="dog", extra_at=-1, says=[("La IA responde", "4 patas", "red"), ("Hay", "5 patas", "accent")], says_at=[0.8, 2.4]),
 dict(at=57, type="compare", left=("lo que no hacía", "Contar", "muted"), right=("lo que hacía", "Recordar", "red"), stagger=1.0),
 dict(at=58, type="chat", title="¿Y si le pido que revise?", msgs=[("user", "Mira otra vez, con cuidado")], stagger=0.6),
 dict(at=60, type="number", value=2, prefix="+", suffix=" puntos", color="red", kicker="PEDIRLE QUE VUELVA A MIRAR", label="de mejora, en promedio", size=200),
 dict(at=61, type="headline", icon="warning", text="Eran modelos de *2025*: los de hoy ven mejor", size=100),
 dict(at=62, type="compare", title="Cuando chocan, muchas veces gana…", left=("lo que tiene delante", "Lo que ve", "muted"), right=("lo que recuerda", "Lo que sabe", "accent"), stagger=2.2),
 # ---------- LA PARADOJA ----------
 dict(at=63, type="chapter", num="05", title="¿Por qué lo fácil es *difícil*?"),
 dict(at=64, type="headline", kicker="1988 · HANS MORAVEC", text="Suena a *profecía*", size=140),
 dict(at=65, type="compare", title="Para una computadora", left=("jugar a las damas como un adulto", "Fácil", "teal"), right=("percibir y moverse como un bebé de 1 año", "Dificilísimo", "red"), stagger=4.6),
 dict(at=66, type="headline", text="La *paradoja* de Moravec", size=130),
 dict(at=67, type="stats", title="SU EXPLICACIÓN", cards=[("Ver y moverse", "millones de años de evolución", "teal"), ("Pensar en abstracto", "un truco muy reciente", "accent")], reveal=[67, 68]),
 dict(at=69, type="headline", icon="warning", text="No todos *la compran*", size=130),
 dict(at=70, type="headline", kicker="ENERO DE 2026 · ARVIND NARAYANAN, PRINCETON", text="Una crítica *durísima*", size=130),
 dict(at=71, type="list", title="LA CRÍTICA", items=["Nunca se *puso a prueba* en serio", "No sirve para *predecir*"], stagger=2.4, size=56),
 dict(at=72, type="clock", time=(11, 55), text="El reloj le da algo de *razón*", size=66),
 # ---------- DE 13 A 88 ----------
 dict(at=74, type="chapter", num="06", title="De *13* a *88*"),
 dict(at=74.35, type="curve", title="La mejor IA en *ClockBench*", points=PTS, show=1),
 dict(at=75, type="curve", title="La mejor IA en *ClockBench*", points=PTS, show=2),
 dict(at=76, type="curve", title="La mejor IA en *ClockBench*", points=PTS, show=3),
 dict(at=77, type="curve", title="La mejor IA en *ClockBench*", points=PTS, show=3, new=False, human=True),
 dict(at=78, type="number", value=3, prefix="a ", suffix=" puntos", color="accent", kicker="EN 15 MESES", label="del promedio humano", size=200),
 dict(at=79, type="headline", text="No era un muro: era una *cuesta*", size=120),
 dict(at=80, type="headline", text="¿Problema *resuelto*?", size=140),
 dict(at=82, type="headline", kicker="24 DE NOVIEMBRE · GOOGLE", text="El *primer* examen de la humanidad", size=115),
 dict(at=83, type="compare", left=("preguntas para expertos", "Último examen", "muted"), right=("preguntas sencillas", "Primer examen", "accent"), stagger=1.6),
 dict(at=84, type="cups", text="¿Cuántas tazas *no echan vapor*?", size=64, text_at=3.4, mark_at=4.6),
 dict(at=85, type="number", value=98, prefix="96 – ", suffix=" %", color="teal", kicker="LOS 5 MEJORES MODELOS", label="de aciertos"),
 dict(at=87, type="sixteen", text="4 versiones × 4 intentos", t0=2.2, step=.2),
 dict(at=88, type="sixteen", text="Un solo error… y *no cuenta*", t0=0.0, step=.05, bad=10, text_at=1.2),
 dict(at=89, type="compare", title="Promedio de los 5 mejores modelos", left=("acierto en cada intento", "96–98 %", "teal"), right=("las 16 bien", "85,8 %", "red"), stagger=1.4),
 dict(at=90, type="number", value=73, suffix=" %", color="red", kicker="¿DÓNDE FALLA?", label="de las respuestas incorrectas: *mirar*"),
 dict(at=92, type="list", title="TROPIEZOS", items=["*Posiciones*", "*Direcciones*", "Y otra vez: *contar*"], stagger=0.8, size=60),
 # ---------- QUÉ HACER ----------
 dict(at=93, type="chapter", num="07", title="Qué hacer con *esto*"),
 dict(at=94, type="headline", text="*3* cosas concretas", size=150),
 dict(at=95, type="headline", kicker="CONSEJO 1", text="No la midas por su *mejor truco*", size=120),
 dict(at=96, type="headline", text="Su inteligencia *no tiene la forma* de la tuya", size=110),
 dict(at=97, type="compare", left=("más cuidado", "Mirar", "red"), right=("mejor terreno", "Leer texto", "teal"), title="2 · No es lo mismo", stagger=1.4),
 dict(at=98, type="list", title="VERIFICA TÚ EL NÚMERO", items=["La foto de un *medidor*", "Un *gráfico*", "Un *estante* para contar"], stagger=0.9, size=56),
 dict(at=99, type="animal", kind="dog", extra_at=-1, text="Recorta y quita el *fondo*: casi el doble de aciertos", size=56, text_at=2.6),
 dict(at=100, type="compare", title="3 · Tampoco es lo mismo", left=("una vez", "Correcta", "blue"), right=("siempre", "Confiable", "accent"), stagger=2.0),
 dict(at=101, type="headline", icon="chat", text="Pregunta *más de una vez* y compara", size=115),
 # ---------- CIERRE ----------
 dict(at=102, type="chapter", num="08", title="En *resumen*"),
 dict(at=103, type="list", title="LO QUE VIMOS", size=50, items=["Matemática de *medalla de oro*", "Relojes: de *13 a 88 %* en 15 meses", "Y aún *tropieza* donde no lo esperas"], reveal=[103, 104, 105]),
 dict(at=106, type="headline", text="Ni tonta ni genio: *otra cosa*", size=120),
 dict(at=107, type="headline", icon="search", text="Conoce sus *puntos ciegos*", size=125),
 dict(at=108, type="end", text="¿Qué hora te dijo *con tu reloj*?", button="COMENTA", btn_at=3.0),
 dict(at=109, type="end", text="Suscríbete a *Pulso IA*: la IA que importa, con datos y sin humo", button="SUSCRÍBETE"),
 dict(at=110, type="clock", time=(7, 22), text="Nos vemos en el *próximo*", size=66),
]

SHORTS = [dict(name="short1_reloj", title="¿Qué hora es?", sents=[0, 1, 2])]
