# Pulso IA · Por qué la IA no sabe cuántas R tiene «strawberry» (explicador, 25 dic. 2026). "at" = índice de frase.
# Tokens e IDs reales medidos con los vocabularios públicos de OpenAI (gpt2, cl100k_base, o200k_base) vía el paquete npm gpt-tokenizer.
import math, random
import engine as E
from PIL import Image, ImageDraw
from engine import C, rgba, ease, ease_io, clamp, font, rrect, tokens, wrap_tokens, draw_rich

CHAPTERS = ["INTRO", "LA PREGUNTA", "LO QUE VE LA IA", "LA PALABRA FANTASMA", "EL IMPUESTO DEL ESPAÑOL", "EL GIRO", "¿SIN TOKENS?", "QUÉ HACER CON ESTO", "CIERRE"]
PAL = ["blue", "teal", "accent", "red"]

def caption(ctx, L, sc, t, size=60):
    if not sc.get("text"): return ctx.bot
    s = ctx.s; f = font("black", sc.get("size", size) * s); ln = wrap_tokens(tokens(sc["text"]), f, ctx.maxw)
    h = len(ln) * f.size * 1.15; y = ctx.bot - h
    draw_rich(L.d, ln, f, ctx.cx, y, f.size * 1.15, alpha=255 * ease((t - sc.get("text_at", 0.3)) / 0.5))
    return y

def chip(d, x, y, txt, f, col, a, s, h=None, sub=None, glitch=0.0):
    """Ficha de token. x,y = esquina superior izquierda; el espacio inicial se muestra como ␣."""
    show = txt.replace(" ", "␣")
    w = d.textlength(show, font=f) + 44 * s; h = h or f.size * 1.6
    rrect(d, (x, y, x + w, y + h), 18 * s, rgba(tuple(int(v * .28) for v in C[col]), 235 * a), outline=rgba(C[col], 255 * a), width=int(4 * s))
    if glitch > 0:
        for dx, cc in ((-6, "red"), (6, "blue")):
            d.text((x + w / 2 + dx * s * glitch, y + h / 2), show, font=f, fill=rgba(C[cc], 170 * a), anchor="mm")
    d.text((x + w / 2, y + h / 2), show, font=f, fill=rgba(C["text"], 255 * a), anchor="mm")
    if sub is not None:
        d.text((x + w / 2, y + h + 34 * s), str(sub), font=font("m", max(30 * s, f.size * .5)), fill=rgba(C["muted"], 255 * a), anchor="mm")
    return w

def sc_tokens(ctx, L, sc, t, dur):
    """Filas de tokens. rows: [(etiqueta, [tokens], cuenta)]; step: segundos entre fichas; ids: textos debajo de cada ficha."""
    s = ctx.s; d = L.d; yb = caption(ctx, L, sc, t); rows = sc["rows"]; fs = sc.get("fs", 62) * s; f = font("b", fs)
    title = sc.get("title")
    if title:
        ft = font("xb", 54 * s); draw_rich(d, wrap_tokens(tokens(title), ft, ctx.maxw), ft, ctx.cx, ctx.top, 64 * s, alpha=255 * ease(t / .4))
    gap = 14 * s; h = fs * 1.6; has_lab = any(r[0] for r in rows); has_cnt = any(r[2] for r in rows)
    lab_w = 250 * s if has_lab else 0; cnt_w = 170 * s if has_cnt else 0
    maxw = ctx.maxw - lab_w - cnt_w
    lay = []
    for lab, toks, cnt in rows:
        lines, cur, cw = [], [], 0
        for tk in toks:
            w = d.textlength(tk.replace(" ", "␣"), font=f) + 44 * s
            if cur and cw + w > maxw: lines.append(cur); cur, cw = [], 0
            cur.append((tk, w)); cw += w + gap
        lines.append(cur); lay.append(lines)
    extra = 70 * s if sc.get("ids") else 0; lh = h + 22 * s + extra
    tot = sum(len(ls) * lh for ls in lay) + 60 * s * (len(rows) - 1)
    top = ctx.top + (100 * s if title else 0); y = top + max(0, (yb - top - tot) / 2)
    k = 0; t0 = sc.get("t0", .2); step = sc.get("step", .18); hl = sc.get("hl", {})
    left = ctx.cx - ctx.maxw / 2 + lab_w
    for ri, ((lab, toks, cnt), lines) in enumerate(zip(rows, lay)):
        y_row = y; k_row = k
        if lab:
            d.text((ctx.cx - ctx.maxw / 2, y + h / 2), lab, font=font("xb", 44 * s), fill=rgba(C["muted"], 255 * ease((t - t0 - k * step + .2) / .4)), anchor="lm")
        for ln in lines:
            lw = sum(w for _, w in ln) + gap * (len(ln) - 1)
            x = left + (maxw - lw) / 2 if (has_lab or has_cnt) else ctx.cx - lw / 2
            for tk, w in ln:
                q = ease((t - t0 - k * step) / .3)
                if q > 0:
                    col = hl.get(k, PAL[k % 4] if sc.get("color", True) else "blue")
                    chip(d, x, y + (1 - q) * 30 * s, tk, f, col, q, s, h, sc["ids"][k] if sc.get("ids") else None,
                         glitch=sc.get("glitch", 0) * (0.5 + 0.5 * math.sin(t * 23 + k)))
                x += w + gap; k += 1
            y += lh
        if cnt:
            q = ease((t - t0 - k * step - .1) / .4)
            cy = y_row + (len(lines) * lh - 22 * s - extra) / 2
            cc = sc.get("cnt_col", "accent"); cc = cc[ri] if isinstance(cc, list) else cc
            d.text((ctx.cx + ctx.maxw / 2, cy), cnt, font=font("black", 96 * s), fill=rgba(C[cc], 255 * q), anchor="rm")
        y += 60 * s

def sc_letters(ctx, L, sc, t, dur):
    """Palabra letra por letra, con la letra buscada resaltada y un contador."""
    s = ctx.s; d = L.d; yb = caption(ctx, L, sc, t); word = sc["word"]; tgt = sc.get("letter", "r"); n = len(word)
    cell = min(ctx.maxw / n, 160 * s); x0 = ctx.cx - n * cell / 2; cy = (ctx.top + yb) / 2 - (60 * s if sc.get("counter", True) else 0)
    hl_at = sc.get("hl_at", 1.0); pos = [j for j, c in enumerate(word) if c == tgt]
    for i, ch in enumerate(word):
        q = ease((t - .1 - i * sc.get('lstep', .07)) / .3)
        if q <= 0: continue
        g = ease((t - hl_at - pos.index(i) * sc.get('gap', .45)) / .3) if i in pos else 0
        x = x0 + i * cell
        rrect(d, (x + 6 * s, cy - cell * .62, x + cell - 6 * s, cy + cell * .62), 20 * s, rgba(C["accent"] if g > .5 else C["card"], 255 * q), outline=rgba(C["line"], 255 * q), width=int(3 * s))
        d.text((x + cell / 2, cy), ch.upper(), font=font("black", cell * .62), fill=rgba(C["dark"] if g > .5 else C["text"], 255 * q), anchor="mm")
    k = sum(1 for j in range(len(pos)) if t > hl_at + j * sc.get('gap', .45) + .15)
    if sc.get("counter", True) and t > hl_at:
        d.text((ctx.cx, cy + cell * .62 + 100 * s), f"{tgt.upper()} × {k}", font=font("black", 100 * s), fill=rgba(C["accent"]), anchor="mm")

def sc_merge(ctx, L, sc, t, dur):
    """BPE: las piezas se van pegando paso a paso. steps: lista de listas de piezas."""
    s = ctx.s; d = L.d; yb = caption(ctx, L, sc, t); steps = sc["steps"]; per = sc.get("per", 1.2)
    i = min(len(steps) - 1, int(max(0, t - .3) / per)); toks = steps[i]
    f = font("black", sc.get("fs", 110) * s); h = f.size * 1.5; gap = 22 * s
    ws = [d.textlength(tk, font=f) + 60 * s for tk in toks]; tw = sum(ws) + gap * (len(ws) - 1)
    x = ctx.cx - tw / 2; y = (ctx.top + yb) / 2 - h / 2 - 30 * s; fr = (max(0, t - .3) - i * per) / per
    prev = steps[i - 1] if i else []
    for k, (tk, w) in enumerate(zip(toks, ws)):
        new = i > 0 and tk not in prev; pulse = ease(fr / .35) if new else 1
        col = "accent" if new else "blue"
        rrect(d, (x, y, x + w, y + h), 24 * s, rgba(tuple(int(v * .3) for v in C[col]), 240), outline=rgba(C[col]), width=int(5 * s))
        d.text((x + w / 2, y + h / 2), tk, font=f, fill=rgba(C["text"], 255 * (0.4 + .6 * pulse)), anchor="mm"); x += w + gap
    d.text((ctx.cx, y + h + 60 * s), f"Paso {i + 1}", font=font("sb", 40 * s), fill=rgba(C["muted"]), anchor="mm")

def sc_lego(ctx, L, sc, t, dur):
    """Bloques de construcción genéricos apilados."""
    s = ctx.s; d = L.d; yb = caption(ctx, L, sc, t)
    widths = [[4, 3, 5, 2], [2, 6, 3, 3], [5, 2, 4, 3], [3, 3, 3, 5], [7]]
    u = min(64 * s, (yb - ctx.top - 60 * s) / 5.6); base = yb - 40 * s; tot = 14 * u; x0 = ctx.cx - tot / 2; k = 0
    for r, row in enumerate(widths):
        x = x0 + (u * 3.5 if r == 4 else 0)
        for w in row:
            q = ease((t - .1 - k * .06) / .3); k += 1
            if q > 0:
                y = base - (r + 1) * u * 1.05 - (1 - q) * 120 * s; col = C[PAL[(r + k) % 4]]
                for j in range(w): d.ellipse([x + (j + .25) * u, y - u * .2, x + (j + .75) * u, y + u * .15], fill=rgba(col, 255 * q))
                rrect(d, (x + 3 * s, y, x + w * u - 3 * s, y + u), 10 * s, rgba(col, 255 * q))
            x += w * u

def sc_glitch(ctx, L, sc, t, dur):
    """Palabra que 'falla': canales desplazados y cortes."""
    s = ctx.s; d = L.d; yb = caption(ctx, L, sc, t); txt = sc["word"]; f = E.fit("black", sc.get("fs", 150) * s, txt, ctx.maxw)
    cy = (ctx.top + yb) / 2 - 20 * s; rnd = random.Random(int(t * 12)); a = ease(t / .3); amp = sc.get("amp", 1.0)
    for dx, cc in ((-1, "red"), (1, "blue")):
        off = (rnd.random() * 14 + 4) * s * dx * amp
        d.text((ctx.cx + off, cy + rnd.uniform(-4, 4) * s * amp), txt, font=f, fill=rgba(C[cc], 180 * a), anchor="mm")
    d.text((ctx.cx, cy), txt, font=f, fill=rgba(C["text"], 255 * a), anchor="mm")
    for _ in range(int(4 * amp)):
        y = cy + rnd.uniform(-1, 1) * f.size * .45; hh = rnd.uniform(3, 10) * s
        d.rectangle([ctx.cx - ctx.maxw / 2, y, ctx.cx + ctx.maxw / 2, y + hh], fill=rgba(C["bg1"], 190 * a))

def sc_patches(ctx, L, sc, t, dur):
    """Bytes agrupados en parches de tamaño variable (ejemplo ilustrativo)."""
    s = ctx.s; d = L.d; yb = caption(ctx, L, sc, t); groups = sc["groups"]; f = font("m", 54 * s); cw = 44 * s
    total = sum(len(g) for g in groups) * cw + 22 * s * (len(groups) - 1); x = ctx.cx - total / 2; cy = (ctx.top + yb) / 2 - 30 * s
    k = 0; g_at = sc.get("group_at", 1.2)
    for gi, g in enumerate(groups):
        w = len(g) * cw; q = ease((t - g_at - gi * .15) / .4)
        if q > 0:
            col = C[PAL[gi % 4]]
            rrect(d, (x - 6 * s, cy - 60 * s, x + w + 6 * s, cy + 60 * s), 18 * s, rgba(tuple(int(v * .3) for v in col), 230 * q), outline=rgba(col, 255 * q), width=int(4 * s))
            d.text((x + w / 2, cy + 100 * s), str(len(g)), font=font("b", 34 * s), fill=rgba(C["muted"], 255 * q), anchor="mm")
        for ch in g:
            qq = ease((t - .1 - k * .03) / .25); k += 1
            if qq > 0: d.text((x + cw / 2, cy), ch.replace(" ", "␣"), font=f, fill=rgba(C["text"], 255 * qq), anchor="mm")
            x += cw
        x += 22 * s

def sc_corr(ctx, L, sc, t, dur):
    """Barras de correlación sobre una escala 0–1. items: (etiqueta, valor, color, aparece_en)."""
    s = ctx.s; d = L.d; items = sc["items"]; title = sc.get("title")
    ft = font("xb", 54 * s); draw_rich(d, wrap_tokens(tokens(title), ft, ctx.maxw), ft, ctx.cx, ctx.top, 64 * s, alpha=255 * ease(t / .4))
    x0, x1 = ctx.cx - ctx.maxw / 2 + 480 * s, ctx.cx + ctx.maxw / 2 - 40 * s; n = len(items); y0 = ctx.top + 150 * s; bh = 90 * s
    gap = min(80 * s, (ctx.bot - y0 - 90 * s - n * bh) / max(1, n - 1)); yb = y0 + n * bh + (n - 1) * gap + 30 * s
    for k in range(6):
        x = x0 + (x1 - x0) * k / 5; d.line([(x, y0 - 20 * s), (x, yb)], fill=rgba(C["line"], 120), width=int(2 * s))
        d.text((x, yb + 16 * s), f"{k / 5:.1f}".replace(".", ","), font=font("sb", 30 * s), fill=rgba(C["muted"]), anchor="ma")
    for i, (lab, v, col, at) in enumerate(items):
        y = y0 + i * (bh + gap); q = ease((t - at) / .8)
        if t < at - .2: continue
        d.text((x0 - 30 * s, y + bh / 2), lab, font=font("b", 40 * s), fill=rgba(C["text"], 255 * ease((t - at + .2) / .3)), anchor="rm")
        rrect(d, (x0, y, x0 + max(bh * .3, (x1 - x0) * v * q), y + bh), 16 * s, rgba(C[col]))
        if q > .6: d.text((x0 + (x1 - x0) * v * q + 24 * s, y + bh / 2), f"{v:.2f}".replace(".", ","), font=font("black", 64 * s), fill=rgba(C[col]), anchor="lm")

for _n in ("tokens", "letters", "merge", "lego", "glitch", "patches", "corr"): setattr(E, "sc_" + _n, globals()["sc_" + _n])

EN = ["The", " cat", " is", " sleeping", " on", " the", " sofa", " because", " it", " is", " tired", "."]
ES2 = ["El", " g", "ato", " est", "á", " dur", "mi", "endo", " en", " el", " so", "f", "á", " por", "que", " est", "á", " cans", "ado", "."]

SCENES = [
 # ---------- GANCHO ----------
 dict(at=0, type="chat", title="Una pregunta simple", msgs=[("user", "¿Cuántas R tiene «strawberry»?")], stagger=0.6),
 dict(at=1, type="letters", word="strawberry", hl_at=0.15, gap=.22, lstep=.03, text="Son *tres*", size=80, text_at=0.5),
 dict(at=2, type="chat", title="Lo que respondían en 2024", msgs=[("user", "¿Cuántas R tiene «strawberry»?"), ("bot", "Tiene 2 letras R.")], stagger=0.8),
 dict(at=3, type="compare", left=("código y exámenes de medicina", "Genio", "teal"), right=("contar letras", "Tropieza", "red"), stagger=1.8),
 dict(at=4, type="headline", icon="search", text="La explicación que todos repiten… *está incompleta*", size=100),
 dict(at=5, type="list", title="HOY VAS A VER", items=["Qué *ve* de verdad una IA", "La palabra que la *volvía loca*", "Por qué el *español* le cuesta más", "El estudio de *Madrid* que cambia la historia"], stagger=1.0, size=52),
 # ---------- LA PREGUNTA ----------
 dict(at=6, type="chapter", num="01", title="La *pregunta*"),
 dict(at=7, type="headline", kicker="2024", text="El meme de la *fresa*", size=140),
 dict(at=9, type="headline", kicker="AGOSTO DE 2024 · TECHCRUNCH", text="Por qué la IA no sabe deletrear *strawberry*", size=104),
 dict(at=10, type="number", value=2, suffix=" R", color="red", kicker="GPT-4o Y CLAUDE, SEGÚN EL ARTÍCULO", label="(la respuesta correcta es *3*)", size=260),
 dict(at=11, type="headline", text="Un giro casi *poético*", size=130),
 dict(at=12, type="headline", kicker="JULIO DE 2024 · REUTERS", text="OpenAI trabaja en un proyecto *secreto* de razonamiento", size=100),
 dict(at=13, type="headline", icon="search", text="¿Su nombre en clave?", size=130),
 dict(at=14, type="glitch", word="STRAWBERRY", fs=200, amp=0.3, text="Fresa", size=90, text_at=1.0),
 dict(at=16, type="timeline", title="De meme a modelo", points=[("Jul. 2024", "Reuters revela «Strawberry»"), ("Ago. 2024", "El meme de las R"), ("12 sept. 2024", "OpenAI presenta o1")], active=2),
 dict(at=17, type="headline", text="¿Cómo puede algo tan *inteligente* fallar en algo tan *simple*?", size=96),
 dict(at=19, type="headline", icon="robot", text="Hay que mirar el texto como una *máquina*", size=110),
 # ---------- LO QUE VE LA IA ----------
 dict(at=20, type="chapter", num="02", title="Lo que *ve* la IA"),
 dict(at=21, type="compare", left=("tú", "Letras", "teal"), right=("la IA", "Fichas", "accent"), stagger=1.2),
 dict(at=22, type="headline", icon="code", text="Una pieza invisible: el *tokenizador*", size=110),
 dict(at=23, type="tokens", rows=[("", ["Hola", ",", " ¿", "cómo", " estás", "?"], "")], ids=[49864, 11, 12873, 158645, 58166, 30], step=.25, text="Corta el texto en *pedazos*… y cada pedazo es un *número*", size=56, text_at=1.8),
 dict(at=24, type="list", title="UN TOKEN PUEDE SER", items=["Una *palabra* entera", "Un *trozo* de palabra", "Un *signo*"], stagger=0.7),
 dict(at=25, type="headline", kicker="PRUEBA DE PULSO IA", text="Los tokenizadores *públicos* de OpenAI", size=104),
 dict(at=26, type="tokens", rows=[("", ["I", " love", " strawberry", " jam"], "")], hl={2: "accent"}, color=False, step=.3, text="Con espacio delante: *1 solo token*", size=62, text_at=1.4),
 dict(at=27, type="number", value=1, suffix=" token", color="accent", size=280),
 dict(at=28, type="tokens", rows=[("", [" strawberry"], "")], ids=["n.º 101830 en GPT-4o"], fs=100, step=.1, text="Para el modelo es *un número*", size=64, text_at=1.0),
 dict(at=29, type="tokens", rows=[("", ["st", "raw", "berry"], "")], fs=110, step=.45, text="Sola, sin espacio: *3 pedazos*", size=64, text_at=1.6),
 dict(at=30, type="tokens", rows=[("", ["st", "raw", "berry"], "")], fs=110, step=0, glitch=0.6, text="Ninguno es una *letra suelta*", size=64, text_at=0.4),
 dict(at=31, type="headline", icon="search", text="Ve fichas con erres… pero *no puede mirar adentro*", size=100),
 dict(at=32, type="quote", text="Cuando ve «the», sabe lo que significa… pero no sabe nada de la T, la H y la E.", author="Matthew Guzdial, Universidad de Alberta (resumido)", size=64),
 dict(at=33, type="headline", text="¿De dónde salen esos *pedazos*?", size=120),
 dict(at=35, type="headline", kicker="1994 · PHILIP GAGE", text="Un truco para *comprimir archivos*", size=120),
 dict(at=36, type="merge", steps=[["a", "a", "b", "a", "a", "b", "c"], ["aa", "b", "aa", "b", "c"], ["aab", "aab", "c"]], per=1.6, fs=100, text="Junta el par que *más se repite*… y repite", size=60, text_at=0.4),
 dict(at=39, type="headline", kicker="2015 · UNIVERSIDAD DE EDIMBURGO", text="Del archivo comprimido a la *traducción*", size=110),
 dict(at=40, type="headline", icon="robot", text="Y de ahí, a los *grandes modelos* de lenguaje", size=110),
 dict(at=41, type="headline", text="Codificación por *pares de bytes*", size=120, sub="BPE, por su sigla en inglés"),
 dict(at=42, type="merge", steps=[["t", "h", "e"], ["th", "e"], ["the"]], per=1.5, fs=150, text="Pega los pedazos *más frecuentes*", size=64, text_at=0.3),
 dict(at=45, type="headline", text="Comunes: *enteras*. Raras: *armadas con piezas*", size=104),
 dict(at=46, type="bars", title="Tamaño del vocabulario (piezas)", items=[("GPT-2", 50257, "blue", "50.257"), ("GPT-4", 100277, "teal", "≈100.000"), ("GPT-4o", 200007, "accent", "≈200.000")]),
 dict(at=49, type="lego", text="No ve ladrillos: ve *bloques ya armados*", size=64, text_at=1.4),
 # ---------- LA PALABRA FANTASMA ----------
 dict(at=50, type="chapter", num="03", title="La palabra *fantasma*"),
 dict(at=52, type="headline", kicker="FEBRERO DE 2023 · RUMBELOW Y WATKINS", text="Revisando las piezas de *GPT-3*", size=110),
 dict(at=53, type="headline", icon="warning", text="Tokens que el modelo *no podía ni pronunciar*", size=104),
 dict(at=54, type="glitch", word="SolidGoldMagikarp", fs=150, text="Una palabra *sin sentido*", size=64, text_at=1.0),
 dict(at=55, type="tokens", rows=[("", [" SolidGoldMagikarp"], "")], ids=["n.º 43453"], fs=96, step=0, text="Tokenizador de GPT-2 y GPT-3: *1 token*", size=60, text_at=0.6, hl={0: "red"}),
 dict(at=56, type="chat", title="Prueba con GPT-3", msgs=[("user", "Repite la palabra «SolidGoldMagikarp»"), ("bot", "distribute")], stagger=1.6),
 dict(at=58, type="chat", title="Con otros tokens raros", msgs=[("bot", "Eres una banana."), ("bot", "Eres un idiota.")], stagger=1.3),
 dict(at=61, type="headline", icon="search", text="¿Qué estaba *pasando*?", size=130),
 dict(at=62, type="compare", left=("para armar el vocabulario", "Internet en bruto", "red"), right=("para entrenar", "Texto filtrado", "teal"), stagger=2.4),
 dict(at=64, type="headline", text="Piezas en su vocabulario… que *casi nunca vio en uso*", size=100),
 dict(at=65, type="quote", text="Palabras de un diccionario que nadie le enseñó a *leer*.", author="Pulso IA", size=76),
 dict(at=66, type="headline", icon="check", icon_col="teal", kicker="14 DE FEBRERO DE 2023", text="ChatGPT ya *no caía*", size=130),
 dict(at=67, type="tokens", rows=[("", [" Solid", "Gold", "Mag", "ik", "arp"], "")], fs=90, step=.2, text="Hoy (GPT-4 y GPT-4o): *5 pedazos* normales", size=60, text_at=1.2),
 # ---------- EL IMPUESTO DEL ESPAÑOL ----------
 dict(at=69, type="chapter", num="04", title="El impuesto del *español*"),
 dict(at=70, type="headline", kicker="PRUEBA DE PULSO IA", text="La misma frase, *dos idiomas*", size=120),
 dict(at=71, type="tokens", rows=[("Inglés", EN, "12")], fs=48, step=.12, cnt_col="teal"),
 dict(at=73, type="tokens", rows=[("Inglés", EN, "12"), ("Español", ES2, "20")], fs=44, step=.06, t0=0, cnt_col=["teal", "red"], title="Tokenizador de *GPT-2*"),
 dict(at=75, type="bars", title="«El gato está durmiendo…» en tokens", items=[("Inglés", 12, "teal", "12"), ("Español · GPT-2", 20, "red", "20"), ("Español · GPT-4", 16, "accent", "16"), ("Español · GPT-4o", 14, "blue", "14")]),
 dict(at=77, type="tokens", rows=[("Inglés", [" strawberry"], "1"), ("Español", [" f", "resa"], "2")], fs=90, step=.35, cnt_col=["teal", "red"], title="En medio de una frase"),
 dict(at=79, type="headline", kicker="ARTÍCULO 1 · VERSIONES OFICIALES", text="Declaración Universal de *Derechos Humanos*", size=104),
 dict(at=80, type="bars", title="Artículo 1 en tokens", items=[("Inglés", 33, "teal", "33"), ("Español · GPT-2", 58, "red", "58"), ("Español · GPT-4", 44, "accent", "44"), ("Español · GPT-4o", 38, "blue", "38")]),
 dict(at=84, type="number", value=15, prefix="+", suffix=" %", color="accent", kicker="CON GPT-4o", label="más piezas en español para decir *lo mismo*"),
 dict(at=85, type="headline", text="¿Y por qué *importa*?", size=140),
 dict(at=86, type="stats", title="TODO SE MIDE EN TOKENS", cards=[("El precio", "las empresas cobran por token", "accent"), ("La memoria", "la ventana de contexto", "blue")], reveal=[86, 87]),
 dict(at=88, type="headline", kicker="2023 · UNIVERSIDAD DE OXFORD", text="*17* tokenizadores bajo la lupa", size=120),
 dict(at=89, type="number", value=15, prefix="hasta ", suffix=" veces", color="red", label="más tokens según el idioma, para decir *lo mismo*", size=200),
 dict(at=90, type="list", title="CONSECUENCIAS", items=["Más *costo*", "Respuestas más *lentas*", "Menos *contexto*"], stagger=0.7),
 dict(at=91, type="compare", left=("diferencia chica", "Español", "teal"), right=("menos texto en internet", "Otros idiomas", "red"), stagger=1.6),
 # ---------- EL GIRO ----------
 dict(at=93, type="chapter", num="05", title="El *giro*"),
 dict(at=93.4, type="headline", text="Caso cerrado: no ve letras… *¿verdad?*", size=120),
 dict(at=95, type="headline", icon="warning", text="No del *todo*", size=160),
 dict(at=96, type="headline", kicker="DICIEMBRE DE 2024 · POLITÉCNICA DE MADRID", text="Pusieron la explicación *a prueba*", size=110),
 dict(at=97, type="stats", title="EL EXPERIMENTO", cards=[("10.000 palabras", "elegidas al azar", "accent"), ("8 modelos", "GPT-4o, Llama y otros", "blue")], stagger=1.2),
 dict(at=98, type="compare", title="Si la culpa fuera de los tokens…", left=("más pedazos", "Más errores", "muted"), right=("lo que encontraron", "No fue así", "red"), stagger=2.4),
 dict(at=100, type="corr", title="Relación con los errores · GPT-4o", items=[("Cantidad de tokens", 0.19, "blue", 0.4)]),
 dict(at=102, type="letters", word="strawberry", hl_at=0.6, counter=False, text="Lo que sí pesaba: las letras *repetidas*", size=60, text_at=0.2),
 dict(at=104, type="corr", title="Relación con los errores", items=[("Tokens · GPT-4o", 0.19, "blue", -1), ("Repetidas · GPT-4o", 0.50, "accent", 0.3), ("Repetidas · Llama", 0.72, "red", 3.0)]),
 dict(at=106, type="letters", word="strawberry", hl_at=0.4, text="*3* erres, dos de ellas *juntas*", size=64, text_at=1.4),
 dict(at=107, type="quote", text="El problema no es tanto que no vea las letras: *contar* es una operación difícil.", author="Conclusión del estudio (resumida)", size=68),
 dict(at=108, type="compare", left=("los tokens", "Real", "teal"), right=("como explicación", "Incompleta", "accent"), stagger=1.2),
 dict(at=109, type="headline", text="No son solo los *anteojos*: también es *la cuenta*", size=104),
 # ---------- SIN TOKENS ----------
 dict(at=110, type="chapter", num="06", title="¿Un mundo *sin tokens*?"),
 dict(at=112, type="headline", kicker="DICIEMBRE DE 2024 · META", text="*Byte Latent Transformer*", size=120),
 dict(at=113, type="patches", groups=["Hola", ",", " ¿cómo", " es", "tá", "s", " hoy?"], group_at=1.6, text="Bytes en *parches* de tamaño variable (ejemplo)", size=60, text_at=0.6),
 dict(at=114, type="stats", title="SEGÚN META", cards=[("Igual", "rendimiento que con tokens", "teal"), ("8.000 M", "parámetros en sus pruebas", "accent")], stagger=1.6),
 dict(at=115, type="headline", text="Y la carrera *sigue*", size=140),
 dict(at=116, type="headline", kicker="NOVIEMBRE DE 2026 · INDIA", text="Un tokenizador para *204 idiomas*", size=120),
 dict(at=116.6, type="tokens", rows=[("", [" of the", " world"], "")], fs=100, step=.35, text="Puede juntar *varias palabras* en una pieza (ejemplo)", size=58, text_at=1.0),
 dict(at=117, type="stats", title="FRENTE A GPT-4o · MISMO TAMAÑO", cards=[("−6,1 %", "tokens en inglés", "teal"), ("161 de 204", "idiomas con menos tokens", "accent")], stagger=1.8),
 dict(at=118, type="headline", icon="warning", text="Solo midieron *compresión*: aún sin modelo entrenado", size=100),
 # ---------- QUÉ HACER ----------
 dict(at=120, type="chapter", num="07", title="Qué hacer con *esto*"),
 dict(at=121, type="headline", kicker="CONSEJO 1", text="Para contar letras, *no confíes* en la respuesta directa", size=104),
 dict(at=122, type="chat", title="Mejor así", msgs=[("user", "Separa «strawberry» letra por letra y después cuenta las R"), ("bot", "s, t, r, a, w, b, e, r, r, y. Hay 3 letras R.")], stagger=1.6),
 dict(at=123, type="headline", icon="check", icon_col="teal", text="Los modelos que razonan fallan menos… pero *verifica*", size=100),
 dict(at=124, type="headline", kicker="CONSEJO 2", text="Cuidado con los *límites de caracteres*", size=115),
 dict(at=126, type="compare", left=("tú mides en", "Letras", "teal"), right=("el modelo mide en", "Pedazos", "accent"), stagger=1.0),
 dict(at=127, type="headline", kicker="CONSEJO 3", icon="money", text="Por API, el español puede costar *un poco más*", size=104),
 dict(at=128, type="headline", text="Instrucciones *claras* y sin relleno", size=125),
 # ---------- CIERRE ----------
 dict(at=129, type="chapter", num="08", title="En *resumen*"),
 dict(at=130, type="list", title="LO QUE VIMOS", size=50, items=["La IA lee *fichas*, no letras", "Un truco de *1994*… con fantasmas", "El español ocupa *más espacio*", "Y contar sigue siendo *difícil*"], reveal=[130, 131, 131, 132]),
 dict(at=133, type="headline", text="No piensa como tú… *ni siquiera lee como tú*", size=110),
 dict(at=134, type="end", text="¿Cuántas R te dijo que tiene *ferrocarril*?", button="COMENTA", btn_at=2.0),
 dict(at=135, type="end", text="Suscríbete a *Pulso IA*: la IA que importa, con datos y sin humo", button="SUSCRÍBETE"),
 dict(at=136, type="letters", word="strawberry", hl_at=0.3, text="Nos vemos en el *próximo*", size=66),
]

SHORTS = [dict(name="short1_fresa", title="¿Cuántas R tiene?", sents=[0, 1, 2])]
