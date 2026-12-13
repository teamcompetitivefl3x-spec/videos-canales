# Pulso IA · Historia real: AlphaGo vs. Lee Sedol (2016), la jugada 37, el retiro, la revancha humana y el Nobel. "at" = índice de frase.
import math, random
import engine as E
from engine import C, rgba, ease, clamp, font, rrect, tokens, wrap_tokens, draw_rich

CHAPTERS = ["INTRO", "EL JUEGO IMPOSIBLE", "LA MÁQUINA", "LA JUGADA 37", "LA JUGADA 78", "EL ADIÓS",
            "LA REVANCHA HUMANA", "DEL TABLERO AL NOBEL", "CIERRE"]

# ---------- escena propia: tablero de go (ilustración) ----------
N = 19
HOSHI = [(x, y) for x in (3, 9, 15) for y in (3, 9, 15)]

def _opening(seed, n, avoid=None):
    rnd = random.Random(seed); out, used = [], set()
    cands = [(x, y) for x in range(N) for y in range(N)
             if (min(x, N - 1 - x) in (2, 3, 4) or min(y, N - 1 - y) in (2, 3, 4)) and min(x, N - 1 - x) >= 2 and min(y, N - 1 - y) >= 2]
    rnd.shuffle(cands)
    for (x, y) in cands:
        if len(out) >= n: break
        if (x, y) in used: continue
        if avoid and abs(x - avoid[0]) <= 2 and abs(y - avoid[1]) <= 2: continue
        if any(abs(x - a) + abs(y - b) <= 1 for a, b, _ in out) and rnd.random() < 0.6: continue
        out.append((x, y, "b" if len(out) % 2 == 0 else "w")); used.add((x, y))
    return out

def _loop():
    cx, cy = 9, 9
    white = [(cx + dx, cy + dy, "w") for dx, dy in ((0, 0), (1, 0), (0, 1), (-1, 0), (1, 1), (-1, -1), (0, -1), (1, -1), (-1, 1))]
    ring, seen = [], set()
    for k in range(64):
        a = 2 * math.pi * k / 64
        p = (int(round(cx + 4.2 * math.cos(a))), int(round(cy + 4.2 * math.sin(a))))
        if p not in seen: seen.add(p); ring.append((p[0], p[1], "b"))
    distract = [(3, 3, "b"), (15, 15, "b"), (15, 3, "b"), (3, 15, "b"), (16, 3, "w"), (2, 15, "w")]
    seq = []
    for i, st in enumerate(ring):
        seq.append(st)
        if i % 5 == 2 and distract: seq.append(distract.pop(0))
    return white, seq

def _stone(d, x, y, r, col, a=255, ghost=0.0):
    if col == "b":
        d.ellipse([x - r, y - r, x + r, y + r], fill=rgba(C["dark"], a * (1 - ghost)), outline=rgba((150, 160, 200), a), width=max(2, int(r * 0.12)))
    else:
        d.ellipse([x - r, y - r, x + r, y + r], fill=rgba(C["text"], a * (1 - ghost)), outline=rgba(C["text"], a), width=max(2, int(r * 0.12)))

def sc_goboard(ctx, L, sc, t, dur):
    s = ctx.s; d = L.d; W, H = ctx.W, ctx.H
    cap = sc.get("caption")
    if not ctx.v:
        size = (ctx.bot - ctx.top) * 0.95
        bx = (W * (0.32 if cap else 0.5)) - size / 2; by = ctx.mid - size / 2
    else:
        size = ctx.maxw; bx = ctx.cx - size / 2; by = ctx.top + 10 * s
    sp = size / (N + 1)
    p = ease(t / 0.5)
    rrect(d, (bx, by, bx + size, by + size), 24 * s, rgba(C["card"], 255 * p), outline=rgba(C["line"], 255 * p), width=int(3 * s))
    gx = lambda i: bx + sp * (i + 1)
    for i in range(N):
        lw = max(1, int(2 * s))
        d.line([(gx(0), by + sp * (i + 1)), (gx(N - 1), by + sp * (i + 1))], fill=rgba((92, 104, 150), 255 * p), width=lw)
        d.line([(gx(i), by + sp), (gx(i), by + sp * N)], fill=rgba((92, 104, 150), 255 * p), width=lw)
    for (hx, hy) in HOSHI:
        r0 = sp * 0.12; d.ellipse([gx(hx) - r0, by + sp * (hy + 1) - r0, gx(hx) + r0, by + sp * (hy + 1) + r0], fill=rgba((120, 132, 180), 255 * p))
    pos = lambda c, r_: (gx(c), by + sp * (r_ + 1))
    R = sp * 0.46
    mode = sc.get("mode", "move")
    if mode == "move":
        hl = sc["hl"]
        stones = _opening(sc.get("seed", 5), sc.get("n", 26), avoid=hl[:2])
        ft = sc.get("fill", 1.3)
        for k, (c, r_, col) in enumerate(stones):
            q = ease((t - 0.3 - k * ft / len(stones)) / 0.25)
            if q > 0:
                x, y = pos(c, r_); _stone(d, x, y, R * (0.7 + 0.3 * q), col, 255 * q)
        ha = sc.get("hl_at", 1.9)
        q = ease((t - ha) / 0.35)
        if q > 0:
            x, y = pos(hl[0], hl[1])
            pr = R * (1.4 + 0.6 * (0.5 + 0.5 * math.sin((t - ha) * 4)))
            d.ellipse([x - pr, y - pr, x + pr, y + pr], outline=rgba(C[sc.get("hl_col", "accent")], 255 * q), width=max(3, int(5 * s)))
            pop = 1 + 0.35 * (1 - q)
            _stone(d, x, y, R * pop, hl[2], 255 * q)
            d.text((x, y), sc.get("hl_label", ""), font=font("black", R * 0.95), fill=rgba(C["dark"] if hl[2] == "w" else C["accent"], 255 * q), anchor="mm")
    elif mode == "random":
        rnd = random.Random(sc.get("seed", 9)); n = sc.get("n", 70); seen = []
        while len(seen) < n:
            p_ = (rnd.randrange(N), rnd.randrange(N))
            if p_ not in seen: seen.append(p_)
        ft = sc.get("fill", dur * 0.8)
        for k, (c, r_) in enumerate(seen):
            q = ease((t - 0.3 - k * ft / n) / 0.2)
            if q > 0:
                x, y = pos(c, r_); _stone(d, x, y, R * (0.7 + 0.3 * q), "b" if k % 2 == 0 else "w", 255 * q)
    elif mode == "loop":
        white, seq = _loop()
        gt = sc.get("ghost_at", dur * 0.78)
        gq = ease((t - gt) / 0.6)
        for (c, r_, col) in white:
            q = ease((t - 0.3) / 0.4)
            if q > 0:
                x, y = pos(c, r_); _stone(d, x, y, R, col, 255 * q, ghost=gq * 0.85)
        ft = sc.get("fill", dur * 0.6)
        for k, (c, r_, col) in enumerate(seq):
            q = ease((t - 0.8 - k * ft / len(seq)) / 0.2)
            if q > 0:
                x, y = pos(c, r_); _stone(d, x, y, R * (0.7 + 0.3 * q), col, 255 * q)
        if gq > 0:
            x, y = pos(9, 9); pr = sp * 5.3
            d.ellipse([x - pr, y - pr, x + pr, y + pr], outline=rgba(C["red"], 255 * gq), width=max(3, int(5 * s)))
    # rótulo honesto
    d.text((bx + size / 2, by + size + 8 * s), "Ilustración", font=font("m", 22 * s), fill=rgba(C["muted"], 160 * p), anchor="ma")
    if cap:
        f = font("black", sc.get("cap_size", 104) * s)
        if not ctx.v:
            cx_ = W * 0.74; mw = W * 0.40
        else:
            cx_ = ctx.cx; mw = ctx.maxw
        lines = wrap_tokens(tokens(cap), f, mw); lh = f.size * 1.12
        y0 = (ctx.mid - len(lines) * lh / 2) if not ctx.v else (by + size + 60 * s)
        draw_rich(d, lines, f, cx_, y0, lh, reveal=clamp((t - 0.4) / 0.9))
        sub = sc.get("sub")
        if sub:
            fs = font("m", 40 * s)
            draw_rich(d, wrap_tokens(tokens(sub), fs, mw), fs, cx_, y0 + len(lines) * lh + 24 * s, 52 * s, base=C["muted"], alpha=255 * ease((t - 1.0) / 0.5))

E.sc_goboard = sc_goboard

M37 = (14, 9, "b")   # P10: zona abierta del lado derecho
M78 = (10, 8, "w")   # L11: en medio de las posiciones de la máquina

SCENES = [
 # ---------- GANCHO ----------
 dict(at=0, type="headline", icon="clock", kicker="SEÚL · 10 DE MARZO DE 2016", text="Una máquina hace una jugada *casi imposible*", size=96),
 dict(at=1, type="headline", icon="warning", icon_col="red", text="¿Un *error*?", size=190),
 dict(at=2, type="number", value=10000, prefix="1 en ", color="accent", kicker="PROBABILIDAD DE QUE UN HUMANO LA JUGARA", label="según la propia *máquina*", size=190),
 dict(at=3, type="goboard", hl=M37, hl_label="37", caption="La jugada *37*", hl_at=0.9, fill=0.6),
 dict(at=4, type="headline", icon="human", icon_col="teal", text="El principio del fin para una *leyenda*", size=100),
 dict(at=5, type="headline", icon="cross", icon_col="red", kicker="3 AÑOS DESPUÉS", text="El campeón se *retira*", size=130),
 dict(at=6, type="headline", text="Pero esto *no termina* así", size=130),
 dict(at=7, type="list", title="LO QUE VIENE", items=["Un *aficionado* vence a la máquina", "Un premio *Nobel*"], stagger=1.4),
 dict(at=8, type="headline", text="De *principio* a fin", size=150),
 # ---------- EL JUEGO ----------
 dict(at=9, type="chapter", num="01", title="El juego *imposible*"),
 dict(at=9.5, type="headline", icon="search", text="Primero, el *juego*", size=150),
 dict(at=10, type="headline", kicker="SE LLAMA", text="*GO*", size=280),
 dict(at=11, type="headline", icon="clock", kicker="NACIÓ EN CHINA", text="Hace *miles* de años", size=130, sub="y sus reglas son muy simples"),
 dict(at=12, type="goboard", mode="random", n=40, seed=4, caption="19 × 19 *líneas*", sub="piedras blancas y negras"),
 dict(at=13, type="headline", icon="check", icon_col="teal", text="Gana quien rodea más *territorio*", size=104),
 dict(at=14, type="headline", text="Simple de *explicar*", size=150),
 dict(at=15, type="headline", icon="warning", icon_col="red", text="Casi imposible de *dominar*", size=130),
 dict(at=16, type="headline", icon="bolt", text="Más posiciones posibles que *átomos en el universo*", size=96),
 dict(at=17, type="headline", icon="robot", kicker="1997 · AJEDREZ", text="Deep Blue vence a *Kaspárov*", size=120),
 dict(at=18, type="headline", text="El go era *otra cosa*", size=150),
 dict(at=19, type="compare", left=("ajedrez", "Calcular", "blue"), right=("go", "Intuición", "accent"), stagger=3.2),
 dict(at=22, type="headline", icon="human", icon_col="teal", text="Algo muy parecido a la *intuición*", size=110),
 dict(at=23, type="headline", icon="robot", kicker="DURANTE DÉCADAS", text="El gran desafío *pendiente* de la IA", size=104),
 dict(at=24, type="headline", icon="cross", icon_col="red", text="Ninguna máquina le había ganado a un *profesional*", size=96, sub="en igualdad de condiciones"),
 # ---------- LA MÁQUINA ----------
 dict(at=25, type="chapter", num="02", title="La *máquina*"),
 dict(at=25.5, type="headline", icon="robot", kicker="LONDRES · COMPRADO POR GOOGLE", text="*DeepMind*", size=190),
 dict(at=26, type="headline", icon="human", icon_col="teal", kicker="DEMIS HASSABIS · DIRECTOR", text="Jugar como un humano… y después *mejor*", size=92),
 dict(at=27, type="headline", icon="robot", text="Nace *AlphaGo*", size=180),
 dict(at=28, type="list", title="CÓMO APRENDIÓ", items=["De partidas de *personas*", "Jugando contra *sí misma*"], stagger=2.2),
 dict(at=30, type="headline", icon="human", kicker="OCTUBRE 2015", text="Contra *Fan Hui*", size=150, sub="tres veces campeón europeo"),
 dict(at=31, type="number", value=5, suffix=" a 0", color="accent", kicker="RESULTADO", label="para *AlphaGo*", size=240),
 dict(at=32, type="headline", icon="check", icon_col="teal", text="Primera vez contra un *profesional*", size=110, sub="en igualdad de condiciones"),
 dict(at=33, type="headline", icon="clock", text="Se creía que faltaba *una década*", size=110),
 dict(at=34, type="headline", text="Pero faltaba el *mejor*", size=140),
 dict(at=35, type="headline", icon="search", text="Había que enfrentar a una *leyenda*", size=110),
 dict(at=36, type="headline", icon="human", icon_col="teal", kicker="LA LEYENDA", text="*Lee Sedol*", size=200),
 dict(at=37, type="number", value=18, suffix=" títulos", color="accent", kicker="LEE SEDOL · COREA DEL SUR", label="*internacionales*", size=220),
 dict(at=38, type="bars", title="Títulos internacionales (febrero de 2016)", items=[("Lee Chang-ho", 21, "blue"), ("Lee Sedol", 18, "accent")]),
 dict(at=39, type="headline", icon="check", icon_col="teal", text="Uno de los más grandes de la *era moderna*", size=100),
 dict(at=40, type="stats", title="EL DUELO · SEÚL, MARZO 2016", cards=[("5", "partidas", "accent"), ("US$ 1 M", "de premio", "teal")], stagger=1.6),
 dict(at=41, type="number", value=200, prefix="+", suffix=" M", color="teal", kicker="PERSONAS EN TODO EL MUNDO", label="siguieron el *duelo*", size=220),
 # ---------- JUGADA 37 ----------
 dict(at=42, type="chapter", num="03", title="La jugada *37*"),
 dict(at=43, type="headline", icon="robot", kicker="9 DE MARZO · PARTIDA 1", text="Gana *AlphaGo*", size=170),
 dict(at=45, type="headline", text="Quedan *cuatro*", size=170),
 dict(at=46, type="headline", icon="clock", kicker="10 DE MARZO", text="Partida *2*", size=180),
 dict(at=48, type="headline", icon="bolt", text="Jugada *37*", size=210),
 dict(at=49, type="goboard", hl=M37, hl_label="37", caption="Una zona *abierta*", sub="donde casi ningún profesional jugaría", hl_at=1.8),
 dict(at=50, type="headline", icon="warning", text="*Desconcierto*", size=170),
 dict(at=51, type="headline", icon="cross", icon_col="red", text="¿Se *equivocó*?", size=170),
 dict(at=52, type="headline", icon="human", icon_col="teal", kicker="FAN HUI · EN SEÚL", text="El campeón que ya le había *perdido*", size=100),
 dict(at=53, type="quote", text="No es una jugada humana. Nunca vi a un humano hacer esta jugada. *Qué hermosa.*", author="Fan Hui, según Wired (traducción)", size=70),
 dict(at=56, type="headline", text="¿Qué tan *rara* era?", size=160),
 dict(at=57, type="number", value=10000, prefix="1 en ", color="accent", kicker="SEGÚN DEEPMIND", label="probabilidad de que la jugara un *humano*", size=190),
 dict(at=58, type="headline", icon="robot", text="La máquina lo *sabía*", size=150),
 dict(at=59, type="headline", text="Y la hizo *igual*", size=170),
 dict(at=60, type="headline", icon="cross", icon_col="red", text="Lee Sedol se *rinde*", size=140),
 dict(at=61, type="headline", icon="bolt", text="Una jugada *legendaria*", size=140),
 dict(at=62, type="headline", icon="robot", kicker="12 DE MARZO · PARTIDA 3", text="Gana *AlphaGo*", size=170),
 dict(at=65, type="number", value=3, suffix=" a 0", color="red", kicker="EL MARCADOR", label="el duelo ya estaba *decidido*", size=240),
 # ---------- JUGADA 78 ----------
 dict(at=67, type="chapter", num="04", title="La jugada *78*"),
 dict(at=68, type="headline", icon="clock", kicker="13 DE MARZO · PARTIDA 4", text="Solo queda el *orgullo*", size=130),
 dict(at=70, type="headline", icon="bolt", text="Lo *impensado*", size=180),
 dict(at=71, type="goboard", hl=M78, hl_label="78", hl_col="teal", seed=11, n=40, caption="Jugada *78*", sub="en medio de las piedras de la máquina", hl_at=1.6),
 dict(at=72, type="quote", text="Una *jugada divina*.", author="Gu Li, gran jugador chino", size=90),
 dict(at=73, type="number", value=10000, prefix="1 en ", color="teal", kicker="OTRA VEZ", label="pero esta vez la jugó el *humano*", size=190),
 dict(at=76, type="headline", icon="warning", icon_col="red", text="AlphaGo se *equivoca*", size=140),
 dict(at=77, type="headline", icon="cross", icon_col="red", text="Jugadas cada vez más *extrañas*", size=110, sub="hasta que se rindió"),
 dict(at=78, type="headline", icon="check", icon_col="teal", text="Gana *Lee Sedol*", size=160),
 dict(at=79, type="quote", text="Lee Sedol perdió, pero *la humanidad no*.", author="Lee Sedol, marzo de 2016 (traducción)", size=84),
 dict(at=80, type="headline", icon="robot", kicker="15 DE MARZO · PARTIDA 5", text="Gana *AlphaGo*", size=170),
 dict(at=83, type="compare", title="Resultado final", left=("AlphaGo", "4", "accent"), right=("Lee Sedol", "1", "teal"), stagger=0.8),
 dict(at=84, type="stats", title="EL PREMIO DE US$ 1 M, DONADO A", cards=[("Ciencia", "educación científica", "teal"), ("Go", "organizaciones de go", "blue"), ("UNICEF", "infancia", "accent")], stagger=1.3),
 dict(at=85, type="headline", icon="human", icon_col="teal", text="El único humano que le *ganó una partida*", size=104),
 # ---------- EL ADIÓS ----------
 dict(at=86, type="chapter", num="05", title="El *adiós*"),
 dict(at=86.5, type="headline", icon="robot", text="La máquina *no se detuvo*", size=130),
 dict(at=87, type="headline", icon="robot", kicker="ALPHAGO MASTER", text="Vence al número uno: *Ke Jie*", size=110),
 dict(at=88, type="headline", icon="warning", kicker="OCTUBRE 2017", text="*AlphaGo Zero*", size=180),
 dict(at=89, type="headline", icon="cross", icon_col="red", text="Cero partidas *humanas*", size=140),
 dict(at=90, type="goboard", mode="random", n=80, seed=7, caption="Aprende *sola*", sub="jugando contra sí misma"),
 dict(at=91, type="headline", icon="clock", kicker="TRAS 3 DÍAS DE ENTRENAMIENTO", text="Contra la versión que venció a *Lee Sedol*", size=96),
 dict(at=92, type="number", value=100, suffix=" a 0", color="accent", kicker="ALPHAGO ZERO VS. ALPHAGO", label="aprendiendo *sola*", size=220),
 dict(at=93, type="timeline", title="AlphaGo Zero", points=[("Día 0", "Juega al azar"), ("Día 3", "100 a 0"), ("Día 40", "Supera a Master")], active=2),
 dict(at=94, type="headline", icon="bolt", text="Miles de años de go, superados por una máquina que *aprendió sola*", size=86),
 dict(at=95, type="headline", icon="human", icon_col="teal", kicker="NOVIEMBRE 2019 · 36 AÑOS", text="Lee Sedol se *retira*", size=140),
 dict(at=96, type="quote", text="Aunque llegue a ser el número uno, hay una entidad que *no puede ser derrotada*.", author="Lee Sedol a la agencia Yonhap, noviembre de 2019 (traducción)", size=70),
 dict(at=97, type="headline", icon="search", text="Una confesión *inesperada*", size=130),
 dict(at=98, type="headline", icon="code", kicker="SEGÚN LEE SEDOL", text="Su victoria: ¿un *error en el código*?", size=100),
 dict(at=99, type="headline", icon="robot", kicker="DICIEMBRE 2019", text="Último duelo: *HanDol*", size=130),
 dict(at=100, type="compare", title="Contra HanDol", left=("con 2 piedras de ventaja", "Ganó", "teal"), right=("las otras dos partidas", "Perdió", "red"), stagger=1.8),
 dict(at=102, type="quote", text="Perder contra la IA, en cierto sentido, significó que *todo mi mundo se derrumbaba*.", author="Lee Sedol al New York Times, 2024 (traducción)", size=70),
 dict(at=103, type="headline", icon="cross", icon_col="red", text="Ya no podía *disfrutar*", size=140, sub="así que se retiró"),
 # ---------- REVANCHA ----------
 dict(at=105, type="chapter", num="06", title="La *revancha* humana"),
 dict(at=105.5, type="headline", text="Parece una historia *triste*", size=130),
 dict(at=107, type="headline", icon="bolt", text="Lo más *interesante*", size=150),
 dict(at=108, type="number", value=5800000, prefix="+", color="accent", kicker="MINKYU SHIN Y SU EQUIPO", label="jugadas de *profesionales* analizadas", size=170),
 dict(at=109, type="headline", icon="clock", kicker="1950 → 2021", text="*71 años* de partidas", size=140),
 dict(at=110, type="headline", icon="robot", text="Una IA mide cada *decisión*", size=130),
 dict(at=111, type="headline", icon="clock", kicker="DURANTE 66 AÑOS", text="El nivel humano: *plano*", size=130),
 dict(at=112, type="headline", icon="check", icon_col="teal", text="Después de AlphaGo: *sube*", size=130),
 dict(at=113, type="list", title="LOS HUMANOS EMPEZARON A…", items=["Tomar *mejores decisiones*", "Probar jugadas *nunca vistas*"], stagger=1.5),
 dict(at=115, type="bars", title="Partidas con combinaciones nunca vistas", items=[("2015", 63, "blue", "63 %"), ("2018", 88, "accent", "88 %")]),
 dict(at=117, type="headline", icon="check", icon_col="teal", kicker="ESTUDIO PUBLICADO EN 2023", text="La máquina no nos volvió *peores*", size=104),
 dict(at=118, type="headline", icon="bolt", text="Nos empujó a *innovar*", size=140),
 dict(at=119, type="headline", icon="warning", kicker="FEBRERO 2023", text="Algo *más sorprendente*", size=130),
 dict(at=120, type="headline", icon="human", icon_col="teal", kicker="KELLIN PELRINE · AFICIONADO", text="Contra *KataGo*", size=150, sub="una de las IA de go más fuertes"),
 dict(at=121, type="number", value=14, suffix=" de 15", color="teal", kicker="PARTIDAS GANADAS", label="un *aficionado* contra la máquina", size=220),
 dict(at=122, type="headline", text="¿Cómo lo *hizo*?", size=170),
 dict(at=123, type="headline", icon="robot", text="Con ayuda de *otra máquina*", size=130),
 dict(at=124, type="headline", icon="search", kicker="FAR AI", text="Un programa para buscar *debilidades*", size=110),
 dict(at=125, type="number", value=1000000, prefix="+", color="accent", kicker="PARTIDAS JUGADAS", label="hasta encontrar un *punto ciego*", size=180),
 dict(at=126, type="goboard", mode="loop", caption="El *anillo*", sub="mientras la distrae en otras zonas"),
 dict(at=127, type="compare", left=("un humano", "Lo nota", "teal"), right=("la máquina", "No lo ve", "red"), stagger=1.2),
 dict(at=129, type="headline", icon="check", icon_col="teal", text="Sin ayuda de *computadora*", size=130),
 dict(at=130, type="headline", icon="check", icon_col="teal", text="También venció a *Leela Zero*", size=120),
 dict(at=131, type="quote", text="Como humano, sería bastante *fácil de detectar*.", author="Kellin Pelrine (traducción)", size=80),
 dict(at=132, type="headline", icon="warning", text="La *lección*", size=170),
 dict(at=133, type="headline", icon="robot", text="Sobrehumana… y con *agujeros*", size=120),
 # ---------- NOBEL ----------
 dict(at=134, type="chapter", num="07", title="Del tablero al *Nobel*"),
 dict(at=134.5, type="headline", icon="search", text="¿Y *DeepMind*?", size=160),
 dict(at=135, type="headline", icon="bolt", text="Algo más importante que un *juego*", size=110),
 dict(at=136, type="headline", kicker="SU SIGUIENTE GRAN PROYECTO", text="*AlphaFold*", size=200),
 dict(at=137, type="headline", icon="search", text="Predice la forma de las *proteínas*", size=110, sub="las piezas que hacen funcionar a todos los seres vivos"),
 dict(at=138, type="headline", icon="clock", text="Un problema de *décadas*", size=140),
 dict(at=139, type="headline", icon="check", icon_col="teal", kicker="PREMIO NOBEL DE QUÍMICA 2024", text="Demis Hassabis y *John Jumper*", size=110),
 dict(at=140, type="headline", text="La historia *sigue*", size=160),
 dict(at=141, type="headline", icon="bolt", kicker="11 DE DICIEMBRE DE 2026", text="*AlphaFold Kinome*", size=150, sub="cómo se pasan señales las proteínas en la célula"),
 dict(at=142, type="stats", title="ALPHAFOLD KINOME", cards=[("+150 M", "predicciones", "accent"), ("6", "especies", "teal")], stagger=1.5),
 dict(at=143, type="timeline", title="Del tablero al Nobel", points=[("2016", "La jugada 37"), ("2017", "AlphaGo Zero"), ("2024", "Nobel de Química")], active=2),
 dict(at=144, type="goboard", hl=M37, hl_label="37", caption="Todo empezó *aquí*", hl_at=0.8, fill=0.5),
 # ---------- CIERRE ----------
 dict(at=145, type="headline", text="¿Quién *ganó*?", size=180),
 dict(at=146, type="compare", left=("la máquina", "El duelo", "accent"), right=("los humanos", "Jugar mejor", "teal"), stagger=1.6),
 dict(at=148, type="headline", icon="warning", text="Hasta la IA más fuerte tiene *puntos ciegos*", size=100),
 dict(at=149, type="headline", icon="human", icon_col="teal", text="Perdió *cuatro* partidas", size=130),
 dict(at=150, type="headline", icon="bolt", text="La jugada *78*: una de las más *hermosas*", size=104),
 dict(at=151, type="end", text="Si fueras Lee Sedol, ¿te habrías *retirado*?", button="COMENTA", btn_at=0.6),
 dict(at=153, type="end", text="Suscríbete a *Pulso IA*: la IA que importa, con datos y sin humo", button="SUSCRÍBETE"),
 dict(at=154, type="headline", text="Nos vemos en el *próximo*", size=110),
]

SHORTS = [
 dict(name="short1_jugada37", title="La jugada 37", sents=[0, 1, 2, 3]),
]
