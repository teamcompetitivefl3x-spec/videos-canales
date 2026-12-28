# Pulso IA · Short: la IA llenó la ciencia de citas a estudios que no existen (estudio de Nature, 23 dic. 2026).
# Fuentes: Nature (Zhao, Wang, Stuart, de Vaan, Ginsparg y Yin, 23 dic. 2026, doi 10.1038/s41586-026-11457-9);
# Berkeley Haas News vía Digital Information World (dic. 2026); The Next Web (23 dic. 2026).
# "at" = índice de frase. Las referencias de la hoja son de ejemplo (ilustrativas).
import math
import engine as E
from engine import C, rgba, ease, clamp, font, fit, rrect, tokens, wrap_tokens, draw_rich, fmt_num

CHAPTERS = ["SHORT"]

REFS = [
    ("Autor A. et al. (2021). Redes neuronales para plegar proteínas.", True),
    ("Autor B. (2023). Escalado neuronal en modelos climáticos.", False),
    ("Autor C. (2019). Métodos bayesianos en ecología.", True),
    ("Autor D. et al. (2024). Redes de atención cuánticas.", False),
    ("Autor E. et al. (2020). Modelos de lenguaje y pocos ejemplos.", True),
    ("Autor F. (2025). Una teoría unificada del razonamiento.", False),
]

def _paper_card(d, s, x0, y0, x1, y1, a=255):
    rrect(d, (x0, y0, x1, y1), 26 * s, rgba((244, 245, 250), a), outline=rgba(C["line"], a), width=int(3 * s))

def sc_refs(ctx, L, sc, t, dur):
    """Hoja de 'Referencias' que aparece línea a línea; las falsas reciben el sello NO EXISTE."""
    s = ctx.s; d = L.d
    E.pill(d, ctx.cx, ctx.top - 10 * s, sc["kicker"], s, sc.get("kick_col", "accent"))
    x0, x1 = ctx.cx - ctx.maxw / 2, ctx.cx + ctx.maxw / 2
    y0 = ctx.top + 60 * s
    y1 = ctx.bot + 40 * s
    a0 = 255 * ease(t / 0.3)
    _paper_card(d, s, x0, y0, x1, y1, a0)
    d.text((x0 + 44 * s, y0 + 56 * s), "Referencias", font=font("black", 50 * s), fill=rgba(C["dark"], a0), anchor="lm")
    d.text((x1 - 44 * s, y0 + 56 * s), "ejemplo", font=font("m", 26 * s), fill=rgba((120, 126, 150), a0), anchor="rm")
    fl = font("sb", 33 * s)
    rowh = (y1 - y0 - 130 * s) / len(REFS)
    fake_k = 0
    for i, (txt, real) in enumerate(REFS):
        st = 0.25 + i * 0.32
        q = ease((t - st) / 0.35)
        if q <= 0: continue
        yy = y0 + 120 * s + i * rowh
        lines = wrap_tokens([(w, None) for w in (f"[{i+1}] " + txt).split()], fl, x1 - x0 - 100 * s)[:2]
        for li, ln in enumerate(lines):
            d.text((x0 + 44 * s, yy + li * 40 * s), " ".join(w[0] for w in ln), font=fl, fill=rgba((40, 46, 70), 255 * q), anchor="la")
        if not real:
            stq = ease((t - (sc.get("stamp_at", 2.4) + fake_k * 0.35)) / 0.25); fake_k += 1
            if stq > 0:
                ty = yy + 20 * s + (len(lines) - 1) * 20 * s
                d.line([(x0 + 40 * s, ty), (x0 + 40 * s + (x1 - x0 - 80 * s) * stq, ty)], fill=rgba(C["red"], 230), width=int(6 * s))
                k = 1.4 - 0.4 * stq
                sw = 290 * s * k
                cx_, cy_ = x1 - 190 * s, ty
                rrect(d, (cx_ - sw / 2, cy_ - 34 * s * k, cx_ + sw / 2, cy_ + 34 * s * k), 12 * s, rgba(C["red"], 235 * stq))
                d.text((cx_, cy_), "NO EXISTE", font=font("black", 40 * s * k), fill=rgba(C["text"], 255 * stq), anchor="mm")

def sc_curve(ctx, L, sc, t, dur):
    """Curva plana hasta fines de 2022 y que se dispara desde mediados de 2024 (ilustrativa)."""
    s = ctx.s; d = L.d
    E.pill(d, ctx.cx, ctx.top - 10 * s, sc["kicker"], s, "red")
    a0 = 255 * ease(t / 0.4)
    gx0, gx1 = ctx.cx - ctx.maxw / 2 + 40 * s, ctx.cx + ctx.maxw / 2 - 30 * s
    gy0, gy1 = ctx.top + 380 * s, ctx.bot - 40 * s
    rrect(d, (gx0 - 40 * s, gy0 - 80 * s, gx1 + 30 * s, gy1 + 100 * s), 30 * s, rgba(C["card"], 210 * a0 / 255))
    for k in range(4):
        yy = gy0 + (gy1 - gy0) * k / 3
        d.line([(gx0, yy), (gx1, yy)], fill=rgba(C["line"], a0 * 0.6), width=2)
    def X(yr): return gx0 + (gx1 - gx0) * (yr - 2020) / 6
    for yr in range(2020, 2026):
        d.text((X(yr + 0.5), gy1 + 40 * s), str(yr), font=font("b", 30 * s), fill=rgba(C["muted"], a0), anchor="mm")
    def f(yr):
        if yr < 2022.9: return 0.04
        if yr < 2024.5: return 0.04 + (yr - 2022.9) * 0.10
        return 0.20 + ((yr - 2024.5) / 1.5) ** 1.5 * 0.75
    n = 120
    prog = clamp((t - 0.3) / max(1.0, dur * 0.7))
    pts = []
    for i in range(int(n * prog) + 1):
        yr = 2020 + 6 * i / n
        pts.append((X(yr), gy1 - (gy1 - gy0) * min(1.0, f(yr))))
    if len(pts) > 1:
        d.polygon(pts + [(pts[-1][0], gy1), (pts[0][0], gy1)], fill=rgba(C["red"], 45))
        d.line(pts, fill=rgba(C["red"]), width=int(9 * s), joint="curve")
        hx, hy = pts[-1]; r = 15 * s * (1 + 0.15 * math.sin(t * 8))
        d.ellipse([hx - r, hy - r, hx + r, hy + r], fill=rgba(C["red"]))
    for yr, lab, frac, lvl in ((2022.9, "ChatGPT", 0.48, 1), (2024.5, "mediados 2024", 0.75, 0)):
        q = ease((t - (0.3 + max(1.0, dur * 0.7) * frac)) / 0.4)
        if q <= 0: continue
        xx = X(yr)
        d.line([(xx, gy0 - 20 * s), (xx, gy1)], fill=rgba(C["accent"], 200 * q), width=int(4 * s))
        fb = font("black", 34 * s); w = fb.getlength(lab) + 34 * s
        bx = min(max(xx, gx0 + w / 2), gx1 - w / 2)
        by = gy0 - 38 * s + lvl * 70 * s
        rrect(d, (bx - w / 2, by - 26 * s, bx + w / 2, by + 26 * s), 16 * s, rgba(C["accent"], 255 * q))
        d.text((bx, by), lab, font=fb, fill=rgba(C["dark"], 255 * q), anchor="mm")
    d.text((gx1, gy1 + 82 * s), "gráfico ilustrativo", font=font("m", 26 * s), fill=rgba(C["muted"], 160 * a0 / 255), anchor="rm")
    fl = font("black", 70 * s)
    draw_rich(d, wrap_tokens(tokens(sc["text"]), fl, ctx.maxw), fl, ctx.cx, ctx.top + 70 * s, 80 * s, reveal=clamp((t - 0.1) / 0.8))

def sc_check(ctx, L, sc, t, dur):
    """Lupa que revisa referencias: casi todas con tilde verde (antes de 2022)."""
    s = ctx.s; d = L.d
    E.pill(d, ctx.cx, ctx.top - 10 * s, sc["kicker"], s, "teal")
    x0, x1 = ctx.cx - ctx.maxw / 2, ctx.cx + ctx.maxw / 2
    n = 6; rh = 92 * s; y0 = ctx.top + 300 * s
    for i in range(n):
        q = ease((t - 0.2 - i * 0.3) / 0.35)
        if q <= 0: continue
        yy = y0 + i * (rh + 14 * s)
        rrect(d, (x0, yy, x1, yy + rh), 22 * s, rgba(C["card"], 230 * q), outline=rgba(C["line"], 255 * q), width=2)
        for k in range(2):
            ww = (x1 - x0 - 220 * s) * (0.85 if k == 0 else 0.55)
            d.rounded_rectangle([x0 + 36 * s, yy + 28 * s + k * 30 * s, x0 + 36 * s + ww, yy + 42 * s + k * 30 * s], radius=6, fill=rgba(C["line"], 255 * q))
        cq = ease((t - 0.45 - i * 0.3) / 0.3)
        if cq > 0:
            E.icon(d, "check", x1 - 70 * s, yy + rh / 2, 32 * s * (0.6 + 0.4 * cq), "teal", 255 * cq)
    k = clamp((t - 0.2) / (0.3 * n + 0.4)) * (n - 1)
    my = y0 + k * (rh + 14 * s) + rh / 2
    mx = ctx.cx + 100 * s + math.sin(t * 2.2) * 60 * s
    r = 66 * s
    d.ellipse([mx - r, my - r, mx + r, my + r], outline=rgba(C["accent"]), width=int(11 * s))
    d.line([(mx + r * 0.7, my + r * 0.7), (mx + r * 1.5, my + r * 1.5)], fill=rgba(C["accent"]), width=int(18 * s))
    f = font("black", 76 * s)
    draw_rich(d, wrap_tokens(tokens(sc["text"]), f, ctx.maxw), f, ctx.cx, ctx.top + 70 * s, 86 * s, reveal=clamp((t - 0.1) / 0.9))

def sc_ring(ctx, L, sc, t, dur):
    """Anillo que se llena hasta el porcentaje + etiqueta."""
    s = ctx.s; d = L.d
    E.pill(d, ctx.cx, ctx.top - 10 * s, sc["kicker"], s, sc.get("kick_col", "accent"))
    cx, cy, R = ctx.cx, ctx.top + 360 * s, 260 * s
    a0 = 255 * ease(t / 0.3)
    wdt = int(46 * s)
    col = C[sc.get("color", "red")]
    d.ellipse([cx - R, cy - R, cx + R, cy + R], outline=rgba(C["card2"], a0), width=wdt)
    q = ease((t - 0.3) / 1.6)
    v = sc["value"] * q
    if v > 0.2:
        d.arc([cx - R, cy - R, cx + R, cy + R], -90, -90 + 360 * v / 100, fill=rgba(col), width=wdt)
    d.text((cx, cy - 15 * s), fmt_num(v) + " %", font=font("black", 150 * s), fill=rgba(col, a0), anchor="mm")
    d.text((cx, cy + 90 * s), sc.get("inner", ""), font=font("b", 36 * s), fill=rgba(C["muted"], a0), anchor="mm")
    fl = font("b", 52 * s)
    draw_rich(d, wrap_tokens(tokens(sc["label"]), fl, ctx.maxw), fl, ctx.cx, cy + R + 60 * s, 64 * s, alpha=255 * ease((t - 0.7) / 0.4))

def sc_chain(ctx, L, sc, t, dur):
    """Una cita falsa (roja) en el centro y estudios nuevos que la citan, con flechas."""
    s = ctx.s; d = L.d
    E.pill(d, ctx.cx, ctx.top - 10 * s, sc["kicker"], s)
    cx, cy = ctx.cx, ctx.top + 590 * s
    q0 = ease(t / 0.4)
    nodes = [(-1, -1), (1, -1), (-1.15, 0.2), (1.15, 0.2), (-0.6, 1.05), (0.6, 1.05)]
    for i, (nx, ny) in enumerate(nodes):
        q = ease((t - 0.6 - i * 0.28) / 0.35)
        if q <= 0: continue
        px, py = cx + nx * 330 * s, cy + ny * 270 * s
        ex, ey = cx + (px - cx) * 0.42, cy + (py - cy) * 0.42
        hx, hy = px + (ex - px) * q, py + (ey - py) * q
        d.line([(px, py), (hx, hy)], fill=rgba(C["accent"], 220), width=int(6 * s))
        ang = math.atan2(ey - py, ex - px)
        if q > 0.95:
            for sg in (-1, 1):
                d.line([(hx, hy), (hx - math.cos(ang + sg * 0.5) * 28 * s, hy - math.sin(ang + sg * 0.5) * 28 * s)], fill=rgba(C["accent"]), width=int(6 * s))
        bw, bh = 140 * s, 180 * s
        _paper_card(d, s, px - bw / 2, py - bh / 2, px + bw / 2, py + bh / 2, 255 * q)
        for k in range(4):
            d.rounded_rectangle([px - bw * 0.35, py - bh * 0.3 + k * 32 * s, px + bw * (0.35 if k % 2 else 0.15), py - bh * 0.3 + k * 32 * s + 12 * s], radius=4, fill=rgba((170, 176, 196), 255 * q))
    bw, bh = 250 * s, 320 * s
    pul = 1 + 0.04 * math.sin(t * 6)
    rrect(d, (cx - bw / 2 * pul, cy - bh / 2 * pul, cx + bw / 2 * pul, cy + bh / 2 * pul), 24 * s, rgba(C["card"], 255 * q0), outline=rgba(C["red"], 255 * q0), width=int(7 * s))
    E.icon(d, "cross", cx, cy - 40 * s, 62 * s, "red", 255 * q0)
    d.text((cx, cy + 90 * s), "CITA FALSA", font=font("black", 36 * s), fill=rgba(C["red"], 255 * q0), anchor="mm")
    f = font("black", 68 * s)
    draw_rich(d, wrap_tokens(tokens(sc["text"]), f, ctx.maxw), f, ctx.cx, ctx.top + 70 * s, 78 * s, reveal=clamp((t - 0.1) / 0.8))

E.sc_refs = sc_refs
E.sc_curve = sc_curve
E.sc_check = sc_check
E.sc_ring = sc_ring
E.sc_chain = sc_chain

SCENES = [
 dict(at=0, type="refs", kicker="CIENCIA · DICIEMBRE 2026", kick_col="red", stamp_at=2.3),
 dict(at=1, type="headline", icon="robot", icon_col="red", kicker="¿QUIÉN LAS ESCRIBIÓ?", text="Las inventó la *inteligencia artificial*", size=100),
 dict(at=2, type="number", value=5.5, dec=1, suffix=" millones", color="accent", kicker="ESTUDIO DE NATURE · 23 DIC.", label="de trabajos *revisados*"),
 dict(at=3, type="check", kicker="HASTA FINES DE 2022", text="Casi todas las citas *existían*"),
 dict(at=4, type="curve", kicker="CITAS QUE NO EXISTEN", text="Desde ChatGPT, *se disparan*"),
 dict(at=5, type="number", value=128000, prefix="+", color="red", kicker="SOLO EN 2025", label="citas *inventadas* (estimación conservadora)"),
 dict(at=6, type="ring", value=46, color="red", kicker="MUESTRA REVISADA A MANO", inner="de las citas falsas", label="llegó a revistas con *revisión por pares*"),
 dict(at=7, type="chain", kicker="EFECTO CONTAGIO", text="Otros estudios *las citan*"),
 dict(at=8, type="headline", icon="search", icon_col="teal", kicker="LA SOLUCIÓN", text="Las herramientas existen: *falta usarlas*", size=96),
 dict(at=9, type="headline", icon="chat", text="¿Confiarías en un estudio con una *cita inventada*?", size=100),
 dict(at=10, type="headline", text="Más en *Pulso IA*", size=110),
]

SHORTS = [
 dict(name="short_citas", title="La IA inventa citas científicas", sents=list(range(11)),
      end_text="Suscríbete a *Pulso IA*", end_button="SUSCRÍBETE"),
]
