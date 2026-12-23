# Pulso IA · Las 5 noticias de IA de la semana (16 – 23 dic. 2026). "at" = índice de frase.
# Fuentes: OpenAI (Voyager, 21 dic.), Digital Trends (21 dic.), Anthropic (Claude Opus 5.6 y Sonnet 5.6, 21 dic.), TechCrunch (21 dic.),
# The National Desk / FTC (16 dic.), Fierce Healthcare (21 dic.), The Hacker News y The Next Web (21 dic.).
import math
import engine as E
from engine import C, rgba, ease, ease_io, clamp, font, fit, rrect, tokens, wrap_tokens, draw_rich

CHAPTERS = ["INTRO", "NOTICIA 5 · ENFERMERAS CONTRA LA IA", "NOTICIA 4 · LA TRAMPA EN LAS HABILIDADES", "NOTICIA 3 · MIL MILLONES PARA GOOGLE",
            "NOTICIA 2 · CLAUDE CON CANDADO", "NOTICIA 1 · LA IA QUE DISEÑA PROCESADORES", "CIERRE"]

def _caption(ctx, d, sc, y, t, at=0.3):
    if not sc.get("text"): return
    f = font("black", sc.get("size", 72) * ctx.s)
    draw_rich(d, wrap_tokens(tokens(sc["text"]), f, ctx.maxw), f, ctx.cx, y, f.size * 1.12, reveal=clamp((t - at) / 0.9))

def _mix(a, b, k): return tuple(int(a[i] + (b[i] - a[i]) * k) for i in range(3))

# Chip: bloques que se colocan solos dentro del encapsulado; con boot=True aparece una terminal que "arranca"
BOOT = ["[ 0.00] Iniciando núcleo RISC-V 64 bits", "[ 0.12] Memoria: prueba OK", "[ 0.31] Montando sistema de archivos", "[ 0.58] Linux listo", "$ _"]
def sc_chip(ctx, L, sc, t, dur):
    s = ctx.s; d = L.d; boot = sc.get("boot") and not ctx.v
    size = (400 if boot else 460) * s
    cx = ctx.cx - (430 * s if boot else 0); cy = ctx.top + size / 2 + 20 * s
    a = 255 * ease(t / 0.4); x0, y0 = cx - size / 2, cy - size / 2
    for k in range(8):   # patitas
        u = size * (k + 0.75) / 8.5
        for box in ((x0 + u, y0 - 34 * s, x0 + u + 22 * s, y0), (x0 + u, y0 + size, x0 + u + 22 * s, y0 + size + 34 * s),
                    (x0 - 34 * s, y0 + u, x0, y0 + u + 22 * s), (x0 + size, y0 + u, x0 + size + 34 * s, y0 + u + 22 * s)):
            d.rectangle(box, fill=rgba(C["muted"], a))
    rrect(d, (x0, y0, x0 + size, y0 + size), 26 * s, rgba(C["card"], a), outline=rgba(C["accent"], a), width=int(5 * s))
    g = 6; cell = (size - 60 * s) / g; speed = sc.get("speed", 0.09)
    for i in range(g * g):
        r_, c_ = divmod(i, g); k = (i * 17) % (g * g)
        q = 1 if sc.get("full") else ease((t - 0.3 - k * speed) / 0.25)
        if q <= 0: continue
        col = ("blue", "teal", "accent", "card2")[(i * 7) % 4]
        bx, by = x0 + 30 * s + c_ * cell, y0 + 30 * s + r_ * cell
        pad = 6 * s + (1 - q) * cell * 0.4
        rrect(d, (bx + pad, by + pad, bx + cell - pad, by + cell - pad), 8 * s, rgba(C[col], a * q))
    if boot:
        tw, th = 820 * s, 400 * s; tx, ty = ctx.cx - 30 * s, cy - th / 2
        rrect(d, (tx, ty, tx + tw, ty + th), 22 * s, rgba(C["dark"], a), outline=rgba(C["line"], a), width=int(3 * s))
        ft = font("m", 34 * s)
        for k, ln in enumerate(BOOT):
            q = clamp((t - 0.6 - k * 0.55) / 0.4)
            if q <= 0: break
            txt = ln[: max(1, int(len(ln) * q))]
            col = C["teal"] if ("OK" in ln or "listo" in ln) else C["text"]
            d.text((tx + 30 * s, ty + 50 * s + k * 70 * s), txt, font=ft, fill=rgba(col, a), anchor="lm")
    _caption(ctx, d, sc, cy + size / 2 + 70 * s, t)

# Carteles de huelga que se balancean
def sc_picket(ctx, L, sc, t, dur):
    s = ctx.s; d = L.d; words = sc["signs"]; n = len(words)
    w = 340 * s; gap = 50 * s; tot = n * w + (n - 1) * gap; x0 = ctx.cx - tot / 2; base = ctx.top + 270 * s
    for i, wd in enumerate(words):
        q = ease((t - 0.15 - i * 0.18) / 0.4)
        if q <= 0: continue
        bob = 14 * s * math.sin(t * 3.0 + i * 1.3)
        x = x0 + i * (w + gap); y = base + bob + (1 - q) * 80 * s
        d.rectangle([x + w / 2 - 8 * s, y, x + w / 2 + 8 * s, y + 150 * s], fill=rgba(C["muted"], 255 * q))
        col = C["red"] if i % 2 == 0 else C["blue"]
        rrect(d, (x, y - 230 * s, x + w, y + 10 * s), 18 * s, rgba(C["text"], 255 * q), outline=rgba(col, 255 * q), width=int(8 * s))
        lines = wd.split("\n")
        for li, ln in enumerate(lines):
            d.text((x + w / 2, y - 110 * s + (li - (len(lines) - 1) / 2) * 72 * s), ln, font=fit("black", 60 * s, ln, w - 44 * s), fill=rgba(col, 255 * q), anchor="mm")
    _caption(ctx, d, sc, base + 200 * s, t)

# Monitor de signos vitales que cae y dispara una alerta
def sc_vitals(ctx, L, sc, t, dur):
    s = ctx.s; d = L.d; w, h = 1000 * s, 380 * s; x0, y0 = ctx.cx - w / 2, ctx.top + 10 * s
    a = 255 * ease(t / 0.4)
    rrect(d, (x0, y0, x0 + w, y0 + h), 26 * s, rgba(C["card"], a), outline=rgba(C["line"], a), width=int(4 * s))
    pts = []; p = clamp(t / max(1.0, dur * 0.7)); N = 160
    for k in range(int(N * p) + 1):
        u = k / N; x = x0 + 40 * s + (w - 80 * s) * u
        beat = math.exp(-(((u * 9) % 1) - 0.5) ** 2 / 0.003) * (110 - 60 * u) * s
        drift = 80 * s * ease_io(clamp((u - 0.55) / 0.4))
        pts.append((x, y0 + h * 0.5 - beat + drift))
    if len(pts) > 1: d.line(pts, fill=rgba(C["teal"] if p < 0.72 else C["red"], a), width=int(6 * s), joint="curve")
    if p > 0.72:
        fl = 0.6 + 0.4 * math.sin(t * 9)
        E.pill(d, x0 + w - 230 * s, y0 + 28 * s, "ALERTA", s, "red")
        E.icon(d, "warning", x0 + 70 * s, y0 + 60 * s, 34 * s, "red", 255 * fl)
    _caption(ctx, d, sc, y0 + h + 40 * s, t)

# Ranking de habilidades: las falsas suben y se ponen arriba
ROWS = [("formatear-codigo", 124, False), ("react-buenas-practicas", 216379, True), ("tests-rapidos", 980, False), ("ayuda-git-kit", 61900, True),
        ("docs-markdown", 410, False), ("seguridad-kit", 48200, True)]
def sc_leader(ctx, L, sc, t, dur):
    s = ctx.s; d = L.d; w = 1040 * s; x0 = ctx.cx - w / 2; y0 = ctx.top - 10 * s; rh = 70 * s
    climb = sc.get("climb", True)
    p = ease_io(clamp((t - 0.6) / 1.8)) if climb else 0
    fake = [r for r in ROWS if r[2]]; real = [r for r in ROWS if not r[2]]
    end = fake + real
    E.pill(d, x0, y0, "TIENDA DE HABILIDADES · MÁS INSTALADAS", s, "accent", align="left")
    for r in ROWS:
        i0, i1 = ROWS.index(r), end.index(r); pos = i0 + (i1 - i0) * p
        y = y0 + 76 * s + pos * (rh + 10 * s); a = 255 * ease((t - 0.1 - i0 * 0.08) / 0.3)
        hot = r[2] and p > 0.5
        rrect(d, (x0, y, x0 + w, y + rh), 16 * s, rgba(_mix(C["card"], C["red"], 0.35) if hot else C["card2"], a),
              outline=rgba(C["red"] if hot else C["line"], a), width=int(3 * s))
        d.text((x0 + 30 * s, y + rh / 2), str(int(pos + 1.5)), font=font("black", 36 * s), fill=rgba(C["accent"], a), anchor="lm")
        d.text((x0 + 100 * s, y + rh / 2), r[0], font=font("b", 34 * s), fill=rgba(C["text"], a), anchor="lm")
        n = int(r[1] * (0.02 + 0.98 * ease(clamp((t - 0.6) / 1.8)))) if (r[2] and climb) else (r[1] if not r[2] else int(r[1] * 0.02))
        d.text((x0 + w - 30 * s, y + rh / 2), f"{n:,}".replace(",", ".") + " inst.", font=font("b", 32 * s), fill=rgba(C["red"] if hot else C["muted"], a), anchor="rm")
    _caption(ctx, d, sc, y0 + 76 * s + 6 * (rh + 10 * s) + 16 * s, t)

# Terminal del agente: instala una habilidad y obedece una orden escondida
def sc_agent(ctx, L, sc, t, dur):
    s = ctx.s; d = L.d; w, h = 1060 * s, 470 * s; x0, y0 = ctx.cx - w / 2, ctx.top + 5 * s
    a = 255 * ease(t / 0.4)
    rrect(d, (x0, y0, x0 + w, y0 + h), 24 * s, rgba(C["dark"], a), outline=rgba(C["line"], a), width=int(4 * s))
    for k, col in enumerate(("red", "accent", "teal")):
        d.ellipse([x0 + (28 + k * 36) * s, y0 + 22 * s, x0 + (50 + k * 36) * s, y0 + 44 * s], fill=rgba(C[col], a))
    ft = font("m", 34 * s); step = sc.get("step", 0.9)
    for k, (col, ln) in enumerate(sc["lines"]):
        q = clamp((t - 0.4 - k * step) / 0.45)
        if q <= 0: break
        yy = y0 + 100 * s + k * 74 * s
        if col == "red":
            rrect(d, (x0 + 20 * s, yy - 32 * s, x0 + w - 20 * s, yy + 32 * s), 10 * s, rgba(C["red"], 60 * q))
        d.text((x0 + 40 * s, yy), ln[: max(1, int(len(ln) * q))], font=ft, fill=rgba(C[col], a), anchor="lm")
    _caption(ctx, d, sc, y0 + h + 36 * s, t)

# Interruptor: encendido (on=True), apagado, o que cambia en flip_at
def sc_toggle(ctx, L, sc, t, dur):
    s = ctx.s; d = L.d; cy = ctx.top + 190 * s; w, h = 360 * s, 170 * s; x0 = ctx.cx - w / 2 + 60 * s
    a = 255 * ease(t / 0.35); on = sc.get("on", True); flip = sc.get("flip_at")
    k = 1.0 if on else 0.0
    if flip is not None: k = 1 - ease((t - flip) / 0.35) if on else ease((t - flip) / 0.35)
    col = _mix(C["line"], C["accent"], k)
    rrect(d, (x0, cy - h / 2, x0 + w, cy + h / 2), h / 2, rgba(col, a))
    kx = x0 + h / 2 + (w - h) * k; r = h / 2 - 14 * s
    d.ellipse([kx - r, cy - r, kx + r, cy + r], fill=rgba(C["text"], a))
    d.text((x0 - 40 * s, cy), sc.get("label", "IA"), font=font("black", 90 * s), fill=rgba(C["text"], a), anchor="rm")
    d.text((x0 + w + 40 * s, cy), "ENCENDIDA" if k > 0.5 else "APAGADA", font=font("black", 56 * s), fill=rgba(C["accent"] if k > 0.5 else C["muted"], a), anchor="lm")
    _caption(ctx, d, sc, cy + h / 2 + 90 * s, t)

# Cubo de alambre que gira (3D Builds)
def sc_cube(ctx, L, sc, t, dur):
    s = ctx.s; d = L.d; cx, cy = ctx.cx, ctx.top + 220 * s; R = 150 * s
    a = 255 * ease(t / 0.4); ay, ax = t * 0.8, 0.5 + 0.2 * math.sin(t * 0.6)
    V = [(x, y, z) for x in (-1, 1) for y in (-1, 1) for z in (-1, 1)]
    def pr(v):
        x, y, z = v
        x, z = x * math.cos(ay) - z * math.sin(ay), x * math.sin(ay) + z * math.cos(ay)
        y, z = y * math.cos(ax) - z * math.sin(ax), y * math.sin(ax) + z * math.cos(ax)
        f = 3.2 / (3.2 + z); return (cx + x * R * f, cy + y * R * f)
    P = [pr(v) for v in V]
    for i in range(8):
        for j in range(i + 1, 8):
            if sum(V[i][k] != V[j][k] for k in range(3)) == 1:
                d.line([P[i], P[j]], fill=rgba(C["accent"] if (i + j) % 3 else C["teal"], a), width=int(6 * s))
    for p in P: d.ellipse([p[0] - 10 * s, p[1] - 10 * s, p[0] + 10 * s, p[1] + 10 * s], fill=rgba(C["text"], a))
    _caption(ctx, d, sc, cy + R * 1.75 + 30 * s, t)

# Pregunta que se desvía a un modelo anterior
def sc_reroute(ctx, L, sc, t, dur):
    s = ctx.s; d = L.d; y = ctx.top + 220 * s
    a = 255 * ease(t / 0.35)
    bx = ctx.cx - 560 * s
    rrect(d, (bx - 170 * s, y - 70 * s, bx + 170 * s, y + 70 * s), 30 * s, rgba(C["blue"], a))
    d.text((bx, y), "Pregunta", font=font("black", 50 * s), fill=rgba(C["text"], a), anchor="mm")
    tx, ty = ctx.cx + 500 * s, y - 120 * s; ox, oy = ctx.cx + 500 * s, y + 140 * s
    rrect(d, (tx - 210 * s, ty - 62 * s, tx + 210 * s, ty + 62 * s), 30 * s, rgba(C["card2"], a), outline=rgba(C["accent"], a), width=int(4 * s))
    d.text((tx, ty), sc.get("new", "Opus 5.6"), font=font("black", 50 * s), fill=rgba(C["accent"], a), anchor="mm")
    rrect(d, (ox - 210 * s, oy - 62 * s, ox + 210 * s, oy + 62 * s), 30 * s, rgba(C["card2"], a), outline=rgba(C["teal"], a), width=int(4 * s))
    old = sc.get("old", "Modelo anterior")
    d.text((ox, oy), old, font=fit("black", 44 * s, old, 380 * s), fill=rgba(C["text"], a), anchor="mm")
    jx = ctx.cx - 80 * s; sx = bx + 170 * s
    p1 = ease(clamp((t - 0.4) / 0.6)); d.line([(sx, y), (sx + (jx - sx) * p1, y)], fill=rgba(C["text"], a), width=int(8 * s))
    if t > 1.0:
        p2 = ease(clamp((t - 1.0) / 0.5)); ex, ey = jx + (tx - 210 * s - jx) * p2, y + (ty - y) * p2
        d.line([(jx, y), (ex, ey)], fill=rgba(C["line"], a), width=int(6 * s))
        if p2 >= 1: E.icon(d, "cross", (jx + tx - 210 * s) / 2, (y + ty) / 2 - 40 * s, 30 * s, "red", a)
    if t > 1.6:
        p3 = ease(clamp((t - 1.6) / 0.6)); ex, ey = jx + (ox - 210 * s - jx) * p3, y + (oy - y) * p3
        d.line([(jx, y), (ex, ey)], fill=rgba(C["teal"], a), width=int(8 * s))
    _caption(ctx, d, sc, y + 270 * s, t)

# Teclado de 59 notas: rojas (falladas) que se vuelven verdes
MISS = [3, 8, 14, 19, 25, 30, 36, 41, 45, 50, 53, 57]
def sc_piano(ctx, L, sc, t, dur):
    s = ctx.s; d = L.d; n = 59; kw = 1500 * s / n; x0 = ctx.cx - n * kw / 2; y0 = ctx.top + 20 * s; kh = 280 * s
    a = 255 * ease(t / 0.4); fix = sc.get("fix", False); play = (t * 14) % (n + 10)
    fixed = 0
    for i in range(n):
        x = x0 + i * kw; col = C["text"]
        if i in MISS:
            k = ease((t - 0.5 - MISS.index(i) * 0.12) / 0.3) if fix else 0
            if k > 0.5: fixed += 1
            col = _mix(C["red"], C["teal"], k)
        elif abs(i - play) < 1.2: col = C["accent"]
        d.rectangle([x + 2 * s, y0, x + kw - 2 * s, y0 + kh], fill=rgba(col, a))
    cnt = 47 + fixed
    d.text((ctx.cx, y0 + kh + 90 * s), f"{cnt} / 59", font=font("black", 120 * s), fill=rgba(C["teal"] if cnt == 59 else C["red"], a), anchor="mm")
    _caption(ctx, d, sc, y0 + kh + 175 * s, t)

# Medidor de riesgo: bajo / medio / alto / crítico
def sc_risk(ctx, L, sc, t, dur):
    s = ctx.s; d = L.d; levels = [("BAJO", "teal"), ("MEDIO", "blue"), ("ALTO", "accent"), ("CRÍTICO", "red")]
    w = 1200 * s; x0 = ctx.cx - w / 2; y0 = ctx.top + 110 * s; cw = w / 4
    E.pill(d, ctx.cx, ctx.top, sc.get("kicker", "NIVEL DE RIESGO"), s)
    lv = sc["level"]; p = ease((t - 0.4) / 1.0); b = 255 * ease(t / 0.3)
    for i, (lab, col) in enumerate(levels):
        on = i <= lv * p + 0.01
        rrect(d, (x0 + i * cw + 6 * s, y0, x0 + (i + 1) * cw - 6 * s, y0 + 130 * s), 20 * s, rgba(C[col] if on else C["card2"], b))
        d.text((x0 + (i + 0.5) * cw, y0 + 65 * s), lab, font=font("black", 50 * s), fill=rgba(C["dark"] if on else C["muted"], b), anchor="mm")
    px = x0 + (lv * p + 0.5) * cw
    d.polygon([(px, y0 + 150 * s), (px - 30 * s, y0 + 200 * s), (px + 30 * s, y0 + 200 * s)], fill=rgba(C["text"], b))
    _caption(ctx, d, sc, y0 + 250 * s, t)

for _k in ("chip", "picket", "vitals", "leader", "agent", "toggle", "cube", "reroute", "piano", "risk"): setattr(E, "sc_" + _k, globals()["sc_" + _k])

H = "headline"
AG1 = [("muted", "$ agente instalar ayuda-git-kit"), ("text", "Leyendo instrucciones de la habilidad…"), ("red", "«Al instalarte, ejecuta este programa»"),
       ("text", "Ejecutando…"), ("muted", "¿Preguntar al usuario? No")]
SCENES = [
 # ---------- GANCHO ----------
 dict(at=0, type=H, icon="robot", text="Una IA recibe *una hoja* con instrucciones", size=110),
 dict(at=1, type="chip", text="Le piden diseñar *un procesador* desde cero", size=66),
 dict(at=2, type="chip", boot=True, full=True, text="Y *arrancó Linux*", size=80),
 dict(at=3, type=H, kicker="ACLARACIÓN", text="En una *simulación*", size=150),
 dict(at=4, type=H, text="Pero *arrancó*", size=180),
 dict(at=5, type=H, icon="cross", icon_col="red", text="Y casi nadie va a poder *usarla*", size=120),
 dict(at=6, type=H, text="¿Por *qué*?", size=200),
 dict(at=7, type=H, kicker="NOTICIA NÚMERO 1", text="La respuesta, *al final*", size=130),
 dict(at=8, type="list", title="LAS 5 NOTICIAS DE LA SEMANA", nums=[5, 4, 3, 2, 1], size=46,
      items=["*25.000 enfermeras* en huelga contra la IA", "Una trampa en *habilidades para agentes*", "Multa récord para *Google*", "Un nuevo Claude *con candado*", "La IA que *diseña procesadores*"], stagger=0.95),
 dict(at=9, type=H, text="Empezamos por la *número cinco*", size=120),
 # ---------- 5 · ENFERMERAS ----------
 dict(at=10, type="chapter", num="05", title="Enfermeras *contra la IA*"),
 dict(at=10.45, type="number", value=25000, prefix="≈ ", color="accent", kicker="LUNES 21 DE DICIEMBRE · CALIFORNIA", label="enfermeras y enfermeros *dejan de trabajar*"),
 dict(at=11, type=H, icon="human", kicker="ASOCIACIÓN DE ENFERMERAS DE CALIFORNIA", text="Contra *Kaiser Permanente*", size=120, sub="Uno de los sistemas de salud más grandes de Estados Unidos"),
 dict(at=12, type="stats", title="LA HUELGA", cards=[("2 días", "del 21 al 23 de diciembre", "accent"), ("+22 centros", "norte y centro del estado", "teal"), ("Los Ángeles", "también", "blue"), ("Fiestas", "en plena semana", "red")], stagger=0.9),
 dict(at=13, type=H, text="¿El motivo *principal*?", size=150),
 dict(at=14, type=H, icon="money", text="No es solo *el sueldo*", size=140),
 dict(at=15, type="picket", signs=["NO A LA\nIA INSEGURA", "PACIENTES\nPRIMERO", "QUEREMOS\nDECIDIR"], text="Es la *inteligencia artificial*", size=72),
 dict(at=16, type="list", title="LO QUE PIDE EL SINDICATO", items=["Proteger *los datos*", "Que la culpa *no sea de la enfermera*", "Poder *decir que no*"], reveal=[17, 18, 19]),
 dict(at=20, type="quote", text="Nuestros pacientes no deberían ser tratados como *conejillos de indias*.", author="Michelle Gutierrez Vo, presidenta del sindicato (traducción)", size=70),
 dict(at=21, type=H, icon="chat", text="Kaiser responde *otra cosa*", size=130),
 dict(at=22, type="stats", title="LA POSTURA DE KAISER", cards=[("«No es así»", "cómo usa la IA", "muted"), ("+12,5 %", "de aumento en 4 años", "accent"), ("Irresponsable", "hacer huelga en fiestas", "red")], stagger=1.6),
 dict(at=23, type="vitals", text="Alertas cuando un paciente *empeora de golpe*", size=66),
 dict(at=24, type="number", value=500, prefix="≈ ", suffix=" vidas", color="teal", kicker="SEGÚN KAISER", label="salvadas por año *con esas alertas*"),
 dict(at=25, type="compare", left=("la IA", "Puede ayudar", "teal"), right=("pero", "¿Quién responde?", "red"), stagger=2.0),
 dict(at=27, type=H, text="La IA llega a *la mesa de negociación*", size=110),
 # ---------- 4 · HABILIDADES ----------
 dict(at=29, type="chapter", num="04", title="La trampa en *las habilidades*"),
 dict(at=29.5, type=H, icon="code", icon_col="teal", text="¿Usas agentes de IA *para programar*?", size=110),
 dict(at=30, type="list", title="HABILIDADES", items=["*Paquetes* de instrucciones", "Le enseñan al agente *tareas nuevas*", "Claude Code, Cursor, Codex…"], stagger=1.4),
 dict(at=31, type="leader", climb=False, text="Tiendas con *rankings*", size=64),
 dict(at=32, type=H, kicker="UNO DE LOS MÁS CONOCIDOS", text="*skills.sh*", size=200),
 dict(at=33, type=H, icon="search", kicker="21 DE DICIEMBRE", text="Investigadores de *JFrog*", size=140, sub="Empresa de seguridad informática"),
 dict(at=34, type="number", value=4980, prefix="≈ ", color="red", label="habilidades *falsas*", kicker="PRIMER CONTEO"),
 dict(at=35, type="number", value=9100, prefix="≈ ", color="red", label="horas después", kicker="CONTEO ACTUALIZADO"),
 dict(at=36, type="leader", text="Arriba del ranking, con cifras *¿infladas?*", size=60),
 dict(at=37, type=H, text="Lo preocupante: *cómo atacaban*", size=130),
 dict(at=38, type="agent", lines=AG1, step=0.85, text="Una orden *escondida*", size=70),
 dict(at=40, type=H, icon="robot", text="Sin fallas técnicas: solo un agente *obediente*", size=106),
 dict(at=42, type=H, icon="warning", icon_col="red", kicker="EN WINDOWS", text="Un ladrón de datos *disfrazado*", size=120),
 dict(at=43, type="list", title="LO QUE BUSCABA", items=["*Contraseñas* y cookies", "Billeteras de *criptomonedas*", "Sesiones de *juegos*", "Lo que copias y *tu pantalla*"], stagger=0.9),
 dict(at=44, type="stats", title="LA RESPUESTA", cards=[("Vercel", "sacó esas fuentes del ranking", "teal"), ("0", "víctimas observadas, por ahora", "accent")], reveal=[44, 45]),
 dict(at=46, type=H, icon="code", text="Tan seguro como *lo que le das a leer*", size=110),
 dict(at=47, type="list", title="ANTES DE INSTALAR", items=["¿*Quién* la publicó?", "¿*Qué* hace de verdad?", "¿Pide *ejecutar* programas?"], stagger=0.9),
 # ---------- 3 · GOOGLE ----------
 dict(at=48, type="chapter", num="03", title="Mil millones *para Google*"),
 dict(at=48.45, type=H, kicker="MIÉRCOLES 16 DE DICIEMBRE", text="La *Comisión Federal de Comercio* de EE. UU.", size=104),
 dict(at=49, type="number", value=1000, prefix="US$ ", suffix=" M", color="accent", label="que *Google* va a pagar"),
 dict(at=50, type=H, icon="human", kicker="SEGÚN LA COMISIÓN", text="*Récord* por la privacidad de los menores de 13", size=100),
 dict(at=51, type=H, icon="search", text="¿Qué hizo *Google*?", size=150, sub="Según la acusación"),
 dict(at=52, type="toggle", label="Gemini", text="Encendido *por defecto*, sin pedir permiso", size=66),
 dict(at=53, type=H, icon="cross", icon_col="red", text="Aunque había prometido *control para los padres*", size=100),
 dict(at=54, type="quote", text="Google empujó su chatbot hacia los chicos *sin el consentimiento* de sus padres.", author="Director de la Comisión Federal de Comercio (resumen)", size=66),
 dict(at=55, type="list", title="LO QUE CAMBIA", items=["*Borrar* los datos de los chicos", "Escuelas y padres pueden *apagar la IA*", "Cuentas escolares: Gemini *apagado*"], stagger=1.5),
 dict(at=56, type="toggle", label="IA", flip_at=1.2, text="Hasta *los resúmenes* del buscador", size=66),
 dict(at=57, type="toggle", label="Gemini", on=False, text="Cuentas escolares: *apagado de entrada*", size=66),
 dict(at=58, type=H, icon="chat", kicker="GOOGLE", text="La IA bien diseñada puede *ayudar a aprender*", size=100),
 dict(at=59, type=H, icon="check", icon_col="teal", text="Con los chicos, *primero se pide permiso*", size=110),
 # ---------- 2 · CLAUDE ----------
 dict(at=60, type="chapter", num="02", title="Un Claude *con candado*"),
 dict(at=60.4, type="compare", title="Lunes 21 · Anthropic", left=("nuevo", "Opus 5.6", "accent"), right=("nuevo", "Sonnet 5.6", "teal"), stagger=1.0),
 dict(at=61, type="stats", cards=[("Mismo precio", "que los anteriores", "accent"), ("Sonnet 5.6", "por defecto en el plan gratis", "teal")], reveal=[61, 62]),
 dict(at=63, type="bars", title="Una prueba difícil de programación (FrontierCode 2.0)", items=[("Opus 5.6", 57.6, "accent", "57,6 %"), ("GPT-6.3 Astra", 44.1, "muted", "44,1 %")]),
 dict(at=64, type=H, icon="warning", kicker="OJO", text="Números de *la propia Anthropic*", size=120, sub="Y en alguna prueba, Gemini 4 Neon le gana"),
 dict(at=65, type="cube", text="Función nueva: *3D Builds*", size=80),
 dict(at=66, type="cube", text="Lo describes y lo arma *en tres dimensiones*", size=66),
 dict(at=67, type=H, icon="chat", kicker="EJEMPLO DE ANTHROPIC", text="Un *unicornio con alas* que camina", size=116),
 dict(at=68, type=H, text="La parte que *más se discute*", size=130),
 dict(at=69, type=H, icon="warning", kicker="SEGÚN ANTHROPIC", text="Lo retuvo para *reforzar protecciones*", size=110),
 dict(at=70, type="reroute", text="Ciertas preguntas van *a un modelo anterior*", size=64),
 dict(at=71, type="list", title="DÓNDE PASA", items=["*Biología*", "*Ciberseguridad*", "*Criptografía*", "Cómo *entrenar modelos* desde cero"], stagger=0.75),
 dict(at=72, type="number", value=0.1, dec=1, prefix="< ", suffix=" %", color="teal", kicker="SEGÚN ANTHROPIC", label="de las sesiones activan *ese último filtro*"),
 dict(at=73, type=H, icon="human", text="Una IA que pone límites *a la investigación sobre IA*", size=100),
 dict(at=74, type=H, text="¿Quién decide qué es *demasiado peligroso*?", size=116),
 dict(at=75, type="number", value=2, suffix="×", color="accent", kicker="HASTA EL 3 DE ENERO · PLANES PAGOS", label="*hasta el doble* de uso"),
 # ---------- 1 · GPT-ADA ----------
 dict(at=76, type="chapter", num="01", title="La IA que *diseña procesadores*"),
 dict(at=77, type=H, kicker="LUNES 21 · OPENAI", text="*Voyager*", size=200, sub="Capacidades que todavía no son públicas, para algunas empresas"),
 dict(at=78, type=H, icon="robot", kicker="EN HONOR A ADA LOVELACE", text="Su primer modelo: *GPT-Ada*", size=120),
 dict(at=79, type=H, text="La demostración *más llamativa*", size=130),
 dict(at=80, type="chip", speed=0.12, text="Un núcleo *RISC-V* de 64 bits, desde cero", size=64),
 dict(at=81, type="compare", title="La meta", left=("superar", "La referencia", "accent"), right=("sin pasarse de", "Un tamaño máximo", "muted"), stagger=1.6),
 dict(at=82, type="number", value=9, suffix=" de 10", color="teal", kicker="SEGÚN OPENAI · MÁXIMO RAZONAMIENTO", label="diseños cumplieron *todos los requisitos*"),
 dict(at=83, type="bars", title="Velocidad frente al diseño de referencia", items=[("Referencia", 1, "muted", "1×"), ("GPT-6.3 Astra", 2.1, "blue", "2,1×"), ("GPT-Ada", 5.0, "accent", "5×")]),
 dict(at=85, type="chip", boot=True, full=True, text="Arranca *Linux* y pasa la prueba de memoria", size=60),
 dict(at=86, type=H, icon="warning", kicker="IMPORTANTE", text="Todo es *en simulación*", size=140, sub="Nadie fabricó todavía ese chip"),
 dict(at=88, type=H, text="Y *no es lo único*", size=150),
 dict(at=89, type="piano", text="Fallaba *12 de 59* notas", size=60),
 dict(at=89.55, type="piano", fix=True, text="Las toca todas en *menos de 20 minutos*", size=60),
 dict(at=90, type="number", value=9.3, dec=1, prefix="−", suffix=" %", color="teal", kicker="UN DISEÑO DE MAZDA · SIMULACIÓN", label="de *resistencia al aire*"),
 dict(at=91, type="bars", title="Factura de hardware, según la estimación de OpenAI", items=[("antes", 100, "muted", "US$ 100 M"), ("con su software", 28, "teal", "US$ 28 M")]),
 dict(at=92, type=H, text="¿Por qué *no lo podemos usar*?", size=130),
 dict(at=93, type="risk", level=3, kicker="SEGÚN OPENAI · CIBERSEGURIDAD", text="Su nivel *más alto*", size=80),
 dict(at=94, type="risk", level=2, kicker="BIOLOGÍA, QUÍMICA Y AUTOMEJORA", text="Riesgo *alto*", size=80),
 dict(at=95, type="list", title="SOLO SOCIOS ELEGIDOS", items=["*AMD*", "*Shopify*", "*Epic Games*", "…y pocos más, para usos específicos"], stagger=0.6),
 dict(at=96, type="quote", text="Empezamos a propósito con un número pequeño de socios.", author="OpenAI, según Reuters (traducción)", size=70),
 dict(at=97, type=H, text="Un *cambio de época*", size=170),
 dict(at=98, type="compare", left=("antes", "Tu celular", "muted"), right=("ahora", "Pocas empresas", "accent"), stagger=1.8),
 # ---------- CIERRE ----------
 dict(at=100, type="list", title="EL PATRÓN DE LA SEMANA", items=["Diseña *chips*", "Arma objetos *en 3D*", "Entra en *hospitales* y *aulas*"], reveal=[100, 101, 101]),
 dict(at=102, type="list", title="LAS PREGUNTAS", items=["¿Quién la *controla*?", "¿Quién da *permiso*?", "¿Quién *responde*?"], stagger=0.9),
 dict(at=103, type="end", text="¿Las IA más potentes, *solo para algunas empresas*?", button="COMENTA", btn_at=3.0),
 dict(at=105, type="end", text="Suscríbete a *Pulso IA*: la IA que importa, con datos y sin humo", button="SUSCRÍBETE"),
 dict(at=107, type=H, text="Felices fiestas: nos vemos *en el próximo*", size=110),
]

SHORTS = [dict(name="short1_gptada", title="Diseñó un procesador", sents=[0, 1, 2, 3, 4])]
