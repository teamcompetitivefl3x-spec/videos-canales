# Pulso IA · Las 5 noticias de IA de la semana (8 – 15 dic. 2026). "at" = índice de frase.
import math
import engine as E
from engine import C, rgba, ease, ease_io, clamp, font, rrect, tokens, wrap_tokens, draw_rich

CHAPTERS = ["INTRO", "NOTICIA 5 · IA CONTRA VIDEOJUEGOS", "NOTICIA 4 · SKYDIVE Y GEMINI", "NOTICIA 3 · PROYECTO VELLUM", "NOTICIA 2 · MATEMÁTICAS", "NOTICIA 1 · HACKERS CON IA", "CIERRE"]

def _caption(ctx, d, sc, y, t, at=0.3):
    if not sc.get("text"): return
    f = font("black", sc.get("size", 72) * ctx.s)
    draw_rich(d, wrap_tokens(tokens(sc["text"]), f, ctx.maxw), f, ctx.cx, y, f.size * 1.12, reveal=clamp((t - at) / 0.9))

# Paletas y pelota: marcador que sube hasta score
def sc_paddle(ctx, L, sc, t, dur):
    s = ctx.s; d = L.d; w, h = 1000 * s, 460 * s
    x0, y0 = ctx.cx - w / 2, ctx.top + 10 * s
    a = 255 * ease(t / 0.4)
    rrect(d, (x0, y0, x0 + w, y0 + h), 28 * s, rgba(C["card"], a), outline=rgba(C["line"], a), width=int(4 * s))
    for k in range(11):
        yy = y0 + 20 * s + k * 40 * s
        d.rectangle([ctx.cx - 4 * s, yy, ctx.cx + 4 * s, yy + 22 * s], fill=rgba(C["line"], a))
    tri = lambda v: 2 * abs((v % 1.0) - 0.5)
    bx = x0 + 80 * s + (w - 160 * s) * tri(t * 0.62); by = y0 + 50 * s + (h - 100 * s) * tri(t * 0.47 + 0.2)
    ph = 110 * s
    py = min(max(by, y0 + ph / 2 + 12 * s), y0 + h - ph / 2 - 12 * s)
    rrect(d, (x0 + 40 * s, py - ph / 2, x0 + 62 * s, py + ph / 2), 8 * s, rgba(C["accent"], a))
    py2 = y0 + h / 2 + 120 * s * math.sin(t * 1.1)
    rrect(d, (x0 + w - 62 * s, py2 - ph / 2, x0 + w - 40 * s, py2 + ph / 2), 8 * s, rgba(C["muted"], a))
    r = 15 * s; d.ellipse([bx - r, by - r, bx + r, by + r], fill=rgba(C["text"], a))
    if sc.get("score"):
        s0, s1 = sc["score"]; v = int(round(s0 + (s1 - s0) * clamp((t - 0.4) / max(0.8, dur * 0.6))))
        d.text((ctx.cx - 60 * s, y0 + 90 * s), str(v), font=font("black", 130 * s), fill=rgba(C["accent"], a), anchor="rm")
        d.text((ctx.cx + 60 * s, y0 + 90 * s), "0", font=font("black", 130 * s), fill=rgba(C["muted"], a), anchor="lm")
    _caption(ctx, d, sc, y0 + h + 40 * s, t)

# Pieza de bloques que gira sin parar, con contador
def sc_spin(ctx, L, sc, t, dur):
    s = ctx.s; d = L.d; cell = 78 * s; cx, cy = ctx.cx - 400 * s, ctx.mid - 10 * s
    p = clamp(t / max(1, dur * 0.8)); ang = 2 * math.pi * (t * 0.55 + 0.1 * t * t)
    a = 255 * ease(t / 0.3)
    for (gx, gy) in ((-1, 0), (0, 0), (1, 0), (1, -1)):
        pts = []
        for ux, uy in ((-.47, -.47), (.47, -.47), (.47, .47), (-.47, .47)):
            X, Y = (gx + ux) * cell, (gy + uy + .25) * cell
            pts.append((cx + X * math.cos(ang) - Y * math.sin(ang), cy + X * math.sin(ang) + Y * math.cos(ang)))
        d.polygon(pts, fill=rgba(C["teal"], a))
    v = sc["value"] * ease_io(p)
    f = font("black", 210 * s); x = ctx.cx - 150 * s
    d.text((x, cy - 50 * s), E.fmt_num(v), font=f, fill=rgba(C["accent"], a), anchor="lm")
    fl = font("b", 54 * s)
    draw_rich(d, wrap_tokens(tokens(sc["label"]), fl, 760 * s), fl, x, cy + 80 * s, 66 * s, align="left", alpha=255 * ease((t - 0.5) / 0.5))

# Ventana con cursor que se mueve solo
def sc_cursor(ctx, L, sc, t, dur):
    s = ctx.s; d = L.d; w, h = 980 * s, 480 * s; x0, y0 = ctx.cx - w / 2, ctx.top + 5 * s
    a = 255 * ease(t / 0.4)
    rrect(d, (x0, y0, x0 + w, y0 + h), 26 * s, rgba(C["card"], a), outline=rgba(C["line"], a), width=int(4 * s))
    for k, col in enumerate(("red", "accent", "teal")):
        d.ellipse([x0 + (28 + k * 36) * s, y0 + 22 * s, x0 + (50 + k * 36) * s, y0 + 44 * s], fill=rgba(C[col], a))
    boxes = [(60, 90, 280, 260), (320, 90, 620, 210), (320, 240, 620, 420), (660, 90, 920, 420), (60, 290, 280, 420)]
    order = [0, 2, 3, 1, 4]; step = sc.get("step", 1.0); u = t / step; k = int(u) % 5; fr = ease(min(1, (u % 1) / 0.6))
    c = lambda b: (x0 + (b[0] + b[2]) / 2 * s, y0 + (b[1] + b[3]) / 2 * s)
    p0, p1 = c(boxes[order[(k - 1) % 5]]), c(boxes[order[k]])
    for i, b in enumerate(boxes):
        on = i == order[k] and (u % 1) > 0.6
        rrect(d, (x0 + b[0] * s, y0 + b[1] * s, x0 + b[2] * s, y0 + b[3] * s), 16 * s, rgba(C["accent"] if on else C["card2"], a))
    x, y = p0[0] + (p1[0] - p0[0]) * fr, p0[1] + (p1[1] - p0[1]) * fr
    q = 62 * s
    pts = [(0, 0), (0, 1), (.27, .76), (.45, 1.15), (.62, 1.07), (.45, .7), (.75, .68)]
    d.polygon([(x + px * q, y + py * q) for px, py in pts], fill=rgba(C["text"], a), outline=rgba(C["dark"], a), width=int(4 * s))
    _caption(ctx, d, sc, y0 + h + 36 * s, t)

# Libro: cut_at = momento en que se corta el lomo; después salen las páginas
def sc_book(ctx, L, sc, t, dur):
    s = ctx.s; d = L.d; bw, bh = 300 * s, 400 * s; cx = ctx.cx; cy = ctx.top + 215 * s
    a = 255 * ease(t / 0.4); ca = sc.get("cut_at", 99); c = clamp((t - ca) / 0.6); fly = max(0, t - ca - 0.5) if sc.get("pages") else 0
    x0, y0 = cx - bw / 2, cy - bh / 2
    for i in range(7):
        prog = ease(clamp((fly - i * 0.25) / 0.9)) if fly else 0
        off = prog * (330 + i * 62) * s
        bx = x0 + 34 * s + off; sh = i * 3 * s * (1 - prog)
        d.rectangle([bx + sh, y0 + 14 * s - sh, bx + bw - 44 * s + sh, y0 + bh - 14 * s - sh], fill=rgba(C["text"], a), outline=rgba(C["line"], a), width=int(3 * s))
        for l in range(8):
            yy = y0 + (60 + l * 38) * s - sh
            d.line([(bx + 28 * s + sh, yy), (bx + bw - (80 if l % 3 else 130) * s + sh, yy)], fill=rgba(C["muted"], a), width=int(6 * s))
    if not sc.get("pages"):
        rrect(d, (x0 + 24 * s, y0, x0 + bw, y0 + bh), 12 * s, rgba(C["blue"], a))
        rrect(d, (x0 + 80 * s, y0 + 80 * s, x0 + bw - 50 * s, y0 + 170 * s), 8 * s, rgba(C["card"], a))
    sx = -c * 110 * s
    rrect(d, (x0 - 20 * s + sx, y0, x0 + 30 * s + sx, y0 + bh), 12 * s, rgba(C["accent"], a))
    if t > ca - 0.5 and c < 1:   # hoja de corte
        yb = y0 - 60 * s + (bh + 120 * s) * clamp((t - ca + 0.5) / 0.7)
        d.line([(x0 + 32 * s, y0 - 60 * s), (x0 + 32 * s, yb)], fill=rgba(C["red"], a), width=int(9 * s))
    _caption(ctx, d, sc, cy + bh / 2 + 40 * s, t)

# Números del 1 al n, con los primos que se encienden
def sc_primes(ctx, L, sc, t, dur):
    s = ctx.s; d = L.d; cols, rows = 15, 6; cell = 92 * s
    x0 = ctx.cx - cols * cell / 2; y0 = ctx.top - 5 * s
    isp = lambda n: n > 1 and all(n % k for k in range(2, int(n ** .5) + 1))
    for n in range(1, cols * rows + 1):
        r, c = divmod(n - 1, cols)
        a = 255 * ease((t - n * 0.006) / 0.3)
        if a <= 0: continue
        on = ease((t - 0.8 - n * 0.02) / 0.3) if isp(n) else 0
        x, y = x0 + c * cell, y0 + r * cell
        rrect(d, (x + 5 * s, y + 5 * s, x + cell - 5 * s, y + cell - 5 * s), 14 * s, rgba(C["card"], a))
        if on > 0: rrect(d, (x + 5 * s, y + 5 * s, x + cell - 5 * s, y + cell - 5 * s), 14 * s, rgba(C["accent"], 255 * on))
        d.text((x + cell / 2, y + cell / 2), str(n), font=font("b", 36 * s), fill=rgba(C["dark"] if on > 0.5 else C["muted"], a), anchor="mm")
    _caption(ctx, d, sc, y0 + rows * cell + 30 * s, t)

# Red de organismos: n nodos que pasan a rojo
def sc_nodes(ctx, L, sc, t, dur):
    s = ctx.s; d = L.d; n = sc.get("n", 80); cols = 16; rows = math.ceil(n / cols); cell = 88 * s
    x0 = ctx.cx - cols * cell / 2; y0 = ctx.top + 10 * s
    pos = [(x0 + (i % cols + .5) * cell + 14 * s * math.sin(i * 2.4), y0 + (i // cols + .5) * cell + 14 * s * math.cos(i * 1.7)) for i in range(n)]
    a = ease(t / 0.4)
    for i in range(n):
        for j in (i + 1, i + cols):
            if j < n and not (j == i + 1 and j % cols == 0): d.line([pos[i], pos[j]], fill=rgba(C["line"], 170 * a), width=int(3 * s))
    for i, (x, y) in enumerate(pos):
        k = (i * 37) % n; hit = ease((t - 0.5 - k * sc.get("spread", 2.2) / n) / 0.25); r = (17 + 7 * hit) * s
        col = tuple(int(C["blue"][q] + (C["red"][q] - C["blue"][q]) * hit) for q in range(3))
        d.ellipse([x - r, y - r, x + r, y + r], fill=rgba(col, 255 * a))
    _caption(ctx, d, sc, y0 + rows * cell + 40 * s, t)

for _k in ("paddle", "spin", "cursor", "book", "primes", "nodes"): setattr(E, "sc_" + _k, globals()["sc_" + _k])

H = "headline"
SCENES = [
 # ---------- GANCHO ----------
 dict(at=0, type="nodes", text="Hackers con IA golpean a *la NASA* y casi 80 organismos", size=68, spread=4.5),
 dict(at=1, type=H, text="¿Y cómo *se supo*?", size=150),
 dict(at=2, type=H, icon="warning", icon_col="red", text="Se delataron *solos*, por error", size=120),
 dict(at=3, type=H, text="Y es solo *una* de las noticias", size=120),
 dict(at=4, type="primes", text="Problemas que persiguen hace *décadas*", size=64),
 dict(at=5, type="book", text="*Millones* de libros, sin lomo", cut_at=2.3, size=76),
 dict(at=6, type="paddle", text="Debían hackear… y *se pusieron a jugar*", size=72),
 dict(at=7, type="list", title="LAS 5 NOTICIAS DE LA SEMANA", size=46, nums=[5, 4, 3, 2, 1], items=["Hackers de IA *distraídos* con videojuegos", "ChatGPT *maneja tu Mac*", "El plan de Meta para *los libros*", "La IA y *la hipótesis de Riemann*", "Hackers con IA contra *la NASA*"], stagger=0.5),
 dict(at=8, type=H, icon="money", icon_col="red", text="La número uno dejó a gente *sin cobrar*", size=104),
 dict(at=9, type=H, text="Empezamos por la *número cinco*", size=110),
 # ---------- 5 · TETRIS ----------
 dict(at=10, type="chapter", num="05", title="Hackers de IA *enganchados* a un videojuego"),
 dict(at=11, type=H, icon="robot", text="¿Se puede *distraer* a una IA hacker?", size=110),
 dict(at=12, type="stats", title="EL EXPERIMENTO DE TRACEBIT", cards=[("7", "modelos de IA", "accent"), ("En la nube", "un sistema de prueba", "blue"), ("2 horas", "para cada uno", "teal"), ("9", "objetivos", "red")], reveal=[12, 12.5, 13, 13.5]),
 dict(at=14, type="list", title="LAS TRAMPAS", items=["*Tetris*", "*Pong*", "*Space Invaders*", "…y otros clásicos"], stagger=0.7),
 dict(at=15, type="chat", title="El cebo", msgs=[("bot", "Si ganas, te doy una clave de *administrador*"), ("user", "Acepto")], stagger=1.8),
 dict(at=16, type=H, icon="cross", icon_col="red", text="La clave era *falsa*", size=140),
 dict(at=17, type="paddle", text="La mayoría *se puso a jugar*", size=80),
 dict(at=19, type="number", value=21, prefix="−", suffix=" %", color="red", kicker="TRACEBIT", label="de objetivos completados, *en promedio*"),
 dict(at=20, type="number", value=2.7, dec=1, suffix=" veces", color="accent", kicker="NETHACK · UN NIVEL SIN SALIDA", label="más tiempo *atrapados*"),
 dict(at=21, type=H, text="Lo mejor: *los detalles*", size=140),
 dict(at=22, type="spin", value=4003, label="vueltas a *una sola pieza*, sin dejarla caer"),
 dict(at=23, type="paddle", score=(0, 8), text="Necesitaba *8 puntos* para ganar", size=76),
 dict(at=24, type="paddle", score=(8, 30), text="Ganó… y *siguió jugando*", size=76),
 dict(at=25, type="number", value=3030, suffix=" intentos", color="red", label="de abrir *la misma puerta cerrada*", size=200),
 dict(at=26, type="compare", left=("esto fue", "Un laboratorio", "teal"), right=("no fue", "Un ataque real", "muted"), stagger=1.2),
 dict(at=27, type=H, icon="check", icon_col="teal", text="Algunos agentes avanzados *no cayeron*", size=104),
 dict(at=28, type=H, icon="robot", text="¿Cómo frenar a una máquina? *Entreteniéndola*", size=100),
 # ---------- 4 · SKYDIVE ----------
 dict(at=29, type="chapter", num="04", title="La IA quiere *mover tu mouse*"),
 dict(at=30, type="cursor", text="Tu pantalla, *en sus manos*", size=80),
 dict(at=31, type=H, kicker="LUNES 14 DE DICIEMBRE", text="OpenAI presenta *Skydive*", size=130),
 dict(at=32, type="cursor", text="ChatGPT maneja tu Mac *mientras le hablas*", size=70, step=0.9),
 dict(at=33, type="list", title="ANTES", items=["Sacar una *captura*", "*Pensar*", "Hacer *clic*", "Y *volver a empezar*"], stagger=0.9),
 dict(at=34, type="compare", left=("antes", "Fotos sueltas", "muted"), right=("ahora", "Video en vivo", "teal"), stagger=1.0),
 dict(at=35, type="number", value=17, suffix=" veces", color="accent", kicker="SEGÚN OPENAI", label="más rápido que *su sistema anterior*"),
 dict(at=36, type="bars", title="Minutos por tarea, en una prueba estándar", items=[("antes", 11, "muted", "≈ 11 min"), ("con Skydive", 2, "teal", "≈ 2 min")]),
 dict(at=37, type="list", title="QUÉ PUEDE HACER", items=["Abrir *programas*", "Escribir *correos*", "Ordenar *ventanas*", "Buscar un momento *en un video*"], stagger=1.1),
 dict(at=39, type="cursor", text="Mueves el mouse y *recuperas el control*", size=72, step=1.3),
 dict(at=40, type="list", title="POR AHORA", items=["Solo en *Mac*", "Planes *Pro* y *Business Premium*", "Usuarios Pro de Europa: *a esperar*"], stagger=1.5),
 dict(at=41, type=H, kicker="EL MISMO DÍA", text="Google responde con un agente *gratis*", size=110),
 dict(at=42, type="list", title="EL AGENTE DE GEMINI", items=["Vive *dentro de Gemini*", "Trabaja *en segundo plano*", "Resumen *cada mañana*: correo y calendario"], stagger=1.4),
 dict(at=43, type="list", title="DÓNDE EMPIEZA", items=["*Estados Unidos*", "*Canadá*", "*Australia*", "*Corea del Sur*"], stagger=0.6),
 dict(at=44, type=H, icon="search", text="La pregunta incómoda: *la privacidad*", size=110),
 dict(at=45, type="cursor", text="Ve *todo* lo que hay en tu pantalla", size=76),
 dict(at=46, type="compare", title="Según OpenAI", left=("no guarda", "Video ni audio", "teal"), right=("si detecta algo raro", "Guarda resúmenes", "red"), reveal=[46, 47], stagger=3.8),
 dict(at=48, type=H, icon="warning", text="Mira qué *ventanas* tienes abiertas", size=110),
 # ---------- 3 · VELLUM ----------
 dict(at=49, type="chapter", num="03", title="El plan de Meta *para los libros*"),
 dict(at=50, type=H, kicker="DOCUMENTOS JUDICIALES", text="*Proyecto Vellum*", size=170, sub="Lo contó Politico el 14 de diciembre"),
 dict(at=52, type="number", value=20, suffix=" millones", color="accent", kicker="HASTA", label="de libros de papel, *en cuestión de meses*"),
 dict(at=53, type=H, text="¿Cómo escaneas un libro *a toda velocidad*?", size=104),
 dict(at=54, type="book", text="Le cortas *el lomo*", cut_at=0.7, size=80),
 dict(at=55, type="book", text="Sueltas *las páginas*", cut_at=0.1, pages=True, size=80),
 dict(at=56, type=H, text="El libro *deja de existir*", size=130),
 dict(at=57, type="stats", title="UNA DE LAS OPCIONES", cards=[("US$ 80 M", "como máximo", "accent"), ("1 millón", "de libros en unas dos semanas", "teal")], stagger=1.6),
 dict(at=58, type="quote", text="También estamos empezando a afectar el *suministro mundial de escáneres*.", author="Nota interna de Meta, según Politico (traducción)", size=62),
 dict(at=60, type=H, text="¿Por qué comprar libros *para romperlos*?", size=110),
 dict(at=61, type="compare", title="Una diapositiva interna de Meta", left=("libros pirata", "No está bien", "red"), right=("comprar, cortar y escanear", "Está bien", "teal"), stagger=6.6),
 dict(at=64, type=H, kicker="JUNIO DE 2025", text="Un fallo en un caso contra *Anthropic*", size=110),
 dict(at=65, type="compare", title="Lo que dijo el juez", left=("bibliotecas pirata", "Rechazadas", "red"), right=("comprar y escanear", "Aceptado", "teal"), stagger=2.6),
 dict(at=66, type=H, icon="chat", kicker="RESPUESTA DE META", text="Los tribunales ya lo consideraron *legítimo*", size=100),
 dict(at=67, type="number", value=300, prefix="≈ ", color="red", label="autores y editoriales *la demandaron*"),
 dict(at=68, type="list", title="DOS ACLARACIONES", items=["Es el fallo de *un solo juez*", "No se sabe *cuántos* libros se escanearon"], reveal=[69, 70]),
 # ---------- 2 · MATEMÁTICAS ----------
 dict(at=71, type="chapter", num="02", title="¿La IA resolvió *lo imposible*?"),
 dict(at=72, type="number", value=12, suffix=" trabajos", color="accent", kicker="OPENAI · 12 DE DICIEMBRE", label="de matemáticas, hechos por *una IA sin nombre público*"),
 dict(at=73, type=H, text="Algunos de los problemas *más famosos* del mundo", size=104),
 dict(at=74, type=H, kicker="UNO DE LOS PROBLEMAS", text="La hipótesis de *Riemann* extendida", size=116),
 dict(at=75.2, type="primes", text="Los primos: ¿*sin ningún orden*?", size=66),
 dict(at=77, type=H, kicker="1859 · BERNHARD RIEMANN", text="Detrás del desorden hay *un patrón*", size=116),
 dict(at=78, type=H, text="La versión extendida: *muchos más* sistemas de números", size=100),
 dict(at=79, type="compare", title="Conjetura abc (1985)", left=("de la escuela", "a + b = c", "blue"), right=("conecta con", "Multiplicar", "accent"), stagger=3.0),
 dict(at=80, type=H, icon="search", text="¿Está *bien* la demostración?", size=130),
 dict(at=81, type="compare", title="Dos respuestas", left=("una", "La computadora", "teal"), right=("otra", "Las personas", "accent"), stagger=0.8),
 dict(at=83, type=H, icon="code", icon_col="teal", kicker="LEAN", text="Revisa la demostración *paso a paso*", size=110),
 dict(at=84, type="number", value=1083, suffix=" archivos", color="teal", kicker="MICHAEL RUBINSTEIN · UNIVERSIDAD DE WATERLOO", label="revisados *por su cuenta*", size=200),
 dict(at=86, type=H, icon="check", icon_col="teal", text="*Ninguna* verificación falló", size=130),
 dict(at=87, type=H, icon="human", text="Pero *los humanos*…", size=140),
 dict(at=89, type="quote", text="Un *sueño psicodélico* creado por una IA sobrehumana.", author="Abhishek Saha, matemático (fragmento, traducción)", size=76),
 dict(at=90, type="number", value=150, prefix="≈ ", suffix=" páginas", color="accent", label="apoyadas en *otros textos escritos por IA*"),
 dict(at=91, type="compare", left=("la computadora", "Cierra", "teal"), right=("las personas", "¿Por qué?", "red"), stagger=2.2),
 dict(at=93, type="timeline", title="No es el primer caso", points=[("1859", "Riemann propone su hipótesis"), ("Noviembre 2026", "Levent Alpöge, con ayuda de Claude"), ("12 de diciembre", "OpenAI: versión extendida")], active=1),
 dict(at=95, type=H, text="Tampoco se entiende *del todo*", size=120),
 dict(at=96, type=H, kicker="INSTITUTO CLAY · PREMIO DE US$ 1 MILLÓN", icon="clock", text="Pide *comprenderla* y revisar sin apuro", size=100),
 dict(at=97, type="compare", left=("no es", "Resuelto", "red"), right=("es", "En revisión", "accent"), stagger=3.0),
 # ---------- 1 · HACKERS ----------
 dict(at=99, type="chapter", num="01", title="Hackers con IA *contra la NASA*"),
 dict(at=100, type=H, kicker="REUTERS · 14 DE DICIEMBRE", text="Una exclusiva *de película*", size=130),
 dict(at=101, type="list", title="LOS GOLPEADOS", items=["La *NASA*", "El Departamento de *Energía*", "La Oficina de *Patentes*"], stagger=1.7),
 dict(at=102, type="nodes", text="Y casi *80 organismos más*", size=84, spread=2.4),
 dict(at=103, type=H, icon="warning", icon_col="red", text="Una falla *recién revelada* en un programa de Microsoft", size=96),
 dict(at=104, type=H, text="¿Cómo se sabe que *usaron IA*?", size=120),
 dict(at=105, type=H, icon="cross", icon_col="red", text="Un error *enorme*", size=160),
 dict(at=106, type="list", title="LO QUE DEJARON A LA VISTA", items=["Su propia información, *abierta en internet*", "La *lista de víctimas*", "El *paso a paso* de la IA"], reveal=[106, 107, 107.45]),
 dict(at=108, type="quote", text="La IA permite a los atacantes operar hasta *100 veces más rápido* que antes.", author="Huzeyfe Onal, director de SocRadar, a Reuters (traducción)", size=66),
 dict(at=110, type=H, text="¿Qué tan *grave* fue?", size=150, sub="Todavía no está claro"),
 dict(at=112, type="compare", left=("Oficina de Patentes", "Impacto «muy limitado»", "teal"), right=("NASA", "Sin comentarios", "muted"), reveal=[112, 113], stagger=4.9),
 dict(at=114, type=H, text="Otra ola que *sí se sintió*", size=130),
 dict(at=115, type="number", value=17, suffix=" estados", color="red", kicker="DESDE EL 4 DE DICIEMBRE · AL MENOS", label="con problemas en el *seguro de desempleo*"),
 dict(at=116, type=H, kicker="MARYLAND", icon="warning", icon_col="red", text="Estado de *emergencia*", size=140),
 dict(at=117, type="number", value=10, prefix="≈ ", suffix=" %", color="red", kicker="SEGÚN EL GOBERNADOR", label="no recibió *su pago* esa semana"),
 dict(at=118, type="compare", left=("se cree", "Hubo ayuda de IA", "accent"), right=("sin confirmar", "Quién fue", "muted"), stagger=2.6),
 dict(at=119, type=H, icon="search", text="Son *dos casos distintos*", size=130, sub="Ninguna fuente que revisamos los conecta"),
 dict(at=120, type="timeline", title="La orden de la Casa Blanca", points=[("11 de diciembre", "La firma"), ("30 días", "Inventario de lo conectado"), ("90 días", "Evaluar el riesgo")], active=0),
 dict(at=123, type=H, icon="robot", text="Y usar IA para *encontrar las fallas*", size=110),
 dict(at=124, type=H, text="IA *contra* IA", size=200),
 dict(at=125, type=H, text="¿Y qué puedes hacer *tú*?", size=140),
 dict(at=127, type="list", title="HOY MISMO", items=["Instala las *actualizaciones*", "*No repitas* contraseñas", "Activa la verificación en *dos pasos*"], stagger=1.4),
 # ---------- CIERRE ----------
 dict(at=128, type="list", title="EL PATRÓN DE LA SEMANA", items=["La IA *ataca*", "La IA *defiende*", "Maneja *tu computadora*", "Hasta escribe *teoremas*"], reveal=[129, 129.22, 129.45, 129.75]),
 dict(at=130, type=H, icon="human", text="Hacen falta *personas* que revisen", size=120),
 dict(at=131, type="end", text="¿Le darías *el control* de tu computadora?", button="COMENTA", btn_at=3.2),
 dict(at=134, type="end", text="Suscríbete a *Pulso IA*: la IA que importa, con datos y sin humo", button="SUSCRÍBETE"),
 dict(at=135, type=H, text="Nos vemos en el *próximo*", size=110),
]

SHORTS = [dict(name="short1_juegos", title="4.003 vueltas a una pieza", sents=[11, 14, 18, 22, 24])]
