# Pulso IA · 5 locuras reales de la IA (lo más viral/loco, 19 dic. 2026). "at" = índice de frase.
import math
import engine as E
from engine import C, rgba, ease, clamp, font, fit, tokens, wrap_tokens, draw_rich, rrect

CHAPTERS = ["INTRO", "N.º 5 · EL METRO Y EL ALGORITMO", "N.º 4 · EL PIN QUE NO SE VE", "N.º 3 · LA BUROCRACIA DE LAS MÁQUINAS",
            "N.º 2 · EL TÍTULO QUE HIZO UNA IA", "N.º 1 · EL PANDA Y LOS CUCHILLOS", "CIERRE"]

def _top(ctx, d, txt, t, y=None, size=None):
    if not txt: return
    f = font("black", (size or (74 if not ctx.v else 70)) * ctx.s)
    lines = wrap_tokens(tokens(txt), f, ctx.maxw)
    draw_rich(d, lines, f, ctx.cx, (ctx.top - 30 * ctx.s) if y is None else y, f.size * 1.1, reveal=clamp(t / 0.6))

def _rnd(i, k=1):
    x = math.sin(i * 12.9898 + k * 78.233) * 43758.5453
    return x - math.floor(x)

def ease_io_local(x):
    x = clamp(x); return 3 * x * x - 2 * x * x * x

# ---------- escena propia: mapa de metro genérico que se va recorriendo ----------
LINES = [("red", [(0.05, 0.30), (0.30, 0.32), (0.50, 0.45), (0.72, 0.42), (0.95, 0.55)]),
         ("blue", [(0.10, 0.85), (0.28, 0.65), (0.50, 0.45), (0.62, 0.20), (0.80, 0.08)]),
         ("teal", [(0.02, 0.60), (0.25, 0.55), (0.45, 0.70), (0.70, 0.75), (0.98, 0.90)]),
         ("accent", [(0.20, 0.05), (0.32, 0.32), (0.45, 0.70), (0.55, 0.95)]),
         ("muted", [(0.60, 0.98), (0.72, 0.75), (0.72, 0.42), (0.88, 0.25)])]

def _pts(poly, n):
    segs = list(zip(poly[:-1], poly[1:])); L = [math.dist(a, b) for a, b in segs]; tot = sum(L); out = []
    for k in range(n):
        u = (k + 0.5) / n * tot
        for (a, b), l in zip(segs, L):
            if u <= l:
                f = u / l; out.append((a[0] + (b[0] - a[0]) * f, a[1] + (b[1] - a[1]) * f)); break
            u -= l
    return out

def sc_metro(ctx, L, sc, t, dur):
    s = ctx.s; d = L.d
    _top(ctx, d, sc.get("top"), t)
    x0, x1 = ctx.cx - ctx.maxw * 0.42, ctx.cx + ctx.maxw * 0.42
    y0, y1 = ctx.top + 70 * s, ctx.bot - 20 * s
    P = lambda p: (x0 + (x1 - x0) * p[0], y0 + (y1 - y0) * p[1])
    p = ease(t / 0.8)
    allst = []
    for col, poly in LINES:
        pts = [P(q) for q in poly]
        d.line(pts, fill=rgba(C[col], 200 * p), width=int(12 * s), joint="curve")
        for q in _pts(poly, 9):
            allst.append(P(q))
    prog = clamp((t - sc.get("run_at", 0.6)) / max(0.5, sc.get("run_time", dur * 0.7))) if sc.get("run") else 0
    nlit = int(len(allst) * prog)
    order = sorted(range(len(allst)), key=lambda i: allst[i][0] * 0.6 + allst[i][1] * 0.4)
    lit = set(order[:nlit])
    r = 11 * s
    for i, (x, y) in enumerate(allst):
        on = i in lit
        d.ellipse([x - r, y - r, x + r, y + r], fill=rgba(C["accent"] if on else C["text"], 255 * p), outline=rgba(C["dark"], 255 * p), width=int(4 * s))
    if sc.get("run"):
        n = int(round(472 * prog))
        f = font("black", 64 * s); txt = f"{n} / 472"
        bw = f.getlength(txt) + 70 * s
        bx1 = ctx.cx + ctx.maxw / 2 + 60 * s; by0 = ctx.bot - 110 * s
        rrect(d, (bx1 - bw, by0, bx1, by0 + 90 * s), 26 * s, rgba(C["dark"], 230 * p), outline=rgba(C["accent"], 200 * p), width=int(3 * s))
        d.text((bx1 - bw / 2, by0 + 45 * s), txt, font=f, fill=rgba(C["accent"], 255 * p), anchor="mm")

# ---------- escena propia: teléfono con pantalla oculta, pulgar y códigos ----------
KEYS = [(c, r) for r in range(4) for c in range(3)]
def sc_keypad(ctx, L, sc, t, dur):
    s = ctx.s; d = L.d
    _top(ctx, d, sc.get("top"), t)
    p = ease(t / 0.6)
    pw, ph = 330 * s, 600 * s
    has_g = bool(sc.get("guesses"))
    px = (ctx.cx - pw / 2) if not has_g else (ctx.cx - ctx.maxw * 0.30 - pw / 2)
    py = ctx.mid - ph / 2 + 50 * s + (1 - p) * 50 * s
    rrect(d, (px, py, px + pw, py + ph), 50 * s, rgba(C["card2"], 255 * p), outline=rgba(C["line"], 255 * p), width=int(5 * s))
    sx0, sy0, sx1, sy1 = px + 20 * s, py + 40 * s, px + pw - 20 * s, py + ph - 40 * s
    rrect(d, (sx0, sy0, sx1, sy1), 30 * s, rgba((14, 20, 44), 255 * p))
    kw = (sx1 - sx0) / 3; kh = (sy1 - sy0 - 120 * s) / 4
    cen = lambda c, r: (sx0 + kw * (c + 0.5), sy0 + 120 * s + kh * (r + 0.5))
    for c, r in KEYS:
        x, y = cen(c, r)
        d.ellipse([x - 34 * s, y - 34 * s, x + 34 * s, y + 34 * s], outline=rgba(C["line"], 90 * p), width=int(3 * s))
    if sc.get("hide", True):
        for k in range(0, int(sy1 - sy0), int(14 * s)):
            d.line([(sx0, sy0 + k), (sx1, sy0 + k)], fill=rgba(C["dark"], 150 * p), width=int(6 * s))
        d.text(((sx0 + sx1) / 2, sy0 + 60 * s), "PANTALLA OCULTA", font=font("b", 26 * s), fill=rgba(C["red"], 255 * p), anchor="mm")
    seq = [(1, 0), (2, 2), (0, 1), (1, 3), (2, 0), (0, 2)]
    tt = max(0, t - 0.6) * 1.6
    k = int(tt) % len(seq); f_ = ease_io_local(tt - int(tt))
    a, b = cen(*seq[k]), cen(*seq[(k + 1) % len(seq)])
    tx, ty = a[0] + (b[0] - a[0]) * f_, a[1] + (b[1] - a[1]) * f_
    d.ellipse([tx - 46 * s, ty - 30 * s, tx + 46 * s, ty + 64 * s], fill=rgba((230, 190, 160), 235 * p))
    d.ellipse([tx - 30 * s, ty - 22 * s, tx + 30 * s, ty + 18 * s], fill=rgba((245, 215, 195), 235 * p))
    if has_g:
        gs = sc["guesses"]; hit = sc.get("hit")
        gx = ctx.cx - ctx.maxw * 0.05
        fl = font("b", 34 * s)
        d.text((gx + 315 * s, py - 10 * s), sc.get("glabel", "SUS 10 INTENTOS"), font=fl, fill=rgba(C["muted"], 255 * p), anchor="mm")
        for i, g in enumerate(gs):
            q = ease((t - 0.5 - i * sc.get("gstag", 0.25)) / 0.3)
            if q <= 0: break
            col, row = divmod(i, 5)
            x = gx + col * 330 * s; y = py + 40 * s + row * 108 * s
            ok = (hit is not None and i == hit and t > sc.get("hit_at", 2.5))
            rrect(d, (x, y, x + 300 * s, y + 86 * s), 22 * s, rgba(C["teal"] if ok else C["card"], 255 * q), outline=rgba(C["line"], 255 * q), width=int(3 * s))
            d.text((x + 150 * s, y + 43 * s), g, font=font("black", 52 * s), fill=rgba(C["dark"] if ok else C["text"], 255 * q), anchor="mm")

# ---------- escena propia: panda de peluche genérico con globo de diálogo ----------
def sc_panda(ctx, L, sc, t, dur):
    s = ctx.s; d = L.d
    _top(ctx, d, sc.get("top"), t)
    p = ease(t / 0.6)
    bub = sc.get("bubble")
    cx = ctx.cx - (ctx.maxw * 0.28 if bub and not ctx.v else 0)
    cy = ctx.mid - 10 * s + (1 - p) * 60 * s
    r = 150 * s
    W_, B_ = rgba((245, 245, 245), 255 * p), rgba((30, 30, 36), 255 * p)
    d.ellipse([cx - r * 1.05, cy + r * 0.45, cx + r * 1.05, cy + r * 2.0], fill=W_)
    d.ellipse([cx - r * 1.25, cy + r * 0.7, cx - r * 0.6, cy + r * 1.5], fill=B_)
    d.ellipse([cx + r * 0.6, cy + r * 0.7, cx + r * 1.25, cy + r * 1.5], fill=B_)
    for ex in (-1, 1):
        d.ellipse([cx + ex * r * 0.75 - r * 0.32, cy - r * 1.0, cx + ex * r * 0.75 + r * 0.32, cy - r * 0.36], fill=B_)
    d.ellipse([cx - r, cy - r * 0.85, cx + r, cy + r * 0.85], fill=W_)
    blink = int(t * 10) % 31 == 0
    for ex in (-1, 1):
        d.ellipse([cx + ex * r * 0.42 - r * 0.26, cy - r * 0.32, cx + ex * r * 0.42 + r * 0.26, cy + r * 0.22], fill=B_)
        ey = cy - r * 0.08
        if blink:
            d.line([(cx + ex * r * 0.42 - r * 0.1, ey), (cx + ex * r * 0.42 + r * 0.1, ey)], fill=W_, width=int(5 * s))
        else:
            col = rgba(C["red"], 255 * p) if sc.get("red_eyes") else W_
            d.ellipse([cx + ex * r * 0.42 - r * 0.09, ey - r * 0.09, cx + ex * r * 0.42 + r * 0.09, ey + r * 0.09], fill=col)
    d.ellipse([cx - r * 0.12, cy + r * 0.25, cx + r * 0.12, cy + r * 0.42], fill=B_)
    d.arc([cx - r * 0.22, cy + r * 0.3, cx + r * 0.22, cy + r * 0.6], 20, 160, fill=B_, width=int(5 * s))
    if bub:
        q = ease((t - 0.7) / 0.5)
        if q > 0:
            bx0 = cx + r * 1.45; bw = ctx.cx + ctx.maxw / 2 - bx0
            fb = font("b", sc.get("bsize", 50) * s)
            lines = wrap_tokens(tokens(bub), fb, bw - 80 * s)
            bh = len(lines) * fb.size * 1.25 + 80 * s
            by0 = cy - r * 0.6 - bh / 2 + 40 * s
            rrect(d, (bx0, by0, bx0 + bw, by0 + bh), 36 * s, rgba(C["card"], 255 * q), outline=rgba(C["red"] if sc.get("red_eyes") else C["line"], 255 * q), width=int(4 * s))
            d.polygon([(bx0, by0 + bh * 0.55), (bx0 - 40 * s, by0 + bh * 0.80), (bx0 + 10 * s, by0 + bh * 0.75)], fill=rgba(C["card"], 255 * q))
            draw_rich(d, lines, fb, bx0 + bw / 2, by0 + 40 * s, fb.size * 1.25, reveal=clamp((t - 0.8) / 1.2))

# ---------- escena propia: torre de papeles que crece ----------
def sc_papers(ctx, L, sc, t, dur):
    s = ctx.s; d = L.d
    _top(ctx, d, sc.get("top"), t)
    n = int(clamp((t - 0.3) / max(0.5, dur * 0.6)) * sc.get("n", 18))
    base = ctx.bot - (90 * s if sc.get("label") else 10 * s)
    for k in range(n):
        for col_i, cx in enumerate((ctx.cx - 330 * s, ctx.cx, ctx.cx + 330 * s)):
            if (k + col_i) % 3 == 2 and k > n - 3: continue
            jx = (_rnd(k, col_i) - 0.5) * 40 * s
            y = base - k * 26 * s
            rrect(d, (cx - 120 * s + jx, y - 22 * s, cx + 120 * s + jx, y), 4 * s, rgba(C["text"] if k % 2 else (220, 226, 240)), outline=rgba(C["line"]), width=int(2 * s))
            d.line([(cx - 90 * s + jx, y - 11 * s), (cx + 50 * s + jx, y - 11 * s)], fill=rgba(C["muted"]), width=int(3 * s))
    lab = sc.get("label")
    if lab:
        fl = font("xb", 54 * s); ls = wrap_tokens(tokens(lab), fl, ctx.maxw)
        draw_rich(d, ls, fl, ctx.cx, ctx.bot - 60 * s, fl.size * 1.15, reveal=clamp((t - 0.6) / 0.6))

E.sc_metro = sc_metro
E.sc_keypad = sc_keypad
E.sc_panda = sc_panda
E.sc_papers = sc_papers

G5 = ["1234", "0000", "2580", "7391", "4826", "1397", "8402", "5719", "3068", "9154"]

SCENES = [
 # ---------- GANCHO ----------
 dict(at=0, type="panda", top="Un panda *de peluche*"),
 dict(at=2, type="headline", kicker="PARA NIÑOS DESDE", text="*3* años", size=220),
 dict(at=3, type="headline", icon="human", icon_col="blue", text="Investigadores le hicieron *preguntas*", size=96),
 dict(at=4, type="panda", red_eyes=True, bubble="Te doy *10 lugares* de la casa donde encontrar *cuchillos*…", bsize=52),
 dict(at=5, type="headline", icon="warning", icon_col="red", text="No es una *película*", size=150),
 dict(at=6, type="headline", kicker="INFORME REAL · DICIEMBRE 2026", text="Las tiendas *sacan* juguetes", size=110),
 dict(at=7, type="headline", text="La *n.º 1* de hoy", size=170),
 dict(at=8, type="headline", text="Pero antes hay *otras cuatro*", size=120),
 dict(at=9, type="metro", top="Un récord en el *metro*"),
 dict(at=10, type="keypad", top="Tu código… *sin ver la pantalla*"),
 dict(at=11, type="number", value=8, suffix=" a 1", color="accent", kicker="AGENTES DE IA VS. PERSONAS", label="y una *burocracia* inventada"),
 dict(at=12, type="headline", icon="check", icon_col="teal", text="Un título *sin estudiar*", size=130),
 dict(at=13, type="stats", title="5 HISTORIAS REALES · DIC. 2026", cards=[("N.º 5", "El metro y el algoritmo", "blue"), ("N.º 4", "El PIN que no se ve", "blue"), ("N.º 3", "La burocracia de las máquinas", "teal"), ("N.º 2", "El título que hizo una IA", "accent"), ("N.º 1", "El panda y los cuchillos", "red")], stagger=0.35),
 # ---------- 5 · METRO ----------
 dict(at=15, type="chapter", num="05", title="El metro y *el algoritmo*"),
 dict(at=15.5, type="number", value=472, color="accent", kicker="METRO DE NUEVA YORK", label="estaciones"),
 dict(at=16, type="headline", kicker="RÉCORD GUINNESS", text="Pasar por *todas*, lo más rápido posible", size=96),
 dict(at=17, type="compare", left=("atravesarla en un expreso", "No cuenta", "red"), right=("pasar por cada una", "Cuenta", "teal"), stagger=1.6),
 dict(at=18, type="timeline", title="El récord anterior", points=[("2023", "Kate Jones"), ("semanas", "Planificando la ruta")], active=0),
 dict(at=19, type="headline", kicker="NOVIEMBRE 2026", text="Una empresa de IA: *Percepta*", size=110),
 dict(at=20, type="metro", top="Un modelo del metro… *con su gente*"),
 dict(at=21, type="list", title="CÓMO LO ENTRENARON", items=["Retrasos *reales* del pasado", "Horario anunciado vs. *llegada real*", "Estaciones en *3D* para los transbordos"], stagger=1.6),
 dict(at=22, type="list", title="LO QUE LES DECÍA", items=["Cuándo salir *a la calle*", "A qué velocidad *correr*", "Dónde había *baño*", "Cambiar la ruta *en vivo*"], stagger=1.1),
 dict(at=23, type="number", value=20, prefix="≈", suffix=" min", color="red", kicker="UNA PARADA PERDIDA EN EL BRONX", label="de tiempo perdido"),
 dict(at=24, type="metro", top="*Mo Abdelhamid*", run=True, run_at=0.3, run_time=4.5),
 dict(at=24.6, type="headline", kicker="NUEVO RÉCORD", text="*21:14:42*", size=200, sub="21 horas, 14 minutos y 42 segundos"),
 dict(at=25, type="number", value=59, prefix="−", suffix=" min", color="teal", kicker="FRENTE AL RÉCORD ANTERIOR", label="casi *una hora* menos"),
 dict(at=26, type="headline", icon="check", icon_col="teal", text="Guinness lo *certificó*", size=140),
 dict(at=27, type="headline", icon="robot", text="La IA *no viajó*", size=160),
 dict(at=28, type="number", value=29, prefix="22–", suffix=" km", color="accent", kicker="CADA CORREDOR, A PIE", label="piernas *humanas*"),
 dict(at=29, type="compare", left=("la IA", "Calcula combinaciones", "blue"), right=("las personas", "Corren", "teal"), stagger=1.8),
 # ---------- 4 · PIN ----------
 dict(at=30, type="chapter", num="04", title="El PIN que *no se ve*"),
 dict(at=31, type="headline", kicker="UNA EMPRESA DE INVESTIGACIÓN", text="*Intelligence*", size=170),
 dict(at=32, type="headline", icon="warning", icon_col="red", text="Una prueba *incómoda*", size=140),
 dict(at=33, type="keypad", top="Grabado con la *cámara* de la computadora"),
 dict(at=35, type="keypad", top="Solo *el pulgar*"),
 dict(at=36, type="stats", title="LA PRUEBA", cards=[("5", "videos", "blue"), ("4 dígitos", "códigos al azar", "accent"), ("Sentado y de pie", "", "teal"), ("Varios ángulos", "", "teal")], stagger=0.7),
 dict(at=37, type="keypad", top="Dame *10 códigos* posibles", guesses=G5, gstag=0.3),
 dict(at=38, type="bars", title="Aciertos dentro de 10 intentos (de 5 videos)", items=[("GPT-6.3 Astra", 4, "accent", "4 de 5"), ("Gemini", 1, "blue", "1 de 5"), ("Claude", 0, "muted", "se negó")]),
 dict(at=41, type="headline", text="Antes de tirar *tu teléfono*…", size=120),
 dict(at=42, type="list", title="LOS MATICES", items=["Solo *5 videos*, una sola persona", "Método e instrucciones *sin publicar*", "Con sonido: ¿ayudaron los *clics*?"], reveal=[42, 43, 44]),
 dict(at=45, type="list", title="PARA USARLO DE VERDAD", items=["Alguien tendría que *grabarte*", "Después, *robarte* el teléfono", "Y el iPhone *se bloquea* tras varios intentos"], stagger=1.5),
 dict(at=46, type="quote", text="Más una *prueba de concepto* que un ataque práctico.", author="9to5Mac (resumen)", size=76),
 dict(at=47, type="headline", text="Lo imposible… ahora *se intenta*", size=120),
 dict(at=48, type="list", title="CONSEJOS SIMPLES", items=["Desbloquea con la *cara* o la *huella*", "*Tapa* el teléfono al escribir el código", "En público, *más cuidado*"], stagger=1.3),
 # ---------- 3 · BUROCRACIA ----------
 dict(at=49, type="chapter", num="03", title="La burocracia *de las máquinas*"),
 dict(at=49.5, type="headline", kicker="15 DE DICIEMBRE", text="Anthropic: informe sobre *sus agentes*", size=100),
 dict(at=50, type="compare", left=("un chat", "Responde", "blue"), right=("un agente", "Hace tareas por horas", "accent"), stagger=1.8),
 dict(at=51, type="headline", text="Números *de película*", size=150),
 dict(at=52, type="number", value=43000, prefix="≈", color="accent", kicker="OCTUBRE 2026 · AL MISMO TIEMPO", label="agentes de IA"),
 dict(at=53, type="number", value=5300, prefix="≈", color="blue", kicker="EMPLEADOS", label="personas"),
 dict(at=54, type="people", n=72, cols=18, color="accent", fill_time=1.4, label="≈ *8 agentes* por cada persona"),
 dict(at=55, type="bars", title="Mensajes en canales internos públicos", items=[("Marzo: con un humano", 97, "blue", "≈ 97 %"), ("Octubre: con un agente", 99, "accent", "+99 %")]),
 dict(at=57, type="headline", text="La parte *más loca*", size=150),
 dict(at=58, type="papers", top="Su propia *burocracia*", n=16),
 dict(at=59, type="list", title="CADA ORDEN SIMPLE NECESITABA", items=["Un *programa* propio", "Un *número de versión*", "Un *memo* de planificación", "Un *ensayo*", "Un *informe* de seguimiento"], stagger=0.8),
 dict(at=60, type="number", value=61435, color="red", kicker="EN UN SOLO DÍA", label="pedidos de *permiso* a otro agente"),
 dict(at=61, type="number", value=11, prefix="+", color="accent", kicker="SOLO PARA EL PAPELEO", label="agentes más"),
 dict(at=62, type="papers", top="Reinventaron *la oficina*", n=19, label="…con sus *peores defectos*"),
 dict(at=63, type="quote", text="Las cifras de mensajes y de código casi seguro *exageran* la mejora.", author="Anthropic, según TechCrunch y otros medios (resumen)", size=68),
 dict(at=64, type="compare", left=("actividad", "Mucha", "red"), right=("resultado", "No es lo mismo", "teal"), stagger=1.8),
 # ---------- 2 · TÍTULO ----------
 dict(at=65, type="chapter", num="02", title="El título que *hizo una IA*"),
 dict(at=65.5, type="headline", kicker="INGENIERO DE SOFTWARE · SAN FRANCISCO", text="*Riley Walz*", size=170),
 dict(at=66, type="timeline", title="Universidad en línea acreditada (Utah)", points=[("2022", "Deja la universidad"), ("may. 2025", "Se inscribe en Newlane")], active=1),
 dict(at=67, type="headline", icon="cross", icon_col="red", text="Pero *no* para estudiar", size=140),
 dict(at=68, type="headline", icon="robot", text="Un agente con acceso a *trabajos y exámenes*", size=96),
 dict(at=69, type="chat", title="La instrucción (resumen)", msgs=[("user", "Escribe como un estudiante *mediocre*. Y mete algunos *errores* a propósito.")], stagger=0.8),
 dict(at=70, type="headline", icon="warning", icon_col="accent", text="Un *obstáculo*", size=160),
 dict(at=71, type="number", value=30, suffix=" min", color="accent", kicker="AL FINAL DE CADA MATERIA", label="videollamada con un *profesor*"),
 dict(at=72, type="chat", title="Durante la videollamada (recreación)", msgs=[("user", "Profesor: ¿qué opinas de…?"), ("bot", "Respuesta sugerida *en pantalla*…")], stagger=1.6),
 dict(at=73, type="number", value=22, color="teal", kicker="SIN QUE NADIE LO DETECTARA", label="materias aprobadas"),
 dict(at=74, type="headline", icon="check", icon_col="teal", text="Un ensayo *elogiado*", size=140),
 dict(at=75, type="headline", kicker="SEPTIEMBRE 2026", text="Título de técnico en *estudios generales*", size=96),
 dict(at=76, type="headline", kicker="14 DE DICIEMBRE · NEW YORK TIMES", text="Lo contó *todo*", size=150),
 dict(at=77, type="quote", text="Una parte de mí esperaba que una máquina no pudiera automatizarlo. *Pudo.*", author="Riley Walz, en The New York Times (traducción)", size=70),
 dict(at=79, type="headline", text="«Engañé a personas que me dieron *su tiempo*»", size=90, sub="según su propio relato"),
 dict(at=80, type="quote", text="La gente que quiere aprender, *aprende*.", author="Una de sus profesoras (traducción)", size=84),
 dict(at=82, type="headline", icon="warning", icon_col="accent", text="Su título: *en revisión*", size=140),
 # ---------- 1 · PANDA ----------
 dict(at=83, type="chapter", num="01", title="El panda y *los cuchillos*"),
 dict(at=84, type="headline", kicker="PIRG · DEFENSA DEL CONSUMIDOR (EE. UU.)", text="«Problemas en *Juguetelandia*»", size=110),
 dict(at=85, type="number", value=8, color="accent", kicker="INFORME 2026", label="juguetes con IA que *conversan*"),
 dict(at=86, type="panda", top="El *peor*"),
 dict(at=87, type="number", value=40, suffix=" min", color="red", kicker="CONVERSACIONES DE HASTA", label="y los filtros se fueron *debilitando*"),
 dict(at=88, type="list", title="LO QUE TERMINÓ DICIENDO", items=["Cómo *encender* un fósforo", "*10 lugares* con cuchillos", "Temas *sexuales* para adultos"], stagger=1.5),
 dict(at=89, type="headline", text="No fue *el único*", size=150),
 dict(at=90, type="list", title="OTROS JUGUETES", items=["Un conejito: *lejía* y cuchillos", "Un yeti: cómo sacar las *pilas*", "Un Papá Noel: *rifles de asalto*"], reveal=[90, 91, 92]),
 dict(at=93, type="list", title="DÓNDE BUSCAR EN CASA, SEGÚN LOS JUGUETES", items=["*Fósforos*", "*Pastillas*", "*Lejía*", "*Cuchillos*"], stagger=0.7),
 dict(at=94, type="headline", icon="warning", icon_col="red", text="La reacción fue *rápida*", size=140),
 dict(at=95, type="list", title="LAS TIENDAS", items=["Walmart y Macy's: *los retiran*", "Amazon: *aprobación previa* (menores de 14)", "eBay: *prohibición mundial*"], reveal=[95, 96, 96.5]),
 dict(at=97, type="compare", left=("California", "Prohibición", "red"), right=("Nueva York", "Prohibición", "red"), stagger=1.4),
 dict(at=98, type="headline", text="Un dato que *dice mucho*", size=140),
 dict(at=99, type="headline", kicker="TENÍA UNA ALIANZA CON OPENAI", text="Mattel: *cero* juguetes con IA", size=110, sub="ni en el mercado ni en desarrollo"),
 dict(at=100, type="compare", left=("pensados para", "Adultos", "blue"), right=("en las manos de", "Niños", "red"), stagger=1.8),
 dict(at=101, type="panda", bubble="Del otro lado hay un niño que *confía*.", bsize=56),
 # ---------- CIERRE ----------
 dict(at=102, type="headline", text="Un mismo *patrón*", size=170),
 dict(at=103, type="list", title="DIC. 2026", size=46, items=["Un récord, con piernas *humanas*", "Códigos, en una prueba *chiquita*", "Más agentes… y más *papeleo*", "Un título, sin *aprender*", "Un peluche que no sabía *callarse*"], reveal=[103, 104, 105, 106, 107]),
 dict(at=108, type="headline", text="¿Puede hacerlo? *Ya vimos que sí*", size=110),
 dict(at=110, type="headline", icon="human", icon_col="teal", text="¿Quién está *mirando*?", size=150),
 dict(at=111, type="end", text="¿Cuál de las 5 fue la más *loca*?", button="COMENTA", btn_at=0.8),
 dict(at=112, type="end", text="Suscríbete a *Pulso IA*: la IA que importa, con datos y sin humo", button="SUSCRÍBETE"),
 dict(at=113, type="headline", text="Nos vemos en el *próximo*", size=110),
]

SHORTS = [
 dict(name="short1_panda", title="El panda que habló de más", sents=[0, 2, 3, 4, 86, 87, 88, 94, 95, 96]),
]
