# Pulso IA · 5 locuras reales de la IA (lo más viral/loco, 31 dic. 2026). "at" = índice de frase.
# Fuentes: The Guardian (28 dic.) vía Digital Trends y Archyde; Almanaque / Quinta Fuerza (dic. 2026) y Maldita.es (ago. 2020);
# CTV News (24 dic.), Let's Data Science (28 dic.), The Cool Down (29 dic.); Seoul Economic Daily y The Decoder (30 dic.);
# The Wall Street Journal (30 dic.) vía Startup Fortune y GM Authority (31 dic.).
import math
import engine as E
from engine import C, rgba, ease, clamp, font, fit, tokens, wrap_tokens, draw_rich, rrect, icon

CHAPTERS = ["INTRO", "N.º 5 · LAS TORTAS IMPOSIBLES", "N.º 4 · EL MONSTRUO QUE NUNCA EXPLOTÓ", "N.º 3 · LOS SEMÁFOROS Y LA NAVIDAD",
            "N.º 2 · PERMISO PARA COLGAR", "N.º 1 · EL NEGOCIADOR QUE NO EXISTE", "CIERRE"]

def caption(ctx, L, sc, t, size=60, key="text"):
    if not sc.get(key): return ctx.bot
    s = ctx.s; f = font("black", sc.get("size", size) * s); ln = wrap_tokens(tokens(sc[key]), f, ctx.maxw)
    h = len(ln) * f.size * 1.15; y = ctx.bot - h
    draw_rich(L.d, ln, f, ctx.cx, y, f.size * 1.15, alpha=255 * ease((t - sc.get("text_at", 0.3)) / 0.5))
    return y

def top_title(ctx, L, sc, t):
    if not sc.get("top"): return ctx.top
    s = ctx.s; f = font("xb", 56 * s); ln = wrap_tokens(tokens(sc["top"]), f, ctx.maxw)
    draw_rich(L.d, ln, f, ctx.cx, ctx.top, 66 * s, alpha=255 * ease(t / 0.4))
    return ctx.top + len(ln) * 66 * s + 30 * s

def stamp(L, cx, cy, txt, q, s, col="red", rot=-8):
    if q <= 0: return
    f = font("black", 64 * s); w = f.getlength(txt) + 64 * s; h = 110 * s; sc_ = 1.6 - 0.6 * q
    tmp = E.Image.new("RGBA", (int(w + 20), int(h + 20)), (0, 0, 0, 0)); td = E.ImageDraw.Draw(tmp)
    rrect(td, (10, 10, 10 + w, 10 + h), 24, rgba(C[col]), outline=rgba(C["text"]), width=int(5 * s))
    td.text((10 + w / 2, 10 + h / 2), txt, font=f, fill=rgba(C["text"] if col != "accent" else C["dark"]), anchor="mm")
    tmp = tmp.rotate(rot, E.Image.BICUBIC, expand=True)
    tmp = tmp.resize((max(1, int(tmp.width * sc_)), max(1, int(tmp.height * sc_))), E.Image.BICUBIC)
    L.im.alpha_composite(E.apply_alpha(tmp, q), (int(cx - tmp.width / 2), int(cy - tmp.height / 2)))

# ---------- tortas ----------
CAKE_COLS = [(255, 182, 206), (255, 236, 179), (186, 230, 255), (205, 190, 255)]
def cake(d, cx, base_y, s, tiers, flt, t, a=255, scale=1.0, glow=False):
    w0 = 520 * s * scale; th = 104 * s * scale
    d.ellipse([cx - w0 * 0.62, base_y - 24 * s * scale, cx + w0 * 0.62, base_y + 24 * s * scale], fill=rgba(C["card2"], a))
    y = base_y
    for i in range(tiers):
        w = w0 * (1 - i * 0.2); gap = flt * (26 + i * 16) * s * scale
        wob = flt * 10 * s * math.sin(t * 2.2 + i * 1.7)
        y -= th + gap; x0 = cx - w / 2 + wob
        col = CAKE_COLS[i % len(CAKE_COLS)]
        if glow and flt > 0:
            d.rounded_rectangle([x0 - 14 * s, y - 14 * s, x0 + w + 14 * s, y + th + 14 * s], radius=int(30 * s), fill=rgba(C["accent"], 40 * flt * a / 255))
        rrect(d, (x0, y, x0 + w, y + th), 22 * s * scale, rgba(col, a))
        rrect(d, (x0, y, x0 + w, y + th * 0.28), 18 * s * scale, rgba((255, 255, 255), a))
        n = max(3, int(w / (46 * s * scale)))
        for k in range(n):
            dx = x0 + (k + 0.5) * w / n; dl = th * (0.2 + 0.18 * ((k * 37) % 5) / 4)
            d.ellipse([dx - 14 * s * scale, y + th * 0.12, dx + 14 * s * scale, y + th * 0.12 + dl + 14 * s * scale], fill=rgba((255, 255, 255), a))
    d.polygon([(cx - 22 * s * scale, y), (cx + 22 * s * scale, y), (cx, y - 70 * s * scale)], fill=rgba(C["red"], a))
    if glow and flt > 0:
        for k in range(10):
            ang = k * 0.63 + t * 0.6; rr = (w0 * 0.55 + 30 * s * math.sin(t * 3 + k)) * scale
            px, py = cx + math.cos(ang) * rr, base_y - th * tiers * 0.8 + math.sin(ang) * rr * 0.6
            sz = (6 + 5 * math.sin(t * 5 + k)) * s
            d.polygon([(px, py - sz * 2), (px + sz * 0.6, py), (px, py + sz * 2), (px - sz * 0.6, py)], fill=rgba(C["accent"], 220 * flt * a / 255))
            d.polygon([(px - sz * 2, py), (px, py + sz * 0.6), (px + sz * 2, py), (px, py - sz * 0.6)], fill=rgba(C["accent"], 220 * flt * a / 255))

def sc_cake(ctx, L, sc, t, dur):
    """Torta: mode 'ai' (pisos flotando, brillo) o 'real'; 'both' = comparación lado a lado."""
    s = ctx.s; d = L.d; y0 = top_title(ctx, L, sc, t); yb = caption(ctx, L, sc, t) - 50 * s
    mode = sc.get("mode", "ai"); q = ease(t / 0.5)
    if mode == "both":
        for i, (lab, col) in enumerate((("IMAGEN DE IA", "accent"), ("TORTA REAL", "teal"))):
            cx = ctx.cx + (-1 if i == 0 else 1) * ctx.maxw * 0.25; qq = ease((t - i * 0.6) / 0.5)
            if qq <= 0: continue
            flt = ease((t - 0.4) / 1.2) if i == 0 else 0
            cake(d, cx, yb - 20 * s, s, 4 if i == 0 else 3, flt, t, 255 * qq, 0.62, glow=(i == 0))
            E.pill(d, cx, y0, lab, s, col)
        return
    flt = ease((t - sc.get("float_at", 0.6)) / 1.4) if mode == "ai" else 0
    cake(d, ctx.cx, yb - 20 * s, s, sc.get("tiers", 4 if mode == "ai" else 3), flt, t, 255 * q, sc.get("scale", 0.72), glow=(mode == "ai"))
    if sc.get("stamp"):
        txt, at = sc["stamp"]; stamp(L, ctx.cx + ctx.maxw * 0.3, ctx.mid - 40 * s, txt, ease((t - at) / 0.35), s)
    if sc.get("tag"):
        txt, at = sc["tag"]; qq = ease((t - at) / 0.4)
        if qq > 0:
            x = ctx.cx - ctx.maxw * 0.46; y = ctx.mid - 60 * s + (1 - qq) * 30 * s; f = font("black", 80 * s); w = f.getlength(txt) + 80 * s
            rrect(d, (x, y, x + w, y + 130 * s), 30 * s, rgba(C["accent"], 255 * qq))
            d.ellipse([x + 20 * s, y + 52 * s, x + 46 * s, y + 78 * s], fill=rgba(C["dark"], 255 * qq))
            d.text((x + w / 2 + 16 * s, y + 65 * s), txt, font=f, fill=rgba(C["dark"], 255 * qq), anchor="mm")

# ---------- fuegos artificiales ----------
BURSTS = [(0.22, 0.30, 0.0, "accent"), (0.72, 0.24, 0.5, "red"), (0.48, 0.18, 1.0, "teal"), (0.35, 0.42, 1.5, "blue"), (0.82, 0.45, 1.9, "accent"), (0.12, 0.5, 2.3, "teal")]
def fireworks(d, x0, y0, w, h, t, s, a=255, monster=False):
    for bx, by, t0, col in BURSTS:
        if t < t0: continue
        tt = (t - t0) % 2.8
        cx, cy = x0 + bx * w, y0 + by * h; R = min(w, h) * 0.2
        r = R * ease(tt / 1.1); fade = clamp(1 - (tt - 1.0) / 1.2)
        for k in range(22):
            ang = k * 2 * math.pi / 22; px, py = cx + math.cos(ang) * r, cy + math.sin(ang) * r + tt * tt * 6 * s
            rr = 5 * s
            d.ellipse([px - rr, py - rr, px + rr, py + rr], fill=rgba(C[col], a * fade))
            d.line([(cx + math.cos(ang) * r * 0.6, cy + math.sin(ang) * r * 0.6 + tt * tt * 4 * s), (px, py)], fill=rgba(C[col], a * fade * 0.5), width=max(1, int(2 * s)))
    if monster:
        # silueta genérica de criatura hecha de chispas (inventada, no es ningún personaje)
        mx, my = x0 + w * 0.5, y0 + h * 0.6; S = min(w, h) / 210
        pts = [(-40, 60), (-36, 30), (-30, 0), (-34, -40), (-20, -70), (0, -82), (20, -74), (30, -55), (26, -30), (40, -10), (46, 30), (40, 60), (60, 70), (80, 66), (-60, -10), (-50, -30)]
        for k, (px, py) in enumerate(pts):
            tw = 0.55 + 0.45 * math.sin(t * 6 + k)
            qx, qy = mx + px * S, my + py * S; rr = 7 * s
            d.ellipse([qx - rr, qy - rr, qx + rr, qy + rr], fill=rgba(C["teal"], a * tw))
            d.ellipse([qx - rr * 2.4, qy - rr * 2.4, qx + rr * 2.4, qy + rr * 2.4], fill=rgba(C["teal"], a * tw * 0.18))
    bys = [0.55, 0.4, 0.62, 0.3, 0.5, 0.7, 0.45, 0.58, 0.35, 0.66]
    bw = w / len(bys)
    for i, f_ in enumerate(bys):
        bh = h * 0.28 * f_
        d.rectangle([x0 + i * bw, y0 + h - bh, x0 + (i + 1) * bw - 4 * s, y0 + h], fill=rgba((12, 16, 34), a))
        for wy in range(int(y0 + h - bh + 14 * s), int(y0 + h - 10 * s), max(1, int(26 * s))):
            for wx in range(int(x0 + i * bw + 12 * s), int(x0 + (i + 1) * bw - 18 * s), max(1, int(26 * s))):
                if (wx * 7 + wy * 3) % 5 < 2: d.rectangle([wx, wy, wx + 9 * s, wy + 12 * s], fill=rgba(C["accent"], a * 0.55))

def sc_fireworks(ctx, L, sc, t, dur):
    """Fuegos artificiales sobre una ciudad. phone=True: dentro de un video vertical; label/fake: etiqueta y sello."""
    s = ctx.s; d = L.d; y0 = top_title(ctx, L, sc, t); yb = caption(ctx, L, sc, t) - 30 * s
    q = ease(t / 0.4)
    if sc.get("phone"):
        ph = yb - y0; pw = ph * 0.56; px = ctx.cx - pw / 2
        tmp = E.Image.new("RGBA", (int(pw), int(ph)), (6, 8, 22, 255)); td = E.ImageDraw.Draw(tmp)
        fireworks(td, 0, 0, pw, ph * 0.92, t, s * 0.7, 255, monster=sc.get("monster", True))
        for k in range(3):
            td.ellipse([pw - 46 * s, ph * 0.55 + k * 54 * s, pw - 18 * s, ph * 0.55 + k * 54 * s + 28 * s], fill=(255, 255, 255, 45))
        td.rectangle([0, ph - 8 * s, pw * ((t / 6.0) % 1), ph], fill=rgba(C["text"]))
        if sc.get("label"):
            txt, at = sc["label"]; qq = ease((t - at) / 0.4)
            if qq > 0:
                f = font("b", 30 * s); w = f.getlength(txt) + 40 * s
                rrect(td, (20 * s, ph - 110 * s, 20 * s + w, ph - 56 * s), 14 * s, (0, 0, 0, int(200 * qq)))
                td.text((40 * s, ph - 83 * s), txt, font=f, fill=rgba(C["accent"], 255 * qq), anchor="lm")
        mask = E.Image.new("L", tmp.size, 0); E.ImageDraw.Draw(mask).rounded_rectangle([0, 0, tmp.width - 1, tmp.height - 1], radius=int(40 * s), fill=255)
        tmp.putalpha(E.Image.eval(mask, lambda v: int(v * q)))
        L.im.alpha_composite(tmp, (int(px), int(y0)))
        d.rounded_rectangle([int(px - 8 * s), int(y0 - 8 * s), int(px + pw + 8 * s), int(y0 + ph + 8 * s)], radius=int(46 * s), outline=rgba(C["line"], 255 * q), width=int(6 * s))
        if sc.get("side"):
            for i, (val, lab, col) in enumerate(sc["side"]):
                qq = ease((t - 0.6 - i * sc.get("stagger", 1.2)) / 0.4)
                if qq <= 0: continue
                cw = ctx.maxw / 2 - pw / 2 - 60 * s
                x = (ctx.cx - ctx.maxw / 2) if i % 2 == 0 else (px + pw + 60 * s)
                y = y0 + ph * 0.5 - 100 * s + (1 - qq) * 30 * s
                rrect(d, (x, y, x + cw, y + 200 * s), 30 * s, rgba(C["card"], 255 * qq), outline=rgba(C[col], 255 * qq), width=int(3 * s))
                d.text((x + cw / 2, y + 80 * s), val, font=fit("black", 70 * s, val, cw - 40 * s), fill=rgba(C[col], 255 * qq), anchor="mm")
                d.text((x + cw / 2, y + 150 * s), lab, font=fit("sb", 34 * s, lab, cw - 40 * s), fill=rgba(C["muted"], 255 * qq), anchor="mm")
    else:
        fireworks(d, ctx.cx - ctx.maxw / 2, y0, ctx.maxw, yb - y0, t, s, 255 * q, monster=sc.get("monster", False))
    if sc.get("fake"):
        txt, at = sc["fake"]; stamp(L, ctx.cx + (ctx.maxw * 0.32 if sc.get("phone") else 0), ctx.mid, txt, ease((t - at) / 0.35), s)

# ---------- semáforos ----------
CAR_COLS = ["blue", "red", "teal", "accent", "muted"]
def sc_traffic(ctx, L, sc, t, dur):
    """Calle con semáforo con IA. jam=True: fila que crece y se traba; clock=(min_ini, min_fin) contador."""
    s = ctx.s; d = L.d; y0 = top_title(ctx, L, sc, t); yb = caption(ctx, L, sc, t) - 40 * s
    q = ease(t / 0.4); ry = y0 + (yb - y0) * 0.66; rh = 170 * s
    xl, xr = ctx.cx - ctx.maxw / 2, ctx.cx + ctx.maxw / 2; xi = ctx.cx + ctx.maxw * 0.3
    d.rectangle([xl, ry - rh / 2, xr, ry + rh / 2], fill=rgba((30, 34, 52), 255 * q))
    d.rectangle([xi - rh / 2, y0 + 20 * s, xi + rh / 2, yb], fill=rgba((30, 34, 52), 255 * q))
    for x in range(int(xl), int(xi - rh / 2 - 60 * s), int(80 * s)):
        d.rectangle([x, ry - 4 * s, x + 44 * s, ry + 4 * s], fill=rgba(C["muted"], 160 * q))
    for k in range(7):
        d.rectangle([xi - rh / 2 - 46 * s, ry - rh / 2 + 8 * s + k * 23 * s, xi - rh / 2 - 12 * s, ry - rh / 2 + 20 * s + k * 23 * s], fill=rgba(C["text"], 120 * q))
    jam = sc.get("jam", False)
    lx, ly = xi + rh / 2 + 40 * s, ry - rh / 2 - 300 * s
    d.rectangle([lx + 34 * s, ly + 230 * s, lx + 46 * s, ry - rh / 2], fill=rgba(C["line"], 255 * q))
    rrect(d, (lx, ly, lx + 80 * s, ly + 230 * s), 20 * s, rgba(C["dark"], 255 * q), outline=rgba(C["line"], 255 * q), width=int(3 * s))
    state = "red" if (jam or (t % 4.0) >= 2.0) else "teal"
    for k, colk in enumerate(("red", "accent", "teal")):
        on = colk == state
        d.ellipse([lx + 12 * s, ly + 12 * s + k * 70 * s, lx + 68 * s, ly + 68 * s + k * 70 * s], fill=rgba(C[colk], (255 if on else 50) * q))
    rrect(d, (lx - 6 * s, ly - 60 * s, lx + 86 * s, ly - 10 * s), 14 * s, rgba(C["accent"], 255 * q))
    d.text((lx + 40 * s, ly - 35 * s), "IA", font=font("black", 34 * s), fill=rgba(C["dark"], 255 * q), anchor="mm")
    cw, chh, gap = 130 * s, 62 * s, 24 * s
    stop_x = xi - rh / 2 - 60 * s
    if jam:
        n = min(int(sc.get("max", 14)), int(2 + t * sc.get("rate", 2.5)))
        for k in range(n):
            lane = k % 2; kk = k // 2
            xx = stop_x - cw - kk * (cw + gap) - lane * cw * 0.35
            if xx < xl - cw * 0.5: continue
            yy = ry - chh - 12 * s if lane == 0 else ry + 12 * s
            rrect(d, (xx, yy, xx + cw, yy + chh), 18 * s, rgba(C[CAR_COLS[k % 5]], 255 * q))
            rrect(d, (xx + cw * 0.28, yy + 10 * s, xx + cw * 0.72, yy + chh - 10 * s), 10 * s, rgba(C["dark"], 160 * q))
        if int(t * 2.5) % 3 == 0:
            for k in range(3):
                bx = stop_x - 3.5 * (cw + gap)
                d.arc([bx - 60 * s - k * 30 * s, ry - rh / 2 - 150 * s - k * 30 * s, bx + 60 * s + k * 30 * s, ry - rh / 2 - 30 * s + k * 30 * s], 200, 340, fill=rgba(C["red"], 200), width=int(5 * s))
    else:
        for k in range(6):
            span = xr - xl + cw
            x = xl + ((t * 300 * s + k * span / 6) % span) - cw
            yy = ry - chh - 12 * s if k % 2 == 0 else ry + 12 * s
            rrect(d, (x, yy, x + cw, yy + chh), 18 * s, rgba(C[CAR_COLS[k % 5]], 255 * q))
    if sc.get("clock"):
        a_, b_ = sc["clock"]; m = a_ + (b_ - a_) * ease((t - 0.4) / max(0.5, dur * 0.7))
        x = xl + 20 * s; y = y0 + 10 * s
        icon(d, "clock", x + 50 * s, y + 55 * s, 48 * s, "red" if jam else "teal", 255 * q)
        txt = f"{int(m)} min" if m < 59.5 else ("1 h" if m < 61 else f"{m / 60:.1f} h".replace(".", ",").replace(",0 h", " h"))
        d.text((x + 120 * s, y + 55 * s), txt, font=font("black", 84 * s), fill=rgba(C["text"], 255 * q), anchor="lm")

# ---------- llamada ----------
def sc_phone(ctx, L, sc, t, dur):
    """Teléfono: llamada entrante de un agente de IA; hang_at: se corta. side: lista a la derecha."""
    s = ctx.s; d = L.d; y0 = top_title(ctx, L, sc, t); yb = caption(ctx, L, sc, t) - 30 * s
    ph = yb - y0; pw = ph * 0.62; px = (ctx.cx - pw / 2) if not sc.get("side") else (ctx.cx - ctx.maxw / 2 + 40 * s)
    q = ease(t / 0.4); oy = (1 - q) * 40 * s
    rrect(d, (px, y0 + oy, px + pw, y0 + ph + oy), 56 * s, rgba(C["card"], 255 * q), outline=rgba(C["line"], 255 * q), width=int(6 * s))
    hang = ease((t - sc["hang_at"]) / 0.4) if sc.get("hang_at") is not None else 0
    cx = px + pw / 2
    d.text((cx, y0 + 80 * s + oy), sc.get("status", "Llamada entrante") if hang < 0.5 else "Llamada finalizada",
           font=font("sb", 34 * s), fill=rgba(C["red"] if hang >= 0.5 else C["muted"], 255 * q), anchor="mm")
    rr = pw * 0.2; cy = y0 + ph * 0.34 + oy
    if hang < 0.5:
        for k in range(3):
            ph_ = (t * 0.8 + k / 3) % 1; pr = rr * (1.1 + ph_ * 0.7)
            d.ellipse([cx - pr, cy - pr, cx + pr, cy + pr], outline=rgba(C["accent"], 160 * (1 - ph_) * q), width=int(4 * s))
    d.ellipse([cx - rr, cy - rr, cx + rr, cy + rr], fill=rgba(C["card2"], 255 * q))
    icon(d, "robot", cx, cy + rr * 0.1, rr * 0.55, "accent", 255 * q * (1 - 0.5 * hang))
    cal = sc.get("caller", "Agente de IA")
    d.text((cx, cy + rr + 60 * s), cal, font=fit("black", 52 * s, cal, pw - 40 * s), fill=rgba(C["text"], 255 * q), anchor="mm")
    if sc.get("count"):
        d.text((cx, cy + rr + 120 * s), sc["count"], font=fit("sb", 32 * s, sc["count"], pw - 40 * s), fill=rgba(C["accent"], 255 * q), anchor="mm")
    by = y0 + ph * 0.84 + oy; br = pw * 0.11
    pulse = 1 + 0.08 * math.sin(t * 8) * (1 - hang)
    d.ellipse([cx - br * pulse, by - br * pulse, cx + br * pulse, by + br * pulse], fill=rgba(C["red"], 255 * q))
    d.line([(cx - br * 0.45, by + br * 0.1), (cx + br * 0.45, by + br * 0.1)], fill=rgba(C["text"], 255 * q), width=int(br * 0.28))
    if 0 < hang < 1:
        d.ellipse([cx - br * (1 + hang), by - br * (1 + hang), cx + br * (1 + hang), by + br * (1 + hang)], outline=rgba(C["red"], 200 * (1 - hang)), width=int(6 * s))
    if sc.get("side"):
        x0 = px + pw + 90 * s; fi = font("b", sc.get("side_size", 50) * s); y = y0 + 30 * s
        if sc.get("side_title"):
            E.pill(d, x0, y, sc["side_title"], s, "accent", align="left"); y += 100 * s
        dl = sc.get("_delays")
        for i, it in enumerate(sc["side"]):
            at = dl[i] if dl else 0.6 + i * 1.2; qq = ease((t - at) / 0.4)
            ln = wrap_tokens(tokens(it), fi, ctx.cx + ctx.maxw / 2 - x0 - 90 * s)
            if qq > 0:
                d.ellipse([x0, y + 4 * s, x0 + 60 * s, y + 64 * s], fill=rgba(C[sc.get("side_col", "red")], 255 * qq))
                d.text((x0 + 30 * s, y + 34 * s), sc.get("side_mark", "!"), font=font("black", 36 * s), fill=rgba(C["dark"], 255 * qq), anchor="mm")
                draw_rich(d, ln, fi, x0 + 90 * s, y + 6 * s, fi.size * 1.2, align="left", alpha=255 * qq)
            y += len(ln) * fi.size * 1.2 + 36 * s

# ---------- correos ----------
def sc_inbox(ctx, L, sc, t, dur):
    """Bandeja de correos enviados por el agente. rows: (para, asunto, estado, color)."""
    s = ctx.s; d = L.d; yb = caption(ctx, L, sc, t) - 40 * s
    w = ctx.maxw * 0.9; x0 = ctx.cx - w / 2; y0 = ctx.top + 10 * s; h = yb - y0
    q = ease(t / 0.4)
    rrect(d, (x0, y0, x0 + w, y0 + h), 32 * s, rgba(C["card"], 245 * q), outline=rgba(C["line"], 255 * q), width=int(3 * s))
    d.ellipse([x0 + 30 * s, y0 + 26 * s, x0 + 100 * s, y0 + 96 * s], fill=rgba(C["accent"], 255 * q))
    d.text((x0 + 65 * s, y0 + 61 * s), sc.get("ini", "MK"), font=font("black", 32 * s), fill=rgba(C["dark"], 255 * q), anchor="mm")
    d.text((x0 + 124 * s, y0 + 46 * s), sc.get("who", "Marcus Kelley"), font=font("xb", 40 * s), fill=rgba(C["text"], 255 * q), anchor="lm")
    d.text((x0 + 124 * s, y0 + 82 * s), sc.get("who_sub", "Enviados"), font=font("m", 28 * s), fill=rgba(C["muted"], 255 * q), anchor="lm")
    if sc.get("agent_at") is not None:
        qq = ease((t - sc["agent_at"]) / 0.4)
        if qq > 0:
            f = font("black", 30 * s); txt = "AGENTE DE IA"; tw = f.getlength(txt) + 80 * s
            xx = x0 + w - tw - 30 * s
            rrect(d, (xx, y0 + 34 * s, xx + tw, y0 + 88 * s), 27 * s, rgba(C["red"], 255 * qq))
            icon(d, "robot", xx + 34 * s, y0 + 64 * s, 15 * s, "text", 255 * qq)
            d.text((xx + 60 * s, y0 + 61 * s), txt, font=f, fill=rgba(C["text"], 255 * qq), anchor="lm")
    rows = sc["rows"]; rh = min(110 * s, (h - 150 * s) / len(rows)); y = y0 + 130 * s
    st = sc.get("stagger", 0.5); dl = sc.get("_delays")
    for i, (to, subj, stt, col) in enumerate(rows):
        at = dl[i] if dl else 0.4 + i * st; qq = ease((t - at) / 0.35)
        if qq <= 0: continue
        yy = y + i * rh + (1 - qq) * 20 * s
        d.line([(x0 + 30 * s, yy), (x0 + w - 30 * s, yy)], fill=rgba(C["line"], 200 * qq), width=int(2 * s))
        d.text((x0 + 40 * s, yy + rh / 2), to, font=font("b", 36 * s), fill=rgba(C["text"], 255 * qq), anchor="lm")
        d.text((x0 + w * 0.36, yy + rh / 2), subj, font=fit("m", 34 * s, subj, w * 0.42), fill=rgba(C["muted"], 255 * qq), anchor="lm")
        if stt:
            f = font("b", 28 * s); tw = f.getlength(stt) + 36 * s; xx = x0 + w - 40 * s - tw
            rrect(d, (xx, yy + rh / 2 - 24 * s, xx + tw, yy + rh / 2 + 24 * s), 24 * s, rgba(C[col], 255 * qq))
            d.text((xx + tw / 2, yy + rh / 2), stt, font=f, fill=rgba(C["dark"], 255 * qq), anchor="mm")

for _n in ("cake", "fireworks", "traffic", "phone", "inbox"): setattr(E, "sc_" + _n, globals()["sc_" + _n])

DEALERS = [(f"Concesionaria {i}", "Precio final, todo incluido", "ENVIADO", "muted") for i in range(1, 6)]

SCENES = [
 # ---------- GANCHO ----------
 dict(at=0, type="headline", kicker="DETROIT · DICIEMBRE 2026", text="Quería un *auto nuevo*", size=150),
 dict(at=1, type="headline", icon="human", icon_col="blue", text="Pero no fue él quien *negoció*", size=120),
 dict(at=2, type="inbox", rows=DEALERS, stagger=0.45, text="Les escribió *Marcus Kelley*", size=60),
 dict(at=3, type="number", value=1000, prefix="−$", color="teal", kicker="DESCUENTO APROXIMADO", label="que consiguió *Marcus*", size=240),
 dict(at=4, type="headline", text="Marcus Kelley *no existe*", size=150),
 dict(at=5, type="inbox", rows=DEALERS, stagger=0.0, agent_at=0.3, text="Es una *inteligencia artificial*", size=60),
 dict(at=6, type="headline", text="La *n.º 1* de hoy", size=170),
 dict(at=7, type="headline", text="Pero antes hay *otras cuatro*", size=130),
 dict(at=8, type="cake", mode="ai", text="Tortas que desafían la *gravedad*", size=62, float_at=0.2),
 dict(at=9, type="fireworks", phone=True, text="Un espectáculo que *nunca existió*", size=60),
 dict(at=10, type="traffic", jam=True, rate=4, text="Semáforos con IA y un *atasco* navideño", size=60),
 dict(at=11, type="phone", hang_at=2.6, text="Permiso para *colgarle* a la IA", size=60),
 dict(at=12, type="stats", title="5 HISTORIAS REALES · DIC. 2026", cards=[("N.º 5", "Las tortas imposibles", "blue"), ("N.º 4", "El monstruo de fuegos artificiales", "blue"), ("N.º 3", "Los semáforos y la Navidad", "teal"), ("N.º 2", "Permiso para colgar", "accent"), ("N.º 1", "El negociador que no existe", "red")], stagger=0.35),
 dict(at=14, type="headline", icon="robot", text="La IA ya está en tu *vida diaria*", size=120, sub="te guste o no"),
 dict(at=15, type="headline", text="*Empecemos*", size=200),
 # ---------- N.º 5 TORTAS ----------
 dict(at=16, type="chapter", num="N.º 5", title="Las tortas *imposibles*"),
 dict(at=16.5, type="chat", title="Mensaje a la pastelería", msgs=[("user", "Hola, quiero esta torta"), ("user", "[foto hecha con IA]")], stagger=1.4),
 dict(at=18, type="headline", kicker="THE GUARDIAN · 28 DE DICIEMBRE", text="Pasteleros de *3 países* cuentan lo mismo", size=110, sub="Australia · Estados Unidos · Reino Unido"),
 dict(at=20, type="headline", kicker="MELBOURNE, AUSTRALIA", text="Hayley Hatsi, *pastelera*", size=130),
 dict(at=21, type="number", value=90, suffix=" %", color="accent", label="de las fotos de inspiración que recibe *son de IA*", size=300),
 dict(at=22, type="cake", mode="ai", stamp=("IMPOSIBLE", 0.9), text="Y la mayoría, *imposibles*", size=60, float_at=0.1),
 dict(at=23, type="headline", kicker="LONDRES · RESHMI BENNETT", text="Una torta que *brille desde adentro*", size=110),
 dict(at=24, type="headline", icon="bolt", text="«Le hacemos un *agujero* para una vela»", size=104, sub="la idea del cliente"),
 dict(at=25, type="quote", text="¿Y cómo vas a *encender* la vela?", author="Reshmi Bennett, pastelera en Londres", size=90),
 dict(at=26, type="headline", kicker="OHIO, ESTADOS UNIDOS", text="Dustin Todd *Rennells*", size=130, sub="dueño de una pastelería"),
 dict(at=27, type="list", title="EL PEDIDO", items=["Forma de *caja musical*", "Inspirada en *El Cascanueces*", "Con *luces*", "Y una *bailarina* adentro"], stagger=1.0, size=54),
 dict(at=28, type="number", value=12, color="accent", label="partes distintas en el *diseño*", size=300),
 dict(at=29, type="cake", mode="ai", tag=("$75", 0.5), text="¿El *presupuesto*?", size=64, float_at=0.0),
 dict(at=31, type="compare", left=("presupuesto del cliente", "$75", "accent"), right=("lo que costaría hacerla", "Miles de $", "red"), stagger=1.6),
 dict(at=32, type="headline", text="La gota que *colmó el vaso*", size=140),
 dict(at=33, type="headline", icon="cross", icon_col="red", text="No más diseños *hechos con IA*", size=120),
 dict(at=34, type="quote", text="La IA no tiene que pensar en la *gravedad*, ni en el peso de una torta.", author="Charlotte Dodds, pastelera en Inglaterra (traducido)", size=76),
 dict(at=35, type="cake", mode="both", text="En la imagen flota. En la vida real, *no*.", size=60),
 dict(at=37, type="headline", icon="check", icon_col="teal", text="No todos están *en contra*", size=130),
 dict(at=38, type="headline", text="Algunos la usan para *mostrar ideas*", size=120),
 dict(at=39, type="compare", left=("el problema no es la", "Herramienta", "muted"), right=("es confundir una imagen con una", "Receta", "accent"), stagger=1.6),
 # ---------- N.º 4 FUEGOS ----------
 dict(at=41, type="chapter", num="N.º 4", title="El monstruo que *nunca explotó*"),
 dict(at=41.5, type="headline", kicker="HOY · 31 DE DICIEMBRE", text="Perfecta para *esta noche*", size=130),
 dict(at=42, type="fireworks", phone=True, monster=True, text="Vuelve a circular un video *espectacular*", size=60),
 dict(at=43, type="fireworks", monster=True, top="Un monstruo gigante de *fuegos artificiales* sobre Tokio"),
 dict(at=44, type="headline", icon="chat", text="«Así recibió Tokio el *Año Nuevo*»", size=110, sub="así lo comparten muchas cuentas"),
 dict(at=45, type="fireworks", phone=True, monster=True, fake=("NUNCA OCURRIÓ", 0.6), text="Ese espectáculo *nunca ocurrió*", size=60),
 dict(at=46, type="headline", kicker="VERIFICACIÓN · QUINTA FUERZA Y ALMANAQUE", text="Lo creó un usuario de TikTok *con IA*", size=110),
 dict(at=47, type="timeline", title="Un video que *vuelve*", points=[("Dic. 2025", "Ya circulaba"), ("Dic. 2026", "Vuelve a circular")], active=1),
 dict(at=48, type="fireworks", phone=True, monster=True, label=("Generado con IA", 0.8), text="Una versión trae la *etiqueta* de IA", size=60),
 dict(at=49, type="fireworks", phone=True, monster=True, side=[("Otra red", "sin etiqueta", "red"), ("Otra red", "sin etiqueta", "red")], stagger=0.6, text="Al saltar de red, la etiqueta *se pierde*", size=58),
 dict(at=50, type="headline", icon="search", text="*Millones* de reproducciones", size=140),
 dict(at=51, type="headline", text="No es la *primera vez*", size=150),
 dict(at=52, type="headline", kicker="2020 · VERIFICADO POR MALDITA.ES", text="Los «fuegos de los *Juegos de Tokio*»", size=110),
 dict(at=53, type="headline", icon="code", text="Era una *simulación digital*", size=130, sub="publicada años antes"),
 dict(at=54, type="headline", icon="bolt", text="Con IA, mucho más *fácil* y más *rápido*", size=116),
 dict(at=55, type="headline", icon="search", text="¿Quién lo *publicó primero*?", size=130),
 dict(at=56, type="list", title="ANTES DE COMPARTIR", items=["¿Lo publicó algún *medio*?", "¿Hay una *cuenta oficial*?", "¿Existe *otro ángulo*?", "Si no: *desconfía*"], stagger=1.1, size=56),
 # ---------- N.º 3 SEMÁFOROS ----------
 dict(at=57, type="chapter", num="N.º 3", title="Los semáforos que *no conocían la Navidad*"),
 dict(at=57.5, type="headline", kicker="QUEBEC, CANADÁ", text="Saint-Jérôme, *cerca de Montreal*", size=120),
 dict(at=58, type="stats", title="EL PROYECTO PILOTO", cards=[("Sept. 2026", "empieza el piloto", "blue"), ("3 años", "de duración", "teal"), ("11", "cruces con semáforos de IA", "accent"), ("Video + radar", "para ajustar los tiempos", "blue")], stagger=1.2),
 dict(at=59, type="traffic", jam=False, text="Ajusta las luces según el *tráfico real*", size=60),
 dict(at=60, type="headline", kicker="SEGÚN LAS AUTORIDADES", text="El más grande de su tipo *en Quebec*", size=116),
 dict(at=61, type="list", title="LA PROMESA", items=["Menos *esperas*", "Menos *atascos*", "Menos *contaminación*"], stagger=0.8, size=58),
 dict(at=63, type="headline", kicker="MARTES 22 DE DICIEMBRE", text="Compras de *Navidad*", size=150),
 dict(at=65, type="stats", title="LA ZONA", cards=[("Walmart", "muy cerca", "blue"), ("Costco", "muy cerca", "teal"), ("+25.000", "vehículos por día en la avenida", "accent")], stagger=1.0),
 dict(at=67, type="traffic", jam=True, rate=3, text="Un atasco *enorme*", size=64),
 dict(at=68, type="traffic", jam=True, rate=5, clock=(0, 60), top="Karine Dulude, a la cadena *CTV*", text="Cerca de *una hora* para salir de un estacionamiento", size=54),
 dict(at=69, type="traffic", jam=True, rate=6, clock=(60, 115), text="Algunos hablaron de *casi dos horas*", size=60),
 dict(at=70, type="headline", icon="warning", icon_col="red", text="Mala *sincronización* de los semáforos", size=110),
 dict(at=71, type="headline", text="La ciudad pidió *disculpas*", size=140),
 dict(at=72, type="quote", text="El tráfico de las fiestas superó *lo previsto*.", author="Vocera de la ciudad de Saint-Jérôme (resumido)", size=84),
 dict(at=73, type="headline", icon="check", icon_col="teal", kicker="EL AJUSTE", text="Bulevar Grand-Héron y *calle Valmont*", size=110, sub="según la ciudad, no se repitió"),
 dict(at=74, type="headline", text="*Piénsalo*", size=200),
 dict(at=75, type="number", value=3, suffix=" meses", color="accent", label="funcionando… y *ninguna Navidad*", size=250),
 dict(at=77, type="headline", icon="robot", text="Tropezó con el día que no se parece a *ningún otro*", size=104),
 # ---------- N.º 2 COREA ----------
 dict(at=78, type="chapter", num="N.º 2", title="Permiso para *colgarle a la IA*"),
 dict(at=78.5, type="headline", kicker="COREA DEL SUR", text="Parece *ciencia ficción*", size=140),
 dict(at=79, type="phone", status="Llamando…", caller="Tu agente de IA", count="reservar · reclamar · preguntar", text="Agentes de IA que *llaman por ti*", size=60),
 dict(at=81, type="headline", icon="chat", text="Uno de los más conocidos: *Pickle*", size=120),
 dict(at=82, type="headline", text="Un crecimiento *explosivo*", size=140),
 dict(at=83, type="bars", title="Usuarios semanales de los principales agentes personales", items=[("Octubre", 23, "muted", "≈23.000"), ("Diciembre", 1170, "accent", "≈1.170.000")]),
 dict(at=84, type="number", value=50, prefix="×", color="accent", label="en *dos meses*", size=300),
 dict(at=85, type="headline", text="¿Y quién *atiende*?", size=160),
 dict(at=86, type="headline", icon="human", icon_col="teal", text="Empleados de centros de atención *del Estado*", size=110),
 dict(at=87, type="phone", count="otra vez, por lo mismo", side_title="LO QUE PASABA", side=["Llamaban *una y otra vez*", "Alargaban las *conversaciones*", "Pedían *datos personales*"], text=None),
 dict(at=88, type="headline", kicker="30 DE DICIEMBRE", text="Pautas *de emergencia*", size=150),
 dict(at=89, type="phone", hang_at=1.4, text="Pueden *cortarle* a un agente de IA", size=60),
 dict(at=90, type="phone", side_title="SE PUEDE CORTAR SI…", side=["Llama *3 veces o más* por lo mismo", "La llamada dura *demasiado*", "*Insulta*", "No dice que es *una IA*"], side_size=46),
 dict(at=91, type="headline", text="Dos detalles *importantes*", size=140),
 dict(at=92, type="headline", icon="check", icon_col="teal", kicker="UNO", text="No cuenta en contra *del empleado*", size=116),
 dict(at=93, type="list", title="DOS: LAS EMERGENCIAS SE ATIENDEN IGUAL", items=["*Desastres*", "*Accidentes*", "Enfermedades *infecciosas*"], stagger=1.4, size=58),
 dict(at=95, type="headline", icon="robot", text="Que la IA diga que *es una IA*", size=124),
 dict(at=96, type="compare", left=("las reglas suponían", "Una persona", "muted"), right=("ahora puede llamar", "Una máquina", "accent"), stagger=1.8),
 dict(at=97, type="headline", text="Ya *no es así*", size=180),
 # ---------- N.º 1 MARCUS ----------
 dict(at=98, type="chapter", num="N.º 1", title="El negociador que *no existe*"),
 dict(at=99, type="headline", kicker="DETROIT, ESTADOS UNIDOS", text="Volvamos a *Detroit*", size=150),
 dict(at=100, type="headline", icon="human", icon_col="blue", text="Neil Dueweke", size=150, sub="ejecutivo retirado del mundo de la robótica"),
 dict(at=101, type="stats", title="LO QUE QUERÍA", cards=[("Kia Sportage", "híbrido, azul", "blue"), ("3 años", "de leasing", "teal")], stagger=1.2),
 dict(at=102, type="headline", icon="robot", text="Se lo encargó a un *agente de IA*", size=120),
 dict(at=103, type="inbox", rows=DEALERS, stagger=0.0, agent_at=0.6, text="Se presentó como *Marcus Kelley*", size=60),
 dict(at=104, type="inbox", rows=DEALERS, stagger=0.6, text="*5* concesionarias · *decenas* de correos", size=60),
 dict(at=105, type="number", value=1000, prefix="−$", color="teal", label="en el leasing (*aproximado*)", size=260),
 dict(at=106, type="headline", kicker="THE WALL STREET JOURNAL · 30 DE DICIEMBRE", text="Un caso *real*", size=150),
 dict(at=107, type="headline", text="No es un caso *aislado*", size=140),
 dict(at=109, type="stats", title="CAREDGE", cards=[("≈$50", "por el agente", "accent"), ("Nombre falso", "para escribir a los vendedores", "red"), ("Oculto", "tu nombre, teléfono y correo", "teal")], stagger=1.3),
 dict(at=110, type="chat", title="Agente de IA ↔ vendedor (ejemplo)", msgs=[("user", "¿Cuál es el precio final, con todo incluido y detallado?"), ("bot", "Tenemos una cuota mensual muy buena. ¿Viene a probarlo?"), ("user", "Gracias, pero necesito el precio final.")], reveal=[110, 111, 112]),
 dict(at=114, type="headline", text="Los vendedores *ya lo notaron*", size=130),
 dict(at=115, type="quote", text="No quiere sacar una cita. Su trabajo es conseguirle al cliente *el mejor precio*.", author="Gerente de una concesionaria de BMW en Nueva Jersey (traducido)", size=70),
 dict(at=116, type="headline", icon="search", text="Lo delata un *término técnico*", size=120, sub="que casi ningún cliente usa"),
 dict(at=117, type="headline", text="La respuesta *ya está en marcha*", size=130),
 dict(at=118, type="stats", title="DRIVECENTRIC (SOFTWARE PARA CONCESIONARIAS)", cards=[("3.800", "concesionarias en sus datos", "blue"), ("Pocos", "compradores con agentes, por ahora", "teal"), ("En alza", "el número crece rápido", "accent"), ("Detectores", "herramientas para identificarlos", "red")], reveal=[118, 118, 118, 119]),
 dict(at=120, type="headline", icon="warning", text="Ojo con el *entusiasmo*", size=140),
 dict(at=122, type="compare", left=("cargos extra discutidos", "+$5.000", "accent"), right=("resultado en Texas", "Sin venta", "red"), stagger=1.8),
 dict(at=123, type="headline", icon="cross", icon_col="red", text="Sin datos de que consigan *mejores precios*", size=110, sub="que alguien que sabe negociar"),
 dict(at=124, type="headline", text="Pero piensa en lo que *significa*", size=130),
 dict(at=125, type="compare", left=("negocia por ti", "Una IA", "accent"), right=("¿y quién responde?", "¿Otra IA?", "blue"), stagger=2.6),
 # ---------- CIERRE ----------
 dict(at=126, type="chapter", num="", title="En *resumen*"),
 dict(at=127, type="list", title="5 LOCURAS REALES · DIC. 2026", size=48, items=["Tortas que solo existen en una *pantalla*", "Un monstruo de fuegos que *nunca explotó*", "Semáforos que no conocían la *Navidad*", "Permiso para *colgarle* a la IA", "Un negociador *sin cara ni apellido*"], reveal=[127, 128, 129, 130, 131]),
 dict(at=132, type="headline", text="¿Qué tienen *en común*?", size=150),
 dict(at=133, type="headline", icon="bolt", text="La IA salió de la pantalla y chocó con *el mundo real*", size=104),
 dict(at=134, type="list", title="CHOCÓ CON", items=["La *gravedad*", "El *tráfico*", "Un *empleado* al teléfono", "Un *vendedor* de autos"], stagger=0.7, size=56),
 dict(at=135, type="headline", kicker="2026", text="El *resumen* de este año", size=140),
 dict(at=136, type="compare", left=("ya no importa si", "Puede", "muted"), right=("importa qué pasa cuando", "Lo hace", "accent"), stagger=1.6),
 dict(at=138, type="end", text="¿Cuál de las 5 fue la más *loca*?", button="COMENTA", btn_at=0.8),
 dict(at=140, type="end", text="Suscríbete a *Pulso IA*: la IA que importa, con datos y sin humo", button="SUSCRÍBETE"),
 dict(at=141, type="fireworks", text="¡Feliz *año nuevo*!", size=80),
 dict(at=142, type="headline", text="Nos vemos en el *próximo*", size=120),
]

SHORTS = [dict(name="short1_marcus", title="El negociador que no existe", sents=[0, 1, 2, 3, 4, 5])]
