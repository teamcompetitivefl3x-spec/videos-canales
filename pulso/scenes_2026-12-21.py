# Pulso IA · Historia real: IBM Watson, de ganar Jeopardy! (2011) a vender Watson Health (2022). "at" = índice de frase.
import math, random
import engine as E
from engine import C, rgba, ease, clamp, font, rrect, tokens, wrap_tokens, draw_rich

CHAPTERS = ["INTRO", "EL CONCURSO", "LA PROMESA", "EL HOSPITAL", "LOS DOCUMENTOS", "LA VENTA", "LECCIONES", "CIERRE"]

# ---------- escena propia: tablero de concurso genérico ----------
def sc_quizboard(ctx, L, sc, t, dur):
    s = ctx.s; d = L.d; W, H = ctx.W, ctx.H
    cols, rows = 6, 5
    cap = sc.get("caption")
    bw = ctx.maxw * (0.62 if (cap and not ctx.v) else 1.0); bh = (ctx.bot - ctx.top) * (0.92 if not ctx.v else 0.62)
    bx = (W * 0.08 if (cap and not ctx.v) else ctx.cx - bw / 2); by = ctx.top + 10 * s
    g = 12 * s; cw = (bw - g * (cols - 1)) / cols; ch = (bh - g * rows) / (rows + 0.6)
    hl = sc.get("hl", (3, 2)); mode = sc.get("mode", "board")
    for c in range(cols):
        q = ease((t - c * 0.05) / 0.4)
        if q <= 0: continue
        x = bx + c * (cw + g)
        rrect(d, (x, by, x + cw, by + ch * 0.6), 10 * s, rgba(C["card2"], 255 * q))
        d.rectangle([x + cw * 0.2, by + ch * 0.27, x + cw * 0.8, by + ch * 0.33], fill=rgba(C["muted"], 160 * q))
        for r_ in range(rows):
            k = ease((t - 0.15 - (c + r_) * 0.04) / 0.35)
            if k <= 0: continue
            y = by + ch * 0.6 + g + r_ * (ch + g)
            on = (c, r_) == tuple(hl) and t > sc.get("hl_at", 1.2)
            col = C["accent"] if on else C["blue"]
            rrect(d, (x, y, x + cw, y + ch), 10 * s, rgba(col, 255 * k))
            d.text((x + cw / 2, y + ch / 2), f"{(r_ + 1) * 200}", font=font("black", min(ch * 0.45, cw * 0.28)),
                   fill=rgba(C["dark"] if on else C["accent"], 255 * k), anchor="mm")
    if mode == "toronto":
        p = ease((t - 0.9) / 0.5)
        if p > 0:
            px0, py0 = ctx.cx - ctx.maxw * 0.36, ctx.mid - 190 * s
            tmp = E.Layer(W, H); dd = tmp.d
            rrect(dd, (px0, py0, ctx.cx + ctx.maxw * 0.36, py0 + 380 * s), 30 * s, rgba(C["dark"], 245), outline=rgba(C["accent"]), width=int(4 * s))
            dd.text((ctx.cx, py0 + 70 * s), "PREGUNTA FINAL", font=font("b", 34 * s), fill=rgba(C["muted"]), anchor="mm")
            dd.text((ctx.cx, py0 + 150 * s), "Una ciudad de EE. UU.", font=E.fit("black", 66 * s, "Una ciudad de EE. UU.", ctx.maxw * 0.66), fill=rgba(C["text"]), anchor="mm")
            q = ease((t - 2.0) / 0.4)
            if q > 0:
                dd.text((ctx.cx, py0 + 260 * s), "¿Qué es Toronto?????", font=E.fit("black", 70 * s, "¿Qué es Toronto?????", ctx.maxw * 0.62), fill=rgba(C["red"], 255 * q), anchor="mm")
            q2 = ease((t - 2.8) / 0.4)
            if q2 > 0:
                dd.text((ctx.cx, py0 + 335 * s), "(está en Canadá)", font=font("sb", 38 * s), fill=rgba(C["muted"], 255 * q2), anchor="mm")
            L.im.alpha_composite(E.apply_alpha(tmp.im, p))
    if cap:
        f = font("black", 76 * s)
        if not ctx.v:
            lines = wrap_tokens(tokens(cap), f, W * 0.24)
            draw_rich(d, lines, f, W * 0.84, ctx.mid - 60 * s, 88 * s, reveal=clamp((t - 0.5) / 0.8))
        else:
            lines = wrap_tokens(tokens(cap), f, ctx.maxw)
            draw_rich(d, lines, f, ctx.cx, by + bh + 40 * s, 88 * s, reveal=clamp((t - 0.5) / 0.8))

# ---------- escena propia: expediente que la máquina no puede leer ----------
def _folder(d, x, y, w, h, col, a):
    rrect(d, (x, y + h * 0.1, x + w * 0.45, y + h * 0.25), 12, rgba(col, a))
    rrect(d, (x, y + h * 0.18, x + w, y + h), 18, rgba(col, a))
    for k in range(4):
        yy = y + h * (0.38 + k * 0.14)
        d.rectangle([x + w * 0.12, yy, x + w * (0.88 - (k % 2) * 0.25), yy + h * 0.045], fill=rgba(C["dark"], a * 0.55))

def sc_records(ctx, L, sc, t, dur):
    s = ctx.s; d = L.d
    fw, fh = 330 * s, 280 * s
    xs = [ctx.cx - ctx.maxw * 0.36, ctx.cx + ctx.maxw * 0.36]
    labs = sc.get("labels", ("SISTEMA VIEJO", "SISTEMA NUEVO 2016"))
    oks = sc.get("ok", (True, False))
    y = ctx.mid - fh / 2 - 40 * s
    for i, (x, lab, ok) in enumerate(zip(xs, labs, oks)):
        def dr(dd, oy, x=x, lab=lab, ok=ok, i=i):
            _folder(dd, x - fw / 2, y + oy, fw, fh, C["teal"] if ok else C["muted"], 255)
            dd.text((x, y + fh + 60 * s + oy), lab, font=font("xb", 40 * s), fill=rgba(C["text"]), anchor="mm")
        E.group(ctx, L, t, 0.2 + i * 0.9, dr, dy=30)
    q = ease((t - 0.5) / 0.4)
    if q > 0:
        E.icon(d, "robot", ctx.cx, ctx.mid - 40 * s, 90 * s, "accent", 255 * q)
    for i, (x, ok) in enumerate(zip(xs, oks)):
        k = ease((t - 0.9 - i * 0.9) / 0.35)
        if k > 0:
            E.icon(d, "check" if ok else "cross", x + fw * 0.42, y + 20 * s, 48 * s, "teal" if ok else "red", 255 * k)
    cap = sc.get("caption")
    if cap:
        f = font("black", 64 * s)
        draw_rich(d, wrap_tokens(tokens(cap), f, ctx.maxw), f, ctx.cx, ctx.bot - 60 * s, 76 * s, reveal=clamp((t - 1.8) / 0.8))

# ---------- escena propia: diapositiva interna filtrada ----------
def sc_slide(ctx, L, sc, t, dur):
    s = ctx.s; d = L.d
    sw = ctx.maxw * (0.78 if not ctx.v else 1.0); sh = sw * 0.56
    x0 = ctx.cx - sw / 2; y0 = ctx.mid - sh / 2
    def dr(dd, oy):
        rrect(dd, (x0, y0 + oy, x0 + sw, y0 + sh + oy), 24 * s, rgba((236, 239, 248)))
        dd.rectangle([x0, y0 + oy + 24 * s, x0 + sw, y0 + oy + 100 * s], fill=rgba(C["blue"]))
        dd.text((x0 + 40 * s, y0 + oy + 62 * s), sc.get("head", "PRESENTACIÓN INTERNA · 2017"), font=font("xb", 36 * s), fill=rgba(C["text"]), anchor="lm")
        f = font("xb", 62 * s)
        lines = wrap_tokens(tokens(sc["text"]), f, sw - 100 * s)
        draw_rich(dd, lines, f, x0 + 50 * s, y0 + oy + 160 * s, 76 * s, align="left", base=(30, 36, 60))
    E.group(ctx, L, t, 0, dr, dy=40)
    k = ease((t - 1.1) / 0.3)
    if k > 0:
        lab = sc.get("stamp", "CONFIDENCIAL"); fs = font("black", 58 * s); w = fs.getlength(lab) + 60 * s
        tmp = E.Layer(ctx.W, ctx.H); dd = tmp.d
        cx, cy = x0 + sw - w / 2 - 30 * s, y0 + sh - 70 * s
        dd.rounded_rectangle([cx - w / 2, cy - 46 * s, cx + w / 2, cy + 46 * s], radius=int(12 * s), outline=rgba(C["red"]), width=int(7 * s))
        dd.text((cx, cy), lab, font=fs, fill=rgba(C["red"]), anchor="mm")
        rot = tmp.im.rotate(8, center=(cx, cy), resample=3)
        L.im.alpha_composite(E.apply_alpha(rot, k))

E.sc_quizboard = sc_quizboard
E.sc_records = sc_records
E.sc_slide = sc_slide

SCENES = [
 # ---------- INTRO ----------
 dict(at=0, type="quizboard", caption="Febrero de *2011*", hl_at=99),
 dict(at=1, type="number", value=3, prefix="×", color="accent", kicker="MÁS DEL TRIPLE DE PUNTOS", label="contra los dos *mejores campeones*", size=260),
 dict(at=2, type="headline", icon="search", kicker="EL SIGUIENTE PASO", text="Ayudar a tratar el *cáncer*", size=120),
 dict(at=3, type="headline", icon="money", text="Miles de millones de *dólares*", size=120),
 dict(at=4, type="headline", icon="chart_down", icon_col="red", kicker="11 AÑOS DESPUÉS", text="Vendió esa *división*", size=130),
 dict(at=5, type="headline", icon="robot", kicker="LA IA DE IBM", text="*Watson*", size=260),
 dict(at=6, type="compare", left=("en el escenario", "Brillante", "teal"), right=("en el mundo real", "¿?", "red"), stagger=1.4),
 dict(at=7, type="headline", icon="warning", text="Lo que falló *no es* lo que imaginas", size=104),
 # ---------- EL CONCURSO ----------
 dict(at=8, type="chapter", num="01", title="El *concurso*"),
 dict(at=9, type="quizboard", caption="Un *clásico* de la TV", hl_at=99),
 dict(at=10, type="list", title="LAS PISTAS", items=["Juegos de *palabras*", "*Ironías*", "Dobles *sentidos*"], stagger=0.7),
 dict(at=11, type="headline", icon="robot", text="Para una máquina: una *pesadilla*", size=110),
 dict(at=12, type="headline", kicker="IBM YA TENÍA EXPERIENCIA", text="Duelos *humano vs. máquina*", size=110),
 dict(at=13, type="timeline", title="Antes de Watson", points=[("1997", "Deep Blue vence a Kaspárov"), ("2011", "Watson va a la TV")], active=0),
 dict(at=14, type="compare", left=("ajedrez", "Reglas fijas", "teal"), right=("lenguaje humano", "Caos", "red"), stagger=1.6),
 dict(at=16, type="number", value=200, prefix="+", color="accent", kicker="INVESTIGADORES", label="trabajando *4 años*", size=230),
 dict(at=17, type="stats", title="LA MÁQUINA", cards=[("2.880", "núcleos de procesador", "accent"), ("16 TB", "de memoria", "teal")], stagger=1.6),
 dict(at=18, type="list", title="SU BIBLIOTECA", items=["Enciclopedias", "Toda la *Wikipedia*", "Base de datos de *películas*", "Archivo del *New York Times*", "La *Biblia*"], stagger=0.9),
 dict(at=19, type="stats", title="SUS RIVALES", cards=[("74", "Ken Jennings: programas seguidos ganados", "teal"), ("N.º 1", "Brad Rutter: el que más dinero ganó", "blue")], stagger=2.5),
 dict(at=20, type="headline", icon="clock", text="*3* días de torneo", size=150),
 dict(at=21, type="headline", icon="bolt", text="Más rápido que *todos*", size=130),
 dict(at=22, type="headline", icon="warning", icon_col="red", text="Un tropiezo *famoso*", size=130),
 dict(at=23, type="quizboard", mode="toronto", hl_at=99),
 dict(at=25, type="headline", text="Aun así… *aplastante*", size=150),
 dict(at=26, type="bars", title="Resultado final", items=[("Watson", 77147, "accent", "$77.147"), ("Jennings", 24000, "teal", "$24.000"), ("Rutter", 21600, "blue", "$21.600")]),
 dict(at=29, type="quote", text="Yo, por mi parte, doy la bienvenida a nuestros nuevos *amos computadoras*.", author="Ken Jennings, en su última respuesta (traducción)", size=66),
 dict(at=30, type="number", value=1, prefix="$", suffix=" millón", color="teal", kicker="EL PREMIO", label="donado a la *caridad*", size=200),
 # ---------- LA PROMESA ----------
 dict(at=31, type="chapter", num="02", title="La *promesa*"),
 dict(at=31.5, type="headline", icon="check", icon_col="teal", text="Ganar un concurso es *lindo*", size=120),
 dict(at=32, type="headline", text="IBM quería algo *más grande*", size=120),
 dict(at=33, type="headline", icon="search", text="¿Y si leyera *medicina*?", size=140, sub="millones de textos, la respuesta en segundos"),
 dict(at=34, type="headline", icon="human", icon_col="teal", text="Ningún médico lee *todos* los estudios", size=100),
 dict(at=35, type="headline", icon="robot", text="Watson, en teoría, *sí*", size=140),
 dict(at=36, type="list", title="EL PLAN", items=["Leer el *historial* del paciente", "Compararlo con la *literatura médica*", "Sugerir el *mejor tratamiento*"], stagger=1.1),
 dict(at=37, type="quote", text="Nuestra *misión a la Luna*.", author="Ginni Rometty, directora general de IBM (traducción)", size=90),
 dict(at=38, type="headline", icon="check", icon_col="teal", text="Medicina de primer nivel en *todo el mundo*", size=100),
 dict(at=39, type="headline", kicker="ABRIL DE 2015", text="Nace *Watson Health*", size=150),
 dict(at=40, type="headline", icon="money", text="A comprar *empresas*", size=140),
 dict(at=41, type="list", title="LAS COMPRAS", items=["*Phytel* y *Explorys*", "*Merge Healthcare*: ~1.000 M$", "*Truven*: 2.600 M$ (2016)"], stagger=1.2),
 dict(at=44, type="number", value=4000, prefix="~", suffix=" M$", color="accent", kicker="EN TOTAL", label="gastados en *compras*", size=220),
 # ---------- MD ANDERSON ----------
 dict(at=45, type="chapter", num="03", title="El *hospital*"),
 dict(at=45.5, type="headline", text="El proyecto más *ambicioso*", size=130),
 dict(at=46, type="headline", icon="human", icon_col="teal", kicker="2012 · TEXAS", text="*MD Anderson*", size=170, sub="uno de los centros de cáncer más prestigiosos del mundo"),
 dict(at=47, type="headline", icon="robot", text="Un asesor oncológico *experto*", size=110),
 dict(at=48, type="chat", title="Asesor oncológico (ilustración)", msgs=[("user", "Paciente con leucemia. ¿Qué tratamiento?"), ("bot", "Analizando la historia clínica y los estudios…")]),
 dict(at=49, type="timeline", title="El proyecto crece", points=[("Inicio", "1 tipo de leucemia"), ("+8 meses", "5 tipos más"), ("+2 años", "Cáncer de pulmón")], active=2),
 dict(at=52, type="headline", icon="money", text="…y la *cuenta* también", size=140),
 dict(at=53, type="number", value=12, suffix=" veces", color="accent", kicker="EL CONTRATO SE EXTENDIÓ", label="", size=220),
 dict(at=54, type="headline", icon="search", kicker="FEBRERO DE 2017", text="La *auditoría*", size=180, sub="Universidad de Texas"),
 dict(at=55, type="number", value=62, prefix="+$", suffix=" M", color="red", kicker="GASTO DEL HOSPITAL", label="en el proyecto con *Watson*", size=240),
 dict(at=56, type="bars", title="¿A dónde fue el dinero?", items=[("IBM", 40, "accent", "~$40 M"), ("PwC", 21, "blue", "+$21 M")]),
 dict(at=57, type="headline", icon="warning", icon_col="red", text="Casi todo sin *aprobación* del consejo", size=100),
 dict(at=58, type="headline", text="¿Y el *resultado*?", size=180),
 dict(at=59, type="list", title="SEGÚN LA AUDITORÍA", items=["*No* estaba en uso clínico", "*Nunca* se probó fuera del hospital", "Prohibido usarlo con *pacientes*"], stagger=1.6),
 dict(at=62, type="headline", text="El detalle más *increíble*", size=130),
 dict(at=63, type="records", labels=("SISTEMA VIEJO", "SISTEMA NUEVO · 2016"), caption="Watson *no aprendió* a leerlo"),
 dict(at=65, type="headline", icon="clock", text="Piénsalo un *segundo*", size=140),
 dict(at=66, type="compare", left=("en la TV", "Campeón", "teal"), right=("en el hospital", "No leía expedientes", "red"), stagger=1.6),
 dict(at=67, type="headline", icon="clock", text="Proyecto en *pausa*", size=150),
 dict(at=68, type="number", value=90, suffix=" %", color="teal", kicker="LA DEFENSA DE IBM", label="de coincidencia con los *expertos*", size=230),
 # ---------- LOS DOCUMENTOS ----------
 dict(at=69, type="chapter", num="04", title="Los *documentos*"),
 dict(at=69.5, type="headline", kicker="OTRO PRODUCTO", text="Watson para *Oncología*", size=130, sub="con médicos del Memorial Sloan Kettering"),
 dict(at=70, type="headline", icon="search", kicker="JULIO DE 2018 · STAT", text="Una *filtración*", size=170),
 dict(at=71, type="slide", head="PRESENTACIÓN INTERNA · 2017", text="Revisión de Watson para Oncología"),
 dict(at=72, type="headline", icon="human", kicker="ANDREW NORDEN", text="Un alto directivo *médico* de IBM", size=104),
 dict(at=73, type="slide", head="PRESENTACIÓN INTERNA · 2017", text="«Múltiples ejemplos de recomendaciones de tratamiento *inseguras e incorrectas*»", stamp="INTERNO"),
 dict(at=74, type="headline", text="¿Por *qué*?", size=200),
 dict(at=75, type="headline", icon="cross", icon_col="red", text="No aprendió con *pacientes reales*", size=110),
 dict(at=76, type="headline", icon="robot", kicker="LO ENTRENARON CON", text="Casos *sintéticos*", size=150),
 dict(at=77, type="headline", icon="human", icon_col="red", text="Pacientes *inventados*", size=150),
 dict(at=78, type="compare", left=("se basaba en", "Pocos expertos", "red"), right=("en vez de", "Guías y evidencia", "teal"), stagger=1.6),
 dict(at=79, type="headline", icon="warning", kicker="UN HOSPITAL DE FLORIDA", text="Un médico *sin filtro*", size=130),
 dict(at=80, type="headline", icon="chat", text="(Una *palabrota*)", size=150),
 dict(at=81, type="quote", text="Lo compramos por *marketing*… No podemos usarlo en la *mayoría de los casos*.", author="Médico de un hospital de Florida, citado por STAT (traducción)", size=68),
 dict(at=83, type="headline", text="Para ser *justos*", size=160),
 dict(at=84, type="headline", icon="check", icon_col="teal", text="Los médicos tenían la *última palabra*", size=104, sub="el reportaje no halló muertes por esas recomendaciones"),
 dict(at=85, type="stats", title="LA RESPUESTA DE IBM", cards=[("230", "hospitales usaban sus herramientas", "teal"), ("+84.000", "pacientes apoyados", "blue")], stagger=1.6),
 dict(at=86, type="headline", icon="chart_down", icon_col="red", text="El daño a la marca ya estaba *hecho*", size=104),
 # ---------- LA VENTA ----------
 dict(at=87, type="chapter", num="05", title="La *venta*"),
 dict(at=87.5, type="number", value=1000, prefix="~", suffix=" M$", color="accent", kicker="INGRESOS POR AÑO", label="de Watson Health", size=220),
 dict(at=88, type="headline", icon="cross", icon_col="red", text="Pero *sin ganancias*", size=150),
 dict(at=89, type="headline", icon="money", kicker="21 DE ENERO DE 2022", text="IBM vende *Watson Health*", size=120, sub="a un fondo de inversión: Francisco Partners"),
 dict(at=90, type="compare", left=("gastado en compras", "~4.000 M$", "red"), right=("precio estimado de venta", "~1.000 M$", "accent"), stagger=1.6),
 dict(at=92, type="headline", text="Nuevo *nombre*", size=170),
 dict(at=93, type="headline", icon="cross", icon_col="red", text="Adiós, *Watson*", size=170),
 dict(at=94, type="headline", kicker="DESDE 2022", text="*Merative*", size=220),
 dict(at=95, type="headline", icon="bolt", text="El giro *final*", size=170),
 dict(at=96, type="headline", icon="robot", text="IBM no abandonó la *IA*", size=130),
 dict(at=97, type="headline", kicker="MAYO DE 2023", text="IA generativa para *empresas*", size=110),
 dict(at=98, type="headline", text="*watsonx*", size=240),
 dict(at=99, type="headline", text="El nombre volvió… la promesa, más *modesta*", size=100),
 # ---------- LECCIONES ----------
 dict(at=100, type="chapter", num="06", title="¿Qué *falló*?"),
 dict(at=101, type="headline", icon="check", icon_col="teal", text="Watson *no* era tonto", size=140, sub="en su terreno era brillante"),
 dict(at=103, type="headline", kicker="EN LA ERA DE CHATGPT", text="*4* lecciones", size=200),
 dict(at=104, type="list", title="LECCIONES", items=["Una demo *no es* un problema real"], highlight=0),
 dict(at=105, type="compare", left=("Jeopardy!", "1 respuesta", "teal"), right=("un paciente", "Mil matices", "red"), stagger=1.4),
 dict(at=107, type="list", title="LECCIONES", items=["Una demo *no es* un problema real", "La IA es tan buena como sus *datos*"], highlight=1, stagger=0.05),
 dict(at=108, type="headline", icon="robot", text="Casos inventados → un *mundo inventado*", size=100),
 dict(at=109, type="list", title="LECCIONES", items=["Una demo *no es* un problema real", "La IA es tan buena como sus *datos*", "El mundo real es *desordenado*"], highlight=2, stagger=0.05),
 dict(at=110, type="records", labels=("ANTES", "DESPUÉS"), caption="Un cambio de sistema la dejó *ciega*"),
 dict(at=111, type="list", title="LECCIONES", items=["Una demo *no es* un problema real", "La IA es tan buena como sus *datos*", "El mundo real es *desordenado*", "Cuidado con el *marketing*"], highlight=3, stagger=0.05),
 dict(at=112, type="compare", left=("la promesa", "Rápida", "accent"), right=("la tecnología", "Más lenta", "blue"), stagger=1.4),
 dict(at=113, type="number", value=62, prefix="$", suffix=" M", color="red", kicker="QUIÉN PAGÓ LA DIFERENCIA", label="un *hospital*", size=240),
 # ---------- CIERRE ----------
 dict(at=114, type="chapter", num="07", title="*Cierre*"),
 dict(at=114.5, type="headline", icon="check", icon_col="teal", text="No fue un *fraude*", size=150),
 dict(at=115, type="headline", icon="bolt", text="Tecnología real, vendida como *magia*", size=104),
 dict(at=116, type="headline", icon="warning", text="Las promesas se miden en el *mundo real*", size=100),
 dict(at=117, type="end", text="¿Confiarías en una IA para elegir tu *tratamiento*?", button="COMENTA", btn_at=0.6),
 dict(at=119, type="end", text="Suscríbete a *Pulso IA*: la IA que importa, con datos y sin humo", button="SUSCRÍBETE"),
 dict(at=121, type="headline", text="Nos vemos en el *próximo*", size=110),
]

SHORTS = [
 dict(name="short1_watson", title="La IA de Jeopardy!", sents=[0, 1, 2, 3, 4]),
]
