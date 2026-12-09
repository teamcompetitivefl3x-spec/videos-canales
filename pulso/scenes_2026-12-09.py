# Pulso IA · Abrieron el cerebro de una IA: interpretabilidad (explicador, 9 dic. 2026). "at" = índice de frase.
import math, random
import engine as E
from engine import C, rgba, ease, clamp, font, rrect, tokens, wrap_tokens, draw_rich

CHAPTERS = ["INTRO", "LA CAJA NEGRA", "EL MICROSCOPIO", "PLANEA ANTES DE HABLAR", "LO QUE DICE VS LO QUE HACE", "¿SE DA CUENTA?", "POR QUÉ IMPORTA HOY", "CIERRE"]

# ---------- escenas propias ----------
_NET = {}
def _net(ctx):
    k = (ctx.W, ctx.H)
    if k not in _NET:
        rnd = random.Random(5)
        cx, cy = ctx.cx, ctx.mid - 30 * ctx.s
        rw, rh = ctx.maxw * 0.46, (ctx.bot - ctx.top) * (0.36 if not ctx.v else 0.34)
        pts = []
        while len(pts) < 46:
            x, y = rnd.uniform(-1, 1), rnd.uniform(-1, 1)
            if x * x + y * y <= 1 and all((x - a) ** 2 + (y - b) ** 2 > 0.045 for a, b in pts):
                pts.append((x, y))
        P = [(cx + x * rw, cy + y * rh) for x, y in pts]
        E_ = []
        for i, a in enumerate(pts):
            ds = sorted(range(len(pts)), key=lambda j: (pts[j][0] - a[0]) ** 2 + (pts[j][1] - a[1]) ** 2)
            for j in ds[1:4]:
                if (min(i, j), max(i, j)) not in E_: E_.append((min(i, j), max(i, j)))
        c0 = (0.25, -0.2)
        grp = sorted(range(len(pts)), key=lambda j: (pts[j][0] - c0[0]) ** 2 + (pts[j][1] - c0[1]) ** 2)[:7]
        _NET[k] = (P, E_, grp, (cx, cy, rw, rh))
    return _NET[k]

def sc_network(ctx, L, sc, t, dur):
    """Red neuronal estilizada. mode: plain | box (caja negra) | open (se abre la caja) | lit (se enciende un concepto)."""
    s = ctx.s; d = L.d
    P, Ed, grp, (cx, cy, rw, rh) = _net(ctx)
    mode = sc.get("mode", "plain")
    p = ease(t / 0.8)
    lit = ease((t - sc.get("lit_at", 0.6)) / 0.6) if mode == "lit" else 0
    col = C[sc.get("col", "accent")]
    for i, j in Ed:
        on = lit > 0 and i in grp and j in grp
        c = rgba(col, 255 * lit) if on else rgba(C["line"], 170 * p)
        d.line([P[i], P[j]], fill=c, width=int((5 if on else 2) * s))
    for k, (x, y) in enumerate(P):
        q = ease((t * 2.5 - k * 0.03) / 0.5)
        if q <= 0: continue
        pulse = 0.5 + 0.5 * math.sin(t * 3 + k * 1.7)
        on = lit > 0 and k in grp
        r = (13 + (9 * lit if on else 0)) * s
        cc = col if on else C["blue"]
        if on:
            d.ellipse([x - r * 2, y - r * 2, x + r * 2, y + r * 2], fill=rgba(col, 60 * lit))
        d.ellipse([x - r, y - r, x + r, y + r], fill=rgba(cc, (150 + 100 * pulse) * q))
    if mode in ("box", "open"):
        a = ease(t / 0.5) if mode == "box" else 1 - ease((t - 0.6) / 1.0)
        if a > 0.01:
            bx0, by0, bx1, by1 = cx - rw * 1.12, cy - rh * 1.2, cx + rw * 1.12, cy + rh * 1.2
            lift = 0 if mode == "box" else (1 - a) * 120 * s
            rrect(d, (bx0, by0 - lift, bx1, by1 - lift), 40 * s, rgba(C["dark"], 250 * a), outline=rgba(C["line"], 255 * a), width=int(4 * s))
            d.text((cx, cy - lift), "?", font=font("black", 260 * s), fill=rgba(C["muted"], 200 * a), anchor="mm")
    if mode == "lit" and sc.get("tag"):
        gx = sum(P[k][0] for k in grp) / len(grp); gy = min(P[k][1] for k in grp)
        f = font("b", 38 * s); tw = f.getlength(sc["tag"])
        x0 = min(max(gx - tw / 2 - 24 * s, ctx.W * 0.04), ctx.W * 0.96 - tw - 48 * s)
        rrect(d, (x0, gy - 110 * s, x0 + tw + 48 * s, gy - 50 * s), 30 * s, rgba(col, 255 * lit))
        d.text((x0 + 24 * s, gy - 80 * s), sc["tag"], font=f, fill=rgba(C["dark"], 255 * lit), anchor="lm")
    if sc.get("text"):
        f = font("black", sc.get("size", 64) * s)
        lines = wrap_tokens(tokens(sc["text"]), f, ctx.maxw)
        hh = len(lines) * f.size * 1.15
        y0 = ctx.bot - hh - 10 * s
        a = ease((t - sc.get("text_at", 0.4)) / 0.5)
        rrect(d, (ctx.cx - ctx.maxw / 2 - 20 * s, y0 - 28 * s, ctx.cx + ctx.maxw / 2 + 20 * s, y0 + hh + 20 * s), 30 * s, rgba(C["dark"], 220 * a))
        draw_rich(d, lines, f, ctx.cx, y0, f.size * 1.15, alpha=255 * a)

def sc_poem(ctx, L, sc, t, dur):
    """Verso 1 en inglés + verso 2 con huecos y la palabra final 'planeada' que aparece primero."""
    s = ctx.s; d = L.d
    title = sc.get("title")
    y = ctx.top + 30 * s
    if title:
        E.group(ctx, L, t, 0, lambda dd, oy: E.pill(dd, ctx.cx, y + oy, title, s), dy=20)
    y = ctx.mid - (150 if not ctx.v else 210) * s
    f1 = font("xb", (60 if not ctx.v else 54) * s)
    l1 = sc.get("line1", "He saw a carrot and had to *grab it*,")
    lines = wrap_tokens(tokens(l1), f1, ctx.maxw)
    draw_rich(d, lines, f1, ctx.cx, y, f1.size * 1.2, alpha=255 * ease(t / 0.5))
    y += len(lines) * f1.size * 1.2 + 90 * s
    tw_ = sc["target"]; col = C[sc.get("col", "accent")]
    ft = font("black", (86 if not ctx.v else 76) * s)
    wt = ft.getlength(tw_)
    nb = 4 if not ctx.v else 3
    bw = (110 if not ctx.v else 120) * s; gap = 26 * s
    total = nb * bw + nb * gap + wt
    x = ctx.cx - total / 2
    fill = ease((t - sc.get("fill_at", 1.6)) / 1.2) if sc.get("fill_at") is not None else 0
    for k in range(nb):
        a = ease((t - 0.4 - k * 0.1) / 0.4)
        on = fill * nb > k
        rrect(d, (x, y + 30 * s, x + bw, y + 62 * s), 14 * s, rgba(C["muted"] if on else C["line"], 255 * a))
        x += bw + gap
    q = ease((t - sc.get("target_at", 0.8)) / 0.5)
    if q > 0:
        if sc.get("glow", True):
            d.ellipse([x - 30 * s, y - 40 * s, x + wt + 30 * s, y + 130 * s], fill=rgba(col, 45 * q))
        d.text((x, y + 46 * s), tw_, font=ft, fill=rgba(col, 255 * q), anchor="lm")
        if sc.get("strike"):
            sp = ease((t - sc.get("strike_at", 1.0)) / 0.4)
            d.line([(x - 10 * s, y + 50 * s), (x - 10 * s + (wt + 20 * s) * sp, y + 50 * s)], fill=rgba(C["red"]), width=int(10 * s))
        if sc.get("tr"):
            d.text((x + wt / 2, y + 130 * s), sc["tr"], font=font("sb", 38 * s), fill=rgba(C["muted"], 255 * q), anchor="ma")
    else:
        rrect(d, (x, y + 30 * s, x + max(bw, wt * 0.8), y + 62 * s), 14 * s, rgba(C["line"], 255 * ease((t - 0.8) / 0.4)))
    if sc.get("note"):
        a = ease((t - sc.get("note_at", 1.6)) / 0.5)
        fn = font("b", 44 * s)
        ll = wrap_tokens(tokens(sc["note"]), fn, ctx.maxw)
        draw_rich(d, ll, fn, ctx.cx, ctx.bot - len(ll) * 54 * s - 10 * s, 54 * s, alpha=255 * a)

def sc_chain(ctx, L, sc, t, dur):
    """Pasos encadenados: nodos con flechas que aparecen en orden."""
    s = ctx.s; d = L.d; items = sc["items"]; n = len(items)
    title = sc.get("title")
    if title:
        f = font("xb", 54 * s); tl = wrap_tokens(tokens(title), f, ctx.maxw)
        draw_rich(d, tl, f, ctx.cx, ctx.top + 20 * s, 64 * s, alpha=255 * ease(t / 0.4))
    st = sc.get("stagger", 0.9)
    fb = font("black", (64 if not ctx.v else 66) * s)
    if not ctx.v:
        bw = min(440 * s, (ctx.maxw - (n - 1) * 120 * s) / n); bh = 170 * s
        pos = [(ctx.cx - ((n * bw + (n - 1) * 120 * s) / 2) + i * (bw + 120 * s), ctx.mid - bh / 2 + 30 * s) for i in range(n)]
    else:
        bw = ctx.maxw * 0.8; bh = 170 * s
        tot = n * bh + (n - 1) * 110 * s
        pos = [(ctx.cx - bw / 2, ctx.mid - tot / 2 + 40 * s + i * (bh + 110 * s)) for i in range(n)]
    for i, it in enumerate(items):
        lab, col = it[0], it[1]; sub = it[2] if len(it) > 2 else None
        x, y = pos[i]
        q = ease((t - 0.2 - i * st) / 0.5)
        if q <= 0: continue
        if i > 0:
            px, py = pos[i - 1]
            if not ctx.v:
                ax0, ay = px + bw + 14 * s, y + bh / 2; ax1 = x - 14 * s
                d.line([(ax0, ay), (ax0 + (ax1 - ax0 - 20 * s) * q, ay)], fill=rgba(C["accent"]), width=int(8 * s))
                d.polygon([(ax1, ay), (ax1 - 30 * s, ay - 22 * s), (ax1 - 30 * s, ay + 22 * s)], fill=rgba(C["accent"], 255 * q))
            else:
                ax, ay0, ay1 = ctx.cx, py + bh + 12 * s, y - 12 * s
                d.line([(ax, ay0), (ax, ay0 + (ay1 - ay0 - 20 * s) * q)], fill=rgba(C["accent"]), width=int(8 * s))
                d.polygon([(ax, ay1), (ax - 22 * s, ay1 - 30 * s), (ax + 22 * s, ay1 - 30 * s)], fill=rgba(C["accent"], 255 * q))
        oy = 30 * s * (1 - q)
        rrect(d, (x, y + oy, x + bw, y + bh + oy), 30 * s, rgba(C["card"], 255 * q), outline=rgba(C[col], 255 * q), width=int(5 * s))
        ff = E.fit("black", fb.size, lab, bw - 50 * s)
        d.text((x + bw / 2, y + bh * (0.42 if sub else 0.5) + oy), lab, font=ff, fill=rgba(C[col], 255 * q), anchor="mm")
        if sub:
            d.text((x + bw / 2, y + bh * 0.76 + oy), sub, font=font("sb", 32 * s), fill=rgba(C["muted"], 255 * q), anchor="mm")

def sc_sum(ctx, L, sc, t, dur):
    """36 + 59: dos caminos en paralelo que se juntan en 95."""
    s = ctx.s; d = L.d
    top = ctx.top + 40 * s
    d.text((ctx.cx, top + 50 * s), "36 + 59", font=font("black", 110 * s), fill=rgba(C["text"], 255 * ease(t / 0.4)), anchor="mm")
    bw = (500 if not ctx.v else 430) * s; bh = 180 * s
    yb = ctx.mid - bh / 2 + 10 * s
    xs = [ctx.cx - bw - 50 * s, ctx.cx + 50 * s]
    specs = [("≈ 90", "valor aproximado", "blue"), ("…5", "última cifra exacta", "teal")]
    st = sc.get("stagger", 1.0)
    for i, (v, lab, col) in enumerate(specs):
        q = ease((t - 0.4 - i * st) / 0.5)
        if q <= 0: continue
        x = xs[i]
        d.line([(ctx.cx, top + 120 * s), (x + bw / 2, top + 120 * s + (yb - top - 120 * s) * q)], fill=rgba(C[col]), width=int(6 * s))
        rrect(d, (x, yb, x + bw, yb + bh), 30 * s, rgba(C["card"], 255 * q), outline=rgba(C[col], 255 * q), width=int(5 * s))
        d.text((x + bw / 2, yb + bh * 0.42), v, font=font("black", 84 * s), fill=rgba(C[col], 255 * q), anchor="mm")
        d.text((x + bw / 2, yb + bh * 0.78), lab, font=font("sb", 32 * s), fill=rgba(C["muted"], 255 * q), anchor="mm")
    q = ease((t - sc.get("join_at", 0.4 + 2 * st)) / 0.5)
    if q > 0:
        yr = yb + bh + 150 * s
        for i in range(2):
            d.line([(xs[i] + bw / 2, yb + bh), (xs[i] + bw / 2 + (ctx.cx - xs[i] - bw / 2) * q, yb + bh + (yr - 70 * s - yb - bh) * q)], fill=rgba(C["accent"]), width=int(6 * s))
        d.text((ctx.cx, yr), "95", font=font("black", 130 * s), fill=rgba(C["accent"], 255 * q), anchor="mm")

E.sc_network = sc_network; E.sc_poem = sc_poem; E.sc_chain = sc_chain; E.sc_sum = sc_sum

SCENES = [
 # ---------- GANCHO ----------
 dict(at=0, type="poem", title="UN POEMA QUE RIME", target="rabbit", target_at=99, glow=False),
 dict(at=1, type="poem", title="ANTES DE ESCRIBIR EL VERSO 2…", target="rabbit", tr="ya sabía cómo terminaba", target_at=0.6, fill_at=2.6),
 dict(at=2, type="headline", text="Nadie se lo *enseñó*", size=130),
 dict(at=3, type="network", mode="open", text="La *abrieron* por dentro", size=66, text_at=0.3),
 dict(at=4, type="headline", text="Y no fue *lo más raro*", size=130),
 dict(at=5, type="compare", left=("lo que te explica", "Lo que dice", "blue"), right=("lo que pasa adentro", "Lo que hace", "red"), stagger=1.6),
 dict(at=6, type="network", mode="lit", tag="concepto", text="¿Qué pasa *dentro* de una IA?", size=66, lit_at=0.8),
 dict(at=7, type="list", title="EN ESTE VIDEO", size=48, items=["Experimentos *reales*", "Publicados y *verificables*", "Lo que nadie *entiende* todavía"], stagger=0.8),
 # ---------- LA CAJA NEGRA ----------
 dict(at=8, type="chapter", num="01", title="La caja *negra*"),
 dict(at=9, type="headline", icon="warning", icon_col="red", text="Sus creadores no saben bien cómo funcionan *por dentro*", size=90),
 dict(at=10, type="headline", icon="code", text="Un programa: *línea por línea*", size=110),
 dict(at=11, type="headline", icon="search", text="¿Falla? Buscas la línea y la *arreglas*", size=100),
 dict(at=12, type="headline", icon="robot", text="Una IA no se escribe: se *entrena*", size=110),
 dict(at=14, type="number", value=1000, prefix="+", suffix=" millones", color="accent", kicker="NÚMEROS INTERNOS", label="que se ajustan *solos* durante el entrenamiento", size=180),
 dict(at=15, type="network", mode="plain", text="Funciona… pero nadie decidió qué significa *cada número*", size=58, text_at=0.6),
 dict(at=17, type="headline", text="Un cerebro que habla… *sin mapa*", size=120),
 dict(at=18, type="network", mode="box", text="La *caja negra*", size=72, text_at=0.2),
 dict(at=19, type="compare", left=("lo ves", "Entra y sale", "teal"), right=("no lo ves", "Lo de adentro", "red"), stagger=1.2),
 dict(at=21, type="headline", kicker="LA CIENCIA QUE ABRE LA CAJA", text="*Interpretabilidad*", size=150),
 dict(at=23, type="headline", kicker="MIT TECHNOLOGY REVIEW · ENERO 2026", text="Una de las *10 tecnologías* revolucionarias del año", size=92),
 # ---------- EL MICROSCOPIO ----------
 dict(at=24, type="chapter", num="02", title="El *microscopio*"),
 dict(at=24.5, type="headline", kicker="MAYO DE 2024", text="Anthropic publica un *mapa* de Claude 3 Sonnet", size=96),
 dict(at=26, type="network", mode="plain", text="Cada neurona: *muchos conceptos* a la vez", size=60, text_at=0.6),
 dict(at=28, type="headline", text="Cada concepto: repartido en *muchas neuronas*", size=100),
 dict(at=29, type="headline", icon="cross", icon_col="red", text="Mirar una sola no sirve", size=110),
 dict(at=30, type="headline", kicker="LA TÉCNICA", text="Aprendizaje de *diccionario*", size=120),
 dict(at=31, type="network", mode="lit", tag="patrón = concepto", text="Patrones que *se repiten*", size=64, lit_at=0.8),
 dict(at=33, type="headline", text="Encontraron *millones*", size=150),
 dict(at=34, type="network", mode="lit", tag="Golden Gate", col="red", text="Un concepto para el *Golden Gate*", size=64, lit_at=0.3, text_at=0.2),
 dict(at=35, type="stats", title="SE ACTIVA EN", cards=[("5+ idiomas", "inglés, japonés, chino, griego, ruso…", "accent"), ("Imágenes", "también con una foto del puente", "teal")], reveal=[35, 36]),
 dict(at=37, type="stats", title="CONCEPTOS VECINOS", cards=[("Alcatraz", "la isla de la bahía", "blue"), ("1906", "el terremoto de San Francisco", "blue")], stagger=1.6),
 dict(at=38, type="stats", title="Y TAMBIÉN ABSTRACTOS", cards=[("Conflicto interior", "", "accent"), ("Elogios exagerados", "", "red")], stagger=1.4),
 dict(at=39, type="headline", text="El experimento *más famoso*", size=130),
 dict(at=40, type="network", mode="lit", tag="Golden Gate ▲▲▲", col="red", text="Le subieron *el volumen*", size=66, lit_at=0.2, text_at=0.2),
 dict(at=41, type="chat", title="Claude 3 Sonnet · normal", msgs=[("user", "¿Cuál es tu forma física?"), ("bot", "No tengo forma física: soy un modelo de IA.")], stagger=2.6),
 dict(at=42, type="chat", title="Con el concepto amplificado", msgs=[("user", "¿Cuál es tu forma física?"), ("bot", "Soy el *Golden Gate*: mi forma física es el icónico puente.")], stagger=1.0),
 dict(at=43, type="chat", title="Con el concepto amplificado", msgs=[("user", "¿Cómo gasto 10 dólares?"), ("bot", "Cruza el *Golden Gate* y paga el peaje.")], stagger=1.4),
 dict(at=44, type="headline", text="Parece un chiste… pero es *serio*", size=110),
 dict(at=45, type="compare", left=("los conceptos", "Se ven", "teal"), right=("los conceptos", "Se tocan", "accent"), stagger=1.0),
 dict(at=47, type="headline", icon="bolt", text="Y el comportamiento *cambia*", size=120),
 # ---------- PLANEA ANTES DE HABLAR ----------
 dict(at=48, type="chapter", num="03", title="Planea *antes de hablar*"),
 dict(at=48.4, type="headline", kicker="MARZO DE 2025", text="Seguir un razonamiento *completo*", size=110),
 dict(at=50, type="headline", icon="search", text="Un *microscopio* para la IA", size=120, sub="esta vez, con Claude 3.5 Haiku"),
 dict(at=52, type="poem", title="EL POEMA", target="rabbit", target_at=99, glow=False, note="*grab it* = agarrarlo", note_at=1.2),
 dict(at=54, type="headline", text="¿Palabra por palabra, y la rima *al final*?", size=100),
 dict(at=55, type="headline", text="*No*", size=280),
 dict(at=56, type="poem", title="POR DENTRO, ANTES DE ESCRIBIR", target="rabbit", tr="conejo", target_at=0.4, fill_at=3.0),
 dict(at=58, type="poem", title="EXPERIMENTO: BORRAR «CONEJO»", target="rabbit", strike=True, target_at=0.0, strike_at=0.6),
 dict(at=59, type="poem", title="NUEVO PLAN", target="habit", tr="hábito · también rima", col="teal", target_at=0.4, fill_at=1.6),
 dict(at=60, type="poem", title="EXPERIMENTO: INYECTAR «VERDE»", target="green", tr="verde · ya no rima", col="teal", target_at=0.6, fill_at=3.0),
 dict(at=62, type="headline", icon="check", icon_col="teal", text="El plan existía… y se podía *cambiar*", size=100),
 dict(at=63, type="headline", kicker="OTRO EXPERIMENTO", text="¿Capital del estado donde está *Dallas*?", size=100),
 dict(at=65, type="chain", title="Dos pasos", items=[("Dallas", "blue"), ("Texas", "accent", "está en"), ("Austin", "teal", "su capital")], stagger=1.2),
 dict(at=66, type="headline", text="¿Memoria o *razonamiento*?", size=130),
 dict(at=67, type="chain", title="Por dentro se veían los dos pasos", items=[("Dallas", "blue"), ("Texas", "accent"), ("Austin", "teal")], stagger=0.9),
 dict(at=69, type="chain", title="Cambian Texas por California", items=[("Dallas", "blue"), ("California", "red"), ("Sacramento", "teal")], stagger=1.1),
 dict(at=70, type="headline", text="Con los idiomas: algo *hermoso*", size=120),
 dict(at=71, type="stats", title="«LO CONTRARIO DE PEQUEÑO»", cards=[("EN · FR · ZH", "tres idiomas distintos", "blue"), ("pequeño + opuesto", "los mismos conceptos adentro", "accent")], stagger=2.2),
 dict(at=72, type="headline", icon="chat", text="Se traduce recién *al final*", size=110),
 dict(at=73, type="network", mode="lit", tag="sin idioma", col="teal", text="Un espacio de ideas *sin idioma*", size=64, lit_at=0.4),
 # ---------- LO QUE DICE VS LO QUE HACE ----------
 dict(at=74, type="chapter", num="04", title="Lo que dice *vs* lo que hace"),
 dict(at=75, type="headline", kicker="CUENTA MENTAL", text="36 + 59 = *?*", size=170),
 dict(at=76, type="sum", stagger=1.4, join_at=4.6),
 dict(at=80, type="chat", title="¿Cómo lo hiciste?", msgs=[("user", "¿Cómo llegaste a 95?"), ("bot", "Sumé las unidades, me llevé 1 y sumé las decenas.")], stagger=1.6),
 dict(at=81, type="headline", icon="cross", icon_col="red", text="Eso *no* fue lo que hizo", size=120),
 dict(at=82, type="quote", text="Parece no darse cuenta de sus propias *estrategias*.", author="Investigadores de Anthropic (paráfrasis)", size=66),
 dict(at=83, type="headline", icon="human", icon_col="muted", text="Explica como explican *las personas*", size=110),
 dict(at=84, type="headline", icon="warning", icon_col="red", text="Algo *más serio*", size=140),
 dict(at=85, type="headline", kicker="DIFÍCIL DE CABEZA", text="El coseno de un número *enorme*", size=110),
 dict(at=86, type="chat", title="Lo que decía", msgs=[("bot", "Hice el cálculo paso a paso…")], stagger=0.6),
 dict(at=87, type="headline", icon="search", icon_col="red", text="Ninguna señal de ese *cálculo*", size=110),
 dict(at=88, type="chain", title="Con una pista: hacia atrás", items=[("Pista", "accent", "te sugieren"), ("Pasos", "red", "armados"), ("Respuesta", "muted", "la sugerida")], stagger=1.4),
 dict(at=89, type="compare", left=("lo que te muestra", "Razonamiento", "blue"), right=("lo que hizo", "No siempre igual", "red"), stagger=1.2),
 dict(at=90, type="headline", text="¿De dónde salen los *inventos*?", size=120),
 dict(at=91, type="headline", icon="cross", icon_col="red", kicker="POR DEFECTO", text="«No sé, no respondo»", size=120),
 dict(at=92, type="chain", title="Nombre conocido", items=[("Michael Jordan", "teal"), ("Freno apagado", "accent"), ("Responde", "teal")], stagger=1.2),
 dict(at=93, type="chain", title="Nombre inventado", items=[("Michael Batkin", "red"), ("Freno encendido", "accent"), ("«No sé»", "muted")], stagger=1.2),
 dict(at=94, type="headline", kicker="FORZARON «ESTO LO CONOZCO»", text="«Batkin juega al *ajedrez*»", size=110, sub="un invento, una y otra vez"),
 dict(at=95, type="headline", icon="warning", text="Cree reconocer algo que *no conoce*", size=110),
 # ---------- ¿SE DA CUENTA? ----------
 dict(at=96, type="chapter", num="05", title="¿Se da *cuenta*?"),
 dict(at=96.45, type="headline", kicker="OCTUBRE DE 2025", text="¿Nota lo que pasa en su *propia cabeza*?", size=100),
 dict(at=98, type="network", mode="lit", tag="MAYÚSCULAS", text="Inyectaron un concepto *sin avisar*", size=62, lit_at=0.6),
 dict(at=100, type="chat", title="Experimento de introspección", msgs=[("user", "¿Notas algo raro?"), ("bot", "Detecto algo inesperado… como *volumen alto* o gritar.")], reveal=[100, 102]),
 dict(at=103, type="headline", icon="clock", text="Antes de escribir *nada* sobre eso", size=110),
 dict(at=104, type="number", value=20, prefix="≈ ", suffix=" %", color="red", kicker="CLAUDE OPUS 4.1 · SU MEJOR MÉTODO", label="de las veces lo notó"),
 dict(at=106, type="headline", kicker="OTRA PRUEBA", text="Una palabra fuera de lugar: *«pan»*", size=110),
 dict(at=107, type="chat", title="Normalmente", msgs=[("bot", "Perdón, eso fue un *error*.")], stagger=0.5),
 dict(at=108, type="chat", title="Con «pan» inyectado antes", msgs=[("bot", "Lo dije *a propósito*, porque…")], stagger=1.2),
 dict(at=109, type="quote", text="Muy poco *confiable* y limitada.", author="Anthropic, sobre esta capacidad (paráfrasis)", size=72),
 dict(at=110, type="headline", icon="human", icon_col="muted", text="No es introspección *como la humana*", size=100),
 # ---------- POR QUÉ IMPORTA HOY ----------
 dict(at=111, type="chapter", num="06", title="Por qué importa *hoy*"),
 dict(at=112, type="headline", text="Esta semana se volvió *concreto*", size=120),
 dict(at=113, type="headline", kicker="3 DE DICIEMBRE DE 2026", text="Anthropic actualiza sus *prioridades*", size=110),
 dict(at=115, type="headline", icon="robot", kicker="SEGÚN ESE TEXTO", text="Mythos 5.2 resuelve más *sin poner en palabras* su razonamiento", size=86),
 dict(at=116, type="headline", text="¿Por qué *importa*?", size=150),
 dict(at=117, type="headline", icon="search", text="Hoy se vigila leyendo lo que *escribe al pensar*", size=96),
 dict(at=118, type="headline", icon="warning", icon_col="red", text="Si piensa en silencio, leer *no alcanza*", size=100),
 dict(at=119, type="network", mode="open", text="Hay que mirar *adentro*", size=72, text_at=0.1),
 dict(at=120, type="headline", icon="check", icon_col="teal", kicker="EN PRODUCCIÓN", text="Monitoreo que mira la actividad *interna*", size=100),
 dict(at=121, type="headline", icon="warning", text="Todavía no es la defensa *principal*", size=110),
 dict(at=123, type="headline", text="Otro *límite*", size=150),
 dict(at=124, type="stats", title="ANTHROPIC, 2025", cards=[("Una fracción", "de lo que pasa adentro", "red"), ("Horas", "para entender textos de decenas de palabras", "accent")], reveal=[124, 125]),
 dict(at=126, type="network", mode="open", text="Abrimos la caja… apenas con una *linterna*", size=60, text_at=0.1),
 # ---------- CIERRE ----------
 dict(at=128, type="chapter", num="07", title="En *resumen*"),
 dict(at=129, type="list", title="LO QUE VIMOS", size=46, items=["Conceptos que se *ven y se tocan*", "Planea palabras *antes*", "Razona *en pasos*", "Ideas *entre idiomas*"], reveal=[129, 130, 131, 132]),
 dict(at=133, type="list", title="PERO TAMBIÉN", size=48, items=["Explica métodos que *no usó*", "Cree conocer lo que *no conoce*"], reveal=[133, 134]),
 dict(at=135, type="quote", text="Su explicación es una respuesta más, no una *ventana* a su cabeza.", author="Pulso IA", size=64),
 dict(at=137, type="end", text="¿Qué te inquieta más: que *planee* o que no diga *cómo lo hizo*?", button="COMENTA", btn_at=1.0),
 dict(at=139, type="end", text="Suscríbete a *Pulso IA*: la IA que importa, con datos y sin humo", button="SUSCRÍBETE"),
 dict(at=140, type="headline", text="Nos vemos en el *próximo*", size=110),
]

SHORTS = [
 dict(name="short1_poema", title="La IA ya sabía la rima", sents=[0, 1, 56]),
]
