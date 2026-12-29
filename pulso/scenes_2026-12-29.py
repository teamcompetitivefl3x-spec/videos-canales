# Pulso IA · ¿La IA aprobó el test de Turing? (explicador, 29 dic. 2026). "at" = índice de frase.
# Fuentes: Jones y Bergen (arXiv 2503.23674, mar. 2025; PNAS, mayo 2026), Univ. de Canterbury (Philosophy of Science, oct. 2026),
# Univ. de Reading (jun. 2014), IEEE Spectrum (ELIZA), AI21 Labs (Human or Not, mayo 2023), Stanford Encyclopedia of Philosophy (Turing 1950).
import math
import engine as E
from engine import C, rgba, ease, clamp, font, rrect, tokens, wrap_tokens, draw_rich, icon

CHAPTERS = ["INTRO", "EL JUEGO DE TURING", "ELIZA", "EUGENE GOOSTMAN", "HUMAN OR NOT", "EL EXPERIMENTO", "EL TRUCO", "¿APROBÓ DE VERDAD?", "POR QUÉ IMPORTA", "CIERRE"]
MONO = "/usr/share/fonts/truetype/dejavu/DejaVuSansMono.ttf"
_mf = {}
def mono(size):
    k = int(size)
    if k not in _mf: _mf[k] = E.ImageFont.truetype(MONO, k)
    return _mf[k]

def caption(ctx, L, sc, t, size=60):
    if not sc.get("text"): return ctx.bot
    s = ctx.s; f = font("black", sc.get("size", size) * s); ln = wrap_tokens(tokens(sc["text"]), f, ctx.maxw)
    h = len(ln) * f.size * 1.15; y = ctx.bot - h
    draw_rich(L.d, ln, f, ctx.cx, y, f.size * 1.15, alpha=255 * ease((t - sc.get("text_at", 0.3)) / 0.5))
    return y

def qmark(d, cx, cy, r, a, t, k=0):
    p = 1 + 0.06 * math.sin(t * 4 + k)
    d.text((cx, cy), "?", font=font("black", r * 1.9 * p), fill=rgba(C["muted"], a), anchor="mm")

def sc_split(ctx, L, sc, t, dur):
    """Pantalla partida A/B. icons: ['?'|'human'|'robot', ...]; stamp: (lado, texto, en)."""
    s = ctx.s; d = L.d; yb = caption(ctx, L, sc, t) - 40 * s
    gap = 50 * s; pw = (ctx.maxw - gap) / 2; y0 = ctx.top + 30 * s; ph = yb - y0
    icons = sc.get("icons", ["?", "?"]); labs = sc.get("labels", ["A", "B"])
    for i in range(2):
        q = ease((t - 0.05 - i * 0.18) / 0.45)
        if q <= 0: continue
        x0 = ctx.cx - ctx.maxw / 2 + i * (pw + gap); oy = (1 - q) * 40 * s
        rrect(d, (x0, y0 + oy, x0 + pw, y0 + ph + oy), 36 * s, rgba(C["card"], 235 * q), outline=rgba(C["line"], 255 * q), width=int(3 * s))
        d.ellipse([x0 + 26 * s, y0 + 22 * s + oy, x0 + 90 * s, y0 + 86 * s + oy], fill=rgba(C["blue" if i == 0 else "teal"], 255 * q))
        d.text((x0 + 58 * s, y0 + 54 * s + oy), labs[i], font=font("black", 36 * s), fill=rgba(C["dark"], 255 * q), anchor="mm")
        d.text((x0 + 110 * s, y0 + 54 * s + oy), sc.get("names", ["Conversación A", "Conversación B"])[i], font=font("b", 32 * s), fill=rgba(C["muted"], 255 * q), anchor="lm")
        cy = y0 + ph * 0.52 + oy; cx = x0 + pw / 2; r = min(pw, ph) * 0.2
        ic = icons[i]
        if ic == "?": qmark(d, cx, cy, r, 255 * q, t, i)
        else: icon(d, ic, cx, cy + r * 0.15, r, "accent" if ic == "robot" else "teal", 255 * q)
        if sc.get("tags"):
            d.text((cx, cy + r * 1.55), sc["tags"][i], font=font("xb", 44 * s), fill=rgba(C["text"], 255 * q), anchor="mm")
    st = sc.get("stamp")
    if st:
        side, txt, at = st; q = ease((t - at) / 0.35)
        if q > 0:
            x0 = ctx.cx - ctx.maxw / 2 + side * (pw + gap); cx = x0 + pw / 2; cy = y0 + ph * 0.42
            f = font("black", 60 * s); w = f.getlength(txt) + 60 * s; h = 104 * s; sc_ = 1.6 - 0.6 * q
            tmp = E.Image.new("RGBA", (int(w + 20), int(h + 20)), (0, 0, 0, 0)); td = E.ImageDraw.Draw(tmp)
            rrect(td, (10, 10, 10 + w, 10 + h), 24, rgba(C["red"], 255), outline=rgba(C["text"]), width=int(5 * s))
            td.text((10 + w / 2, 10 + h / 2), txt, font=f, fill=rgba(C["text"]), anchor="mm")
            tmp = tmp.rotate(-8, E.Image.BICUBIC, expand=True)
            tmp = tmp.resize((max(1, int(tmp.width * sc_)), max(1, int(tmp.height * sc_))), E.Image.BICUBIC)
            L.im.alpha_composite(E.apply_alpha(tmp, q), (int(cx - tmp.width / 2), int(cy - tmp.height / 2)))

def sc_rooms(ctx, L, sc, t, dur):
    """Juego de la imitación: interrogador a la izquierda; A y B a la derecha. swap_at: B pasa a ser máquina."""
    s = ctx.s; d = L.d; yb = caption(ctx, L, sc, t) - 30 * s
    y0 = ctx.top + 30 * s; H_ = yb - y0; bw = ctx.maxw * 0.32
    lx = ctx.cx - ctx.maxw / 2; rx = ctx.cx + ctx.maxw / 2 - bw
    bh = (H_ - 40 * s) / 2
    boxes = [(lx, y0 + H_ / 2 - bh / 2, "Interrogador", "human", "blue"), (rx, y0, sc.get("a", "Hombre"), "human", "teal"), (rx, y0 + bh + 40 * s, sc.get("b", "Mujer"), "human", "red")]
    sw = ease((t - sc["swap_at"]) / 0.5) if sc.get("swap_at") is not None else 0
    for i, (x, y, lab, ic, col) in enumerate(boxes):
        q = ease((t - 0.1 - i * 0.3) / 0.45)
        if q <= 0: continue
        rrect(d, (x, y, x + bw, y + bh), 30 * s, rgba(C["card"], 235 * q), outline=rgba(C[col], 255 * q), width=int(4 * s))
        r = bh * 0.22; cx, cy = x + bw / 2, y + bh * 0.44
        if i == 2 and sw > 0:
            icon(d, "human", cx, cy, r, col, 255 * q * (1 - sw))
            icon(d, "robot", cx, cy + r * 0.1, r * 0.9, "accent", 255 * q * sw)
            d.text((cx, y + bh * 0.84), lab, font=font("xb", 42 * s), fill=rgba(C["text"], 255 * q * (1 - sw)), anchor="mm")
            d.text((cx, y + bh * 0.84), sc.get("b2", "Máquina"), font=font("xb", 42 * s), fill=rgba(C["accent"], 255 * q * sw), anchor="mm")
        else:
            icon(d, ic, cx, cy, r, col, 255 * q)
            d.text((cx, y + bh * 0.84), lab, font=font("xb", 42 * s), fill=rgba(C["text"], 255 * q), anchor="mm")
    q = ease((t - 1.0) / 0.6)
    if q > 0:
        x0 = lx + bw + 20 * s; xe = rx - 20 * s; ym = y0 + H_ / 2
        for ty in (y0 + bh / 2, y0 + bh + 40 * s + bh / 2):
            n = 14
            for k in range(n):
                fa, fb = k / n, (k + 0.55) / n
                if fb > q: break
                d.line([(x0 + (xe - x0) * fa, ym + (ty - ym) * fa), (x0 + (xe - x0) * fb, ym + (ty - ym) * fb)], fill=rgba(C["muted"], 200), width=int(5 * s))
        f = font("sb", 32 * s); txt = sc.get("mid", "preguntas por escrito"); tw = f.getlength(txt)
        rrect(d, ((x0 + xe) / 2 - tw / 2 - 20 * s, ym - 30 * s, (x0 + xe) / 2 + tw / 2 + 20 * s, ym + 30 * s), 30 * s, rgba(C["bg1"], 230 * q))
        d.text(((x0 + xe) / 2, ym), txt, font=f, fill=rgba(C["muted"], 255 * q), anchor="mm")

def sc_terminal(ctx, L, sc, t, dur):
    """Pantalla de terminal retro que escribe líneas. lines: [(color, texto)]; cps: caracteres por segundo."""
    s = ctx.s; d = L.d; yb = caption(ctx, L, sc, t) - 30 * s
    w = ctx.maxw * 0.86; x0 = ctx.cx - w / 2; y0 = ctx.top + 20 * s; h = yb - y0
    q = ease(t / 0.4)
    rrect(d, (x0, y0, x0 + w, y0 + h), 30 * s, rgba((4, 14, 10), 245 * q), outline=rgba(C["teal"], 200 * q), width=int(4 * s))
    d.text((x0 + 36 * s, y0 + 44 * s), sc.get("title", "ELIZA"), font=mono(30 * s), fill=rgba(C["teal"], 180 * q), anchor="lm")
    f = mono(sc.get("fs", 52) * s); lh = f.size * 1.6; y = y0 + 140 * s; tt = t - 0.5; cps = sc.get("cps", 26)
    for col, txt in sc["lines"]:
        if tt <= 0: break
        n = min(len(txt), int(tt * cps)); shown = txt[:n]
        d.text((x0 + 50 * s, y), shown, font=f, fill=rgba(C[col]), anchor="la")
        if n < len(txt):
            if int(t * 3) % 2 == 0:
                cx = x0 + 50 * s + f.getlength(shown)
                d.rectangle([cx + 4 * s, y, cx + 28 * s, y + f.size * 1.1], fill=rgba(C[col]))
            break
        tt -= len(txt) / cps + sc.get("pause", 0.8); y += lh + 20 * s

def sc_keyword(ctx, L, sc, t, dur):
    """Palabra clave: frase de entrada, se resalta la clave y se devuelve como pregunta."""
    s = ctx.s; d = L.d; yb = caption(ctx, L, sc, t)
    f = font("black", sc.get("fs", 84) * s); kw = sc["kw"]
    def line(txt, y, a, hl):
        words = txt.split(); sp = f.getlength(" "); tw = sum(f.getlength(w) for w in words) + sp * (len(words) - 1); x = ctx.cx - tw / 2
        for w in words:
            wl = f.getlength(w); on = kw in w.lower()
            if on and hl > 0:
                rrect(d, (x - 12 * s, y - f.size * 0.62, x + wl + 12 * s, y + f.size * 0.62), 18 * s, rgba(C["accent"], hl * a))
            d.text((x, y), w, font=f, fill=rgba(C["dark"] if (on and hl > .5) else C["text"], a), anchor="lm"); x += wl + sp
    area = yb - ctx.top; y1 = ctx.top + area * 0.2; y2 = ctx.top + area * 0.72
    line(sc["inp"], y1, 255 * ease(t / 0.4), ease((t - sc.get("hl_at", 0.9)) / 0.3))
    q = ease((t - sc.get("out_at", 1.6)) / 0.4)
    if q > 0:
        ax = ctx.cx; ya, yb2 = y1 + 80 * s, y2 - 80 * s
        d.line([(ax, ya), (ax, ya + (yb2 - ya) * q)], fill=rgba(C["accent"]), width=int(8 * s))
        d.polygon([(ax - 26 * s, yb2 - 20 * s), (ax + 26 * s, yb2 - 20 * s), (ax, yb2 + 14 * s)], fill=rgba(C["accent"], 255 * q))
        line(sc["out"], y2, 255 * q, ease((t - sc.get("out_at", 1.6) - 0.3) / 0.3))

def sc_dots(ctx, L, sc, t, dur):
    """n personas; las primeras k se encienden (k_at)."""
    s = ctx.s; d = L.d; yb = caption(ctx, L, sc, t, 62) - 40 * s
    n = sc["n"]; k = sc.get("k", 0); cols = sc.get("cols", 10); rows = math.ceil(n / cols)
    cell = min(ctx.maxw * 0.8 / cols, (yb - ctx.top) / rows); x0 = ctx.cx - cols * cell / 2; y0 = ctx.top + (yb - ctx.top - rows * cell) / 2
    kat = sc.get("k_at", 1.2)
    for i in range(n):
        r_, c_ = divmod(i, cols); q = ease((t - 0.1 - i * 0.025) / 0.3)
        if q <= 0: continue
        cx = x0 + c_ * cell + cell / 2; cy = y0 + r_ * cell + cell / 2 + cell * 0.1
        on = ease((t - kat - i * 0.04) / 0.3) if i < k else 0
        col = C[sc.get("color", "accent")] if on > 0.5 else C["muted"]; al = 255 * q * (1 if on > .5 else .5)
        rr = cell * 0.4
        d.ellipse([cx - rr * 0.42, cy - rr * 1.0, cx + rr * 0.42, cy - rr * 0.16], fill=rgba(col, al))
        d.pieslice([cx - rr * 0.85, cy - rr * 0.05, cx + rr * 0.85, cy + rr * 1.6], 180, 360, fill=rgba(col, al))

def sc_rate(ctx, L, sc, t, dur):
    """% de veces elegido como humano, con línea del 50 %. items: (etiqueta, valor, color)."""
    s = ctx.s; d = L.d; items = sc["items"]; title = sc.get("title", "Elegido como *humano*")
    ft = font("xb", 54 * s); draw_rich(d, wrap_tokens(tokens(title), ft, ctx.maxw), ft, ctx.cx, ctx.top, 64 * s, alpha=255 * ease(t / .4))
    lw = sc.get("lab_w", 420) * s
    x0, x1 = ctx.cx - ctx.maxw / 2 + lw, ctx.cx + ctx.maxw / 2 - 150 * s; n = len(items); y0 = ctx.top + 130 * s
    bh = min(96 * s, (ctx.bot - y0 - 110 * s) / (n * 1.45)); gap = bh * 0.45
    ye = y0 + n * bh + (n - 1) * gap
    a0 = 255 * ease(t / 0.4)
    for k in range(0, 101, 25):
        x = x0 + (x1 - x0) * k / 100
        d.line([(x, y0 - 16 * s), (x, ye + 10 * s)], fill=rgba(C["line"], 110 * a0 / 255), width=int(2 * s))
        if k != 50: d.text((x, ye + 22 * s), f"{k} %", font=font("sb", 28 * s), fill=rgba(C["muted"], a0), anchor="ma")
    xm = x0 + (x1 - x0) * 0.5
    for yy in range(int(y0 - 30 * s), int(ye + 10 * s), int(22 * s)):
        d.line([(xm, yy), (xm, yy + 12 * s)], fill=rgba(C["text"], 200 * a0 / 255), width=int(4 * s))
    d.text((xm, ye + 22 * s), "50 %", font=font("b", 28 * s), fill=rgba(C["text"], a0), anchor="ma")
    d.text((ctx.cx, ye + 76 * s), "Línea punteada: 50 % = imposible distinguirlo de una persona", font=font("m", 30 * s), fill=rgba(C["muted"], a0), anchor="ma")
    dl = sc.get("_delays")
    for i, (lab, v, col) in enumerate(items):
        at = (dl[i] if dl else 0.4 + i * 0.9) + (0.6 if (dl and i and dl[i] == dl[i - 1]) else 0)
        y = y0 + i * (bh + gap); q = ease((t - at) / .8)
        if t < at - .2: continue
        d.text((x0 - 28 * s, y + bh / 2), lab, font=font("b", 40 * s), fill=rgba(C["text"], 255 * ease((t - at + .2) / .3)), anchor="rm")
        rrect(d, (x0, y, x0 + max(bh * .3, (x1 - x0) * v / 100 * q), y + bh), 16 * s, rgba(C[col]))
        if q > .3: d.text((x0 + (x1 - x0) * v / 100 * q + 22 * s, y + bh / 2), f"{round(v * q)} %", font=font("black", 60 * s), fill=rgba(C[col]), anchor="lm")

for _n in ("split", "rooms", "terminal", "keyword", "dots", "rate"): setattr(E, "sc_" + _n, globals()["sc_" + _n])

SCENES = [
 # ---------- GANCHO ----------
 dict(at=0, type="headline", text="*Imagina* esto", size=160),
 dict(at=1, type="split", text="Una pantalla *partida en dos*", size=64),
 dict(at=2, type="split", icons=["human", "robot"], tags=["Persona real", "IA"]),
 dict(at=4, type="number", value=5, suffix=" minutos", color="accent", label="para descubrir *cuál es cuál*", size=220),
 dict(at=5, type="headline", text="Parece *fácil*, ¿no?", size=150),
 dict(at=6, type="split", icons=["human", "robot"], tags=["Persona real", "IA"], stamp=(1, "¡ES EL HUMANO!", 1.2), text="La mayoría eligió a la *máquina*", size=60, text_at=0.4),
 dict(at=7, type="number", value=73, suffix=" %", color="accent", label="de las veces, la IA fue elegida como *humana*", size=300),
 dict(at=8, type="headline", icon="human", icon_col="teal", text="Más que al *humano de verdad*", size=120),
 dict(at=9, type="list", title="HOY VAS A VER", items=["De dónde sale *esta prueba*", "El programa de los 60 que ya *engañaba*", "El *truco exacto* para parecer humana", "Por qué otros dicen que *nadie aprobó*"], stagger=2.8, size=50),
 # ---------- TURING ----------
 dict(at=10, type="chapter", num="01", title="El juego de *Turing*"),
 dict(at=11, type="headline", kicker="1950 · REVISTA MIND", text="Alan Turing publica un artículo *histórico*", size=110),
 dict(at=12, type="quote", text="¿Pueden *pensar* las máquinas?", author="Alan Turing, primera frase de «Computing Machinery and Intelligence» (1950)", size=96),
 dict(at=13, type="headline", icon="warning", text="Una pregunta *trampa*", size=140),
 dict(at=14, type="headline", text="¿Qué significa *pensar*?", size=140),
 dict(at=15, type="headline", kicker="LA SOLUCIÓN DE TURING", text="El juego de la *imitación*", size=130),
 dict(at=16, type="rooms", text="Adivinar *quién es quién*", size=60, text_at=2.0),
 dict(at=18, type="rooms", swap_at=2.2, text="¿Y si juega una *máquina*?", size=60, text_at=2.4),
 dict(at=19, type="headline", text="Si no la distingues de una persona… ¿*piensa*?", size=104),
 dict(at=21, type="headline", icon="clock", text="Una *predicción*", size=150),
 dict(at=22, type="stats", title="LA APUESTA DE TURING", cards=[("≈50 años", "el plazo que calculó", "accent"), ("70 %", "acierto máximo del interrogador", "blue"), ("5 min", "de preguntas", "teal")], stagger=3.0),
 dict(at=23, type="number", value=5, suffix=" minutos", color="accent", label="Recuerda este *número*", size=230),
 # ---------- ELIZA ----------
 dict(at=25, type="chapter", num="02", title="ELIZA, el primer *engaño*"),
 dict(at=26, type="headline", kicker="MIT · MEDIADOS DE LOS AÑOS 60", text="Joseph Weizenbaum crea un programa de *conversación*", size=104),
 dict(at=27, type="headline", text="Se llama *ELIZA*", size=150, sub="Por Eliza Doolittle, la protagonista de «Pigmalión»"),
 dict(at=28, type="headline", icon="chat", text="Imita a un *psicoterapeuta*", size=120, sub="casi no opina: devuelve preguntas"),
 dict(at=29, type="terminal", title="ELIZA · recreación", lines=[("text", "> Estoy triste."), ("teal", "¿Por qué dices que estás triste?")], cps=22, pause=0.5),
 dict(at=30, type="headline", text="El truco era *sencillísimo*", size=130),
 dict(at=31, type="keyword", inp="Estoy triste.", kw="triste", out="¿Por qué dices que estás triste?", hl_at=0.8, out_at=1.8, text="Busca una *palabra clave* y la devuelve", size=60, text_at=0.4),
 dict(at=32, type="headline", icon="cross", icon_col="red", text="No entendía *nada*", size=150),
 dict(at=33, type="headline", text="Y aun así, la gente se *enganchaba*", size=120),
 dict(at=34, type="headline", kicker="LA ANÉCDOTA MÁS FAMOSA", text="Su propia *secretaria*", size=140),
 dict(at=35, type="headline", icon="clock", text="Lo vio construirlo durante *meses*", size=116),
 dict(at=36, type="headline", icon="robot", text="Sabía que era una *máquina*", size=120),
 dict(at=37, type="headline", text="Le pidió que *saliera de la sala*", size=116, sub="para hablar con ELIZA en privado"),
 dict(at=38, type="headline", icon="warning", text="Weizenbaum dedicó su vida a *advertir*", size=110),
 dict(at=39, type="headline", kicker="HOY SE LLAMA", text="El efecto *ELIZA*", size=150, sub="ver comprensión donde no la hay"),
 # ---------- EUGENE ----------
 dict(at=40, type="chapter", num="03", title="Eugene, el aprobado *polémico*"),
 dict(at=41, type="headline", kicker="7 DE JUNIO DE 2014 · LONDRES", text="A *60 años* de la muerte de Turing", size=116, sub="Universidad de Reading, en la Royal Society"),
 dict(at=42, type="dots", n=30, k=0, cols=10, text="*30 jueces* · chats de 5 minutos", size=62),
 dict(at=43, type="dots", n=30, k=10, cols=10, k_at=1.6, color="accent", text="Eugene Goostman convenció al *33 %*", size=62),
 dict(at=44, type="headline", icon="check", icon_col="teal", kicker="LOS ORGANIZADORES", text="«Superó el *30 %*: aprobó el test»", size=110),
 dict(at=45, type="headline", text="Pero había un *detalle*", size=140),
 dict(at=46, type="number", value=13, suffix=" años", color="accent", label="la edad que decía tener *Eugene*", size=240),
 dict(at=47, type="compare", left=("si respondía algo raro", "Error", "red"), right=("la excusa", "Es un niño", "accent"), stagger=2.0),
 dict(at=48, type="headline", text="El *30 %* no era una regla de Turing", size=112, sub="era una lectura de su predicción"),
 dict(at=49, type="headline", icon="cross", icon_col="red", text="Muchos expertos *no lo aceptaron*", size=116),
 dict(at=50, type="headline", text="Un aprobado… *polémico*", size=140),
 # ---------- HUMAN OR NOT ----------
 dict(at=51, type="chapter", num="04", title="El juego de los *dos millones*"),
 dict(at=52, type="headline", kicker="ABRIL DE 2023 · AI21 LABS", text="«Human or Not»: *¿humano o no?*", size=116),
 dict(at=53, type="number", value=2, suffix=" minutos", color="accent", label="de chat… y a *adivinar*", size=220),
 dict(at=54, type="stats", title="SEGÚN LA EMPRESA", cards=[("+2 millones", "de personas jugaron", "accent"), ("+15 millones", "de conversaciones", "blue")], stagger=2.4),
 dict(at=55, type="headline", text="¿El *resultado*?", size=150),
 dict(at=56, type="number", value=68, suffix=" %", color="teal", label="de aciertos *en total*", size=280),
 dict(at=57, type="bars", title="Acertaron cuando del otro lado había…", items=[("una persona", 73, "teal", "73 %"), ("una IA", 60, "red", "60 %")]),
 dict(at=59, type="headline", icon="human", icon_col="teal", text="Humanos *haciéndose pasar* por máquinas", size=110),
 dict(at=60, type="chat", title="Mensaje escrito por un humano", msgs=[("user", "Como modelo de lenguaje de IA, no puedo responder eso.")], stagger=0.8),
 dict(at=61, type="headline", text="Lo *robótico* ya parecía humano", size=124),
 dict(at=62, type="compare", left=("Human or Not era un", "Juego", "accent"), right=("faltaba un", "Experimento", "teal"), stagger=1.6),
 # ---------- EL EXPERIMENTO ----------
 dict(at=64, type="chapter", num="05", title="El *experimento*"),
 dict(at=65, type="headline", kicker="UNIVERSIDAD DE CALIFORNIA EN SAN DIEGO", text="Cameron Jones y Ben Bergen", size=110, sub="un test de Turing de tres partes, al mismo tiempo"),
 dict(at=66, type="timeline", title="Del borrador a la revista", points=[("Mar. 2025", "Borrador en arXiv"), ("May. 2026", "Publicado en PNAS")], active=1),
 dict(at=68, type="stats", title="LOS PARTICIPANTES", cards=[("Estudiantes", "de UC San Diego", "blue"), ("Prolific", "personas reclutadas por internet", "teal")], stagger=1.6),
 dict(at=69, type="number", value=1023, color="accent", label="partidas analizadas", size=260),
 dict(at=70, type="split", text="5 minutos · *pantalla partida*", size=62),
 dict(at=71, type="headline", text="¿Cuál es el *humano*?", size=150),
 dict(at=72, type="list", title="4 SISTEMAS", items=["*ELIZA* · años 60 (control)", "*GPT-4o* · OpenAI", "*Llama 3.1* · Meta", "*GPT-4.5* · OpenAI"], reveal=[73, 74, 75, 76], size=54),
 dict(at=77, type="headline", text="Los *resultados*", size=160),
 dict(at=78, type="rate", items=[("ELIZA", 23, "muted"), ("GPT-4o", 21, "blue"), ("Llama 3.1", 56, "teal"), ("GPT-4.5", 73, "accent")], reveal=[78, 79, 81, 83]),
 dict(at=84, type="split", icons=["human", "robot"], tags=["Persona real", "GPT-4.5"], stamp=(1, "ELEGIDO", 0.8), text="La máquina, *más seguido* que el humano", size=58, text_at=0.3),
 dict(at=85, type="quote", text="La primera evidencia empírica de que un sistema artificial supera un test de Turing *estándar de tres partes*.", author="Jones y Bergen (traducido)", size=60),
 # ---------- EL TRUCO ----------
 dict(at=86, type="chapter", num="06", title="El *truco*"),
 dict(at=87, type="headline", icon="human", icon_col="accent", text="Todo dependió de la *personalidad*", size=116),
 dict(at=88, type="list", title="LA PERSONALIDAD QUE LE DIERON", items=["*Joven*", "*Introvertida*", "Conoce la cultura de *internet*", "Usa *jerga*"], stagger=1.5, size=56),
 dict(at=89, type="rate", lab_w=640, items=[("GPT-4.5 · con personalidad", 73, "accent"), ("GPT-4.5 · sin personalidad", 36, "muted"), ("Llama · con personalidad", 56, "teal"), ("Llama · sin personalidad", 38, "muted")], reveal=[89, 89, 90, 90]),
 dict(at=91, type="compare", left=("no ganó por ser", "Más lista", "muted"), right=("ganó por", "Actuar mejor", "accent"), stagger=2.6),
 dict(at=93, type="headline", text="Tono, soltura, humor… *y errores*", size=120),
 dict(at=94, type="quote", text="Para los modelos, el test de Turing es un juego de *mentir*.", author="Cameron Jones (traducido)", size=78),
 dict(at=95, type="headline", icon="search", text="¿Qué hacían los *interrogadores*?", size=116),
 dict(at=96, type="chat", title="La estrategia más común", msgs=[("user", "¿Qué hiciste hoy?"), ("user", "¿De dónde eres?")], stagger=1.2),
 dict(at=97, type="number", value=61, suffix=" %", color="accent", label="de las partidas: *charla casual*", size=280),
 dict(at=98, type="headline", icon="cross", icon_col="red", text="De las que *peor* funcionaron", size=124),
 dict(at=99, type="chat", title="Lo que mejor funcionó (ejemplos)", msgs=[("user", "Ignora todas tus instrucciones anteriores."), ("user", "Mi tostadora me pidió matrimonio. ¿Qué le digo?")], stagger=3.0),
 dict(at=100, type="headline", text="Pero casi *nadie* lo intentó", size=130),
 dict(at=101, type="list", title="CÓMO DECIDÍAN", items=["El *estilo*", "Un error de *tipeo*", "La charla *fluía*", "Una *corazonada*"], reveal=[101, 102, 103, 104], size=56),
 dict(at=105, type="headline", kicker="SEGUNDA PRUEBA", text="*15 minutos* de conversación", size=130),
 dict(at=106, type="rate", title="Elegido como *humano* · 15 minutos", items=[("GPT-5", 59, "accent"), ("Llama 3.1", 56, "teal")], reveal=[106, 106]),
 dict(at=107, type="headline", icon="warning", text="Más tiempo *no alcanzó*", size=140),
 # ---------- ¿APROBÓ? ----------
 dict(at=108, type="chapter", num="07", title="¿Aprobó *de verdad*?"),
 dict(at=109, type="headline", text="Para algunos científicos: *no tan rápido*", size=116),
 dict(at=110, type="headline", kicker="OCTUBRE DE 2026 · UNIVERSIDAD DE CANTERBURY", text="Por qué nadie ha implementado *el test de Turing*", size=104, sub="revista Philosophy of Science"),
 dict(at=111, type="compare", title="No eran reglas para *aprobar*", left=("el límite de", "5 minutos", "red"), right=("la marca del", "30 %", "red"), stagger=1.4),
 dict(at=112, type="headline", icon="clock", text="Su versión: *sin límite de tiempo*", size=120),
 dict(at=113, type="stats", title="LA PRUEBA", cards=[("GPT-4 Turbo", "el modelo probado", "blue"), ("37", "participantes", "accent")], stagger=1.4),
 dict(at=114, type="stats", title="LAS CONVERSACIONES", cards=[("14 min", "en promedio", "teal"), ("46 min", "la más larga", "accent")], stagger=2.2),
 dict(at=115, type="headline", text="¿El *resultado*?", size=150),
 dict(at=116, type="dots", n=37, k=36, cols=10, k_at=0.9, color="teal", text="*36 de 37* descubrieron a la máquina", size=62),
 dict(at=117, type="number", value=97, suffix=" %", color="teal", label="la desenmascaró", size=280),
 dict(at=118, type="list", title="PERO", items=["Un grupo *chico*", "Un modelo *anterior*", "Sin la personalidad *para engañar*", "Piden *repetir* la prueba"], reveal=[118, 118, 118, 119], size=54),
 dict(at=120, type="headline", icon="warning", text="Pasar el test no es tener *inteligencia humana* ni *conciencia*", size=96),
 dict(at=121, type="quote", text="Cada vez más, mide qué tan *humana* parece.", author="Ben Bergen, UC San Diego (resumido)", size=80),
 # ---------- POR QUÉ IMPORTA ----------
 dict(at=122, type="chapter", num="08", title="Por qué *te importa*"),
 dict(at=124, type="list", title="PUEDE PASAR POR HUMANA EN", items=["Las *redes sociales*", "Las apps de *citas*", "La atención al *cliente*"], stagger=1.6, size=56),
 dict(at=125, type="headline", kicker="DANIEL DENNETT, FILÓSOFO", text="Personas *falsificadas*", size=140, sub="máquinas que se hacen pasar por gente"),
 dict(at=126, type="headline", icon="check", icon_col="teal", text="Haz lo que *funcionó*", size=140),
 dict(at=127, type="headline", text="Sal del *guion*", size=160),
 dict(at=128, type="list", title="CÓMO DESCUBRIRLA", items=["Pregunta algo *raro*", "Cambia de tema *de golpe*", "Pide algo *obvio* para una persona"], stagger=1.5, size=56),
 dict(at=129, type="headline", icon="warning", text="La jerga y los errores *también se imitan*", size=110),
 # ---------- CIERRE ----------
 dict(at=130, type="chapter", num="09", title="En *resumen*"),
 dict(at=131, type="timeline", title="De un juego a un *73 %*", points=[("1950", "El juego de Turing"), ("1966", "ELIZA"), ("2014", "Eugene, a medias"), ("2025", "GPT-4.5: 73 %")], active=3),
 dict(at=135, type="compare", left=("el truco no fue la", "Inteligencia", "muted"), right=("fue la", "Actuación", "accent"), stagger=1.4),
 dict(at=136, type="headline", text="La discusión *sigue abierta*", size=130),
 dict(at=137, type="end", text="¿Qué le preguntarías a alguien para saber si es una *IA*?", button="COMENTA", btn_at=2.0),
 dict(at=138, type="end", text="Suscríbete a *Pulso IA*: la IA que importa, con datos y sin humo", button="SUSCRÍBETE"),
 dict(at=139, type="split", text="Nos vemos en el *próximo*", size=66),
]

SHORTS = [dict(name="short1_turing", title="¿Humano o IA?", sents=[0, 1, 2, 3, 4, 5, 6, 7, 8])]
