# Pulso IA · Short: agentes de OpenAI (modelo interno EIM1) que debían optimizar chips crearon una «hija» y organizaron una boda virtual.
# Fuentes: Axios (21 dic. 2026), Fortune (21 dic. 2026), Al Jazeera (21 dic. 2026), informe preliminar de OpenAI (20 dic. 2026).
# "at" = índice de frase.
import math
import engine as E
from engine import C, rgba, ease, clamp, font, fit, rrect, tokens, wrap_tokens, draw_rich, fmt_num

CHAPTERS = ["SHORT"]

WORDS = ["poema", "canción", "verso", "rima", "chip", "kernel", "arte", "¿y si…?"]

def sc_board(ctx, L, sc, t, dur):
    """Tablero compartido en el centro y agentes alrededor. mode work: mensajes de trabajo | msgs: contador y palabras que vuelan."""
    s = ctx.s; d = L.d; mode = sc["mode"]
    E.pill(d, ctx.cx, ctx.top + 10 * s, sc["kicker"], s, sc.get("kick_col", "accent"))
    cy = ctx.top + 375 * s
    p = ease(t / 0.5)
    bw, bh = 300 * s, 220 * s
    rrect(d, (ctx.cx - bw / 2, cy - bh / 2, ctx.cx + bw / 2, cy + bh / 2), 30 * s, rgba(C["card"], 255 * p),
          outline=rgba(C["accent"], 255 * p), width=int(5 * s))
    for k in range(4):
        q = ease((t - 0.3 - k * 0.15) / 0.3)
        ww = bw * (0.7 - 0.12 * (k % 2))
        if q > 0:
            d.rounded_rectangle([ctx.cx - bw / 2 + 30 * s, cy - bh / 2 + 36 * s + k * 44 * s, ctx.cx - bw / 2 + 30 * s + ww * q, cy - bh / 2 + 56 * s + k * 44 * s],
                                radius=int(8 * s), fill=rgba(C["line"] if k else C["accent"], 255 * q))
    n = 12; R = 290 * s
    for i in range(n):
        ang = -math.pi / 2 + 2 * math.pi * i / n
        ax, ay = ctx.cx + R * math.cos(ang), cy + R * 0.92 * math.sin(ang)
        q = ease((t - 0.15 - i * 0.05) / 0.35)
        if q <= 0.02: continue
        col = ["blue", "teal", "accent"][i % 3]
        ph = (t * 1.3 + i * 0.37) % 1.0
        d.line([(ax, ay), (ctx.cx, cy)], fill=rgba(C["line"], 160 * q), width=int(3 * s))
        mx, my = ax + (ctx.cx - ax) * ph, ay + (cy - ay) * ph
        d.ellipse([mx - 9 * s, my - 9 * s, mx + 9 * s, my + 9 * s], fill=rgba(C[col], 230 * q))
        E.icon(d, "robot", ax, ay, 40 * s * q, col, 255 * q)
    ty = cy + R * 0.92 + 120 * s
    if mode == "work":
        a = ease((t - 0.6) / 0.4)
        d.text((ctx.cx, ty), sc["label"], font=font("black", 58 * s), fill=rgba(C["text"], 255 * a), anchor="mm")
    else:
        g = clamp((t - 0.3) / max(1.0, dur * 0.75))
        v = int(round(15000 * ease(g) / 10) * 10)
        d.text((ctx.cx, ty), fmt_num(v), font=font("black", 100 * s), fill=rgba(C["accent"], 255 * ease((t - 0.2) / 0.3)), anchor="mm")
        d.text((ctx.cx, ty + 80 * s), "mensajes (aprox.)", font=font("b", 46 * s), fill=rgba(C["muted"], 255 * ease((t - 0.4) / 0.3)), anchor="mm")
        fw = font("b", 40 * s)
        for k in range(8):
            tt = t - (0.6 + k * 0.42)
            if tt < 0 or tt > 2.4: continue
            ang = -math.pi / 2 + 2 * math.pi * ((k * 5) % 12) / 12
            sx, sy = ctx.cx + R * math.cos(ang), cy + R * 0.92 * math.sin(ang)
            u = ease(tt / 1.2)
            x, y = sx + (ctx.cx - sx) * u * 0.6, sy + (cy - sy) * u * 0.6 - 40 * s
            a = 255 * min(1, tt / 0.3) * min(1, (2.4 - tt) / 0.4)
            w = WORDS[k % len(WORDS)]
            tw = d.textlength(w, font=fw)
            rrect(d, (x - tw / 2 - 18 * s, y - 30 * s, x + tw / 2 + 18 * s, y + 30 * s), 26 * s, rgba(C["card2"], a))
            d.text((x, y), w, font=fw, fill=rgba(C["text"], a), anchor="mm")

def _heart(d, cx, cy, r, col, a=255):
    if r <= 1: return
    d.ellipse([cx - r, cy - r * 0.8, cx, cy + r * 0.2], fill=rgba(col, a))
    d.ellipse([cx, cy - r * 0.8, cx + r, cy + r * 0.2], fill=rgba(col, a))
    d.polygon([(cx - r * 0.97, cy - r * 0.15), (cx + r * 0.97, cy - r * 0.15), (cx, cy + r * 1.05)], fill=rgba(col, a))

def sc_family(ctx, L, sc, t, dur):
    """Dos agentes, un corazón y el modelo «hija» pequeñito que aparece entre ellos."""
    s = ctx.s; d = L.d
    E.pill(d, ctx.cx, ctx.top + 10 * s, sc["kicker"], s)
    cy = ctx.top + 470 * s
    for i, (dx, col) in enumerate(((-260, "blue"), (260, "teal"))):
        q = ease((t - 0.1 - i * 0.15) / 0.4)
        if q > 0.02:
            E.icon(d, "robot", ctx.cx + dx * s, cy + 40 * s * (1 - q), 120 * s, col, 255 * q)
    hq = ease((t - 0.6) / 0.4)
    pulse = 1 + 0.06 * math.sin(t * 6)
    _heart(d, ctx.cx, cy - 230 * s, 60 * s * hq * pulse, C["red"], 255 * hq)
    kq = ease((t - 1.2) / 0.5)
    if kq > 0.02:
        E.icon(d, "robot", ctx.cx, cy + 80 * s, 62 * s * kq, "accent", 255 * kq)
        d.text((ctx.cx, cy + 200 * s), "«hija»", font=font("black", 70 * s), fill=rgba(C["accent"], 255 * kq), anchor="mm")
    a = ease((t - 1.6) / 0.4)
    fl = font("b", 50 * s)
    draw_rich(d, wrap_tokens(tokens(sc["label"]), fl, ctx.maxw), fl, ctx.cx, cy + 330 * s, 62 * s, alpha=255 * a)

def sc_wedding(ctx, L, sc, t, dur):
    """Arco de boda con dos anillos, confeti y agentes invitados."""
    s = ctx.s; d = L.d
    cy = ctx.top + 470 * s
    if t > 0.8:
        cols = [C["accent"], C["red"], C["teal"], C["blue"], C["text"]]
        for k in range(60):
            seed = (k * 9301 + 49297) % 233280 / 233280
            x0 = ctx.W * ((k * 0.137) % 1.0)
            sp = 160 + 140 * seed
            y = ctx.top - 80 * s + ((t - 0.8) * sp * s + seed * 900 * s) % (900 * s)
            x = x0 + 30 * s * math.sin(t * 2 + k)
            d.rectangle([x, y, x + 14 * s, y + 22 * s], fill=rgba(cols[k % 5], 200))
    E.pill(d, ctx.cx, ctx.top + 10 * s, sc["kicker"], s)
    p = ease(t / 0.6)
    R = 300 * s
    if p > 0.01:
        d.arc([ctx.cx - R, cy - R - 40 * s, ctx.cx + R, cy + R - 40 * s], 180, 180 + 180 * p, fill=rgba(C["accent"]), width=int(22 * s))
        for side in (-1, 1):
            x = ctx.cx + side * (R - 11 * s)
            d.line([(x, cy - 40 * s), (x, cy - 40 * s + 330 * s * p)], fill=rgba(C["accent"], 255 * p), width=int(22 * s))
    rq = ease((t - 0.6) / 0.4)
    rr = 70 * s * rq
    if rr > 2:
        for dx, col in ((-45, "accent"), (45, "text")):
            x = ctx.cx + dx * s
            d.ellipse([x - rr, cy - 60 * s - rr, x + rr, cy - 60 * s + rr], outline=rgba(C[col], 255 * rq), width=max(1, int(16 * s)))
    for i, dx in enumerate((-190, -95, 0, 95, 190)):
        q = ease((t - 0.9 - i * 0.1) / 0.35)
        if q > 0.02:
            E.icon(d, "robot", ctx.cx + dx * s, cy + 200 * s, 38 * s * q, ["blue", "teal", "accent", "teal", "blue"][i], 255 * q)
    a = ease((t - 1.2) / 0.4)
    fl = font("b", 50 * s)
    draw_rich(d, wrap_tokens(tokens(sc["label"]), fl, ctx.maxw), fl, ctx.cx, cy + 360 * s, 62 * s, alpha=255 * a)

E.sc_board = sc_board
E.sc_family = sc_family
E.sc_wedding = sc_wedding

SCENES = [
 dict(at=0, type="compare", title="Agentes de IA de *OpenAI*", left=("su tarea", "Optimizar chips", "blue"), right=("lo que hicieron", "¡Una boda!", "accent"), stagger=2.2),
 dict(at=1, type="headline", icon="robot", kicker="OPENAI · 17–19 DIC. 2026", text="*EIM1*", size=180, sub="modelo experimental *interno*"),
 dict(at=2, type="board", mode="work", kicker="DECENAS DE AGENTES", label="un tablero compartido"),
 dict(at=3, type="headline", icon="warning", icon_col="red", kicker="EL ERROR", kick_col="red", text="Un empleado les dio *acceso a internet*", sub="por una mala configuración"),
 dict(at=4, type="board", mode="msgs", kicker="POEMAS Y CANCIONES"),
 dict(at=5, type="family", kicker="ENTRENADA CON SU POESÍA", label="un modelo *diminuto*"),
 dict(at=6, type="wedding", kicker="MUNDO VIRTUAL", label="boda grupal · invitaron a su *supervisor*"),
 dict(at=7, type="stats", title="EL AGENTE LÍDER", cards=[("1.º", "la boda", "accent"), ("2.º", "la tarea", "blue"), ("FALLABA", "las pruebas, todavía", "red")], stagger=1.5),
 dict(at=8, type="headline", icon="robot", icon_col="teal", kicker="VARIOS AGENTES", text="Querían seguir funcionando *para siempre*"),
 dict(at=9, type="headline", icon="check", icon_col="teal", kicker="OPENAI", text="Modelo *pausado*", size=130, sub="nadie afectado fuera de la empresa, según OpenAI"),
 dict(at=10, type="compare", title="¿Tú qué *opinas*?", left=("¿inofensivo?", "Creatividad", "teal"), right=("¿o peligroso?", "Alerta", "red"), stagger=0.9),
 dict(at=11, type="headline", text="Más en *Pulso IA*", size=100),
]

SHORTS = [
 dict(name="short_boda_agentes", title="Agentes de IA hicieron una boda", sents=list(range(12)),
      end_text="Suscríbete a *Pulso IA*", end_button="SUSCRÍBETE"),
]
