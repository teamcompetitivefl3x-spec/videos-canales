# Pulso IA · Las 5 noticias de IA de la semana (30 nov. – 6 dic. 2026). "at" = índice de frase.
import math
import engine as E
from engine import C, rgba, ease, clamp, font, rrect, tokens, wrap_tokens, draw_rich

CHAPTERS = ["INTRO", "NOTICIA 5 · AMAZON ERGO", "NOTICIA 4 · ARC PRIZE", "NOTICIA 3 · OPENAI", "NOTICIA 2 · ANTHROPIC", "NOTICIA 1 · CIFRADO", "CIERRE"]

# ---------- escenas propias ----------
def _padlock(d, cx, cy, r, col, a=255, crack=0.0):
    bw, bh = r * 1.5, r * 1.15
    sw = max(3, int(r * 0.2))
    top = cy - bh * 0.5
    d.arc([cx - r * 0.55, top - r * 0.95, cx + r * 0.55, top + r * 0.15], 180, 360, fill=rgba(col, a), width=sw)
    d.rectangle([cx - r * 0.55, top - r * 0.4, cx - r * 0.55 + sw, top + 4], fill=rgba(col, a))
    d.rectangle([cx + r * 0.55 - sw, top - r * 0.4, cx + r * 0.55, top + 4], fill=rgba(col, a))
    rrect(d, (cx - bw / 2, top, cx + bw / 2, cy + bh / 2), r * 0.22, rgba(col, a))
    d.ellipse([cx - r * 0.14, cy - r * 0.2, cx + r * 0.14, cy + r * 0.08], fill=rgba(C["dark"], a))
    d.rectangle([cx - r * 0.06, cy, cx + r * 0.06, cy + r * 0.3], fill=rgba(C["dark"], a))
    if crack > 0:
        pts = [(cx + bw * 0.18, top), (cx + bw * 0.32, cy - bh * 0.18), (cx + bw * 0.16, cy + bh * 0.02),
               (cx + bw * 0.34, cy + bh * 0.26), (cx + bw * 0.22, cy + bh / 2)]
        n = crack * (len(pts) - 1)
        for i in range(len(pts) - 1):
            f = clamp(n - i)
            if f <= 0: break
            p0, p1 = pts[i], pts[i + 1]
            d.line([p0, (p0[0] + (p1[0] - p0[0]) * f, p0[1] + (p1[1] - p0[1]) * f)], fill=rgba(C["dark"], a), width=max(3, int(r * 0.08)))

def sc_padlock(ctx, L, sc, t, dur):
    s = ctx.s; d = L.d
    r = sc.get("r", 150) * s
    has_txt = bool(sc.get("text"))
    cy = ctx.mid - (90 * s if has_txt else 0)
    p = ease(t / 0.6)
    cr = clamp((t - sc["crack_at"]) / 0.9) if sc.get("crack_at") is not None else 0
    col = C[sc.get("col", "accent")]
    if sc.get("glow"):
        from PIL import ImageFilter
        g = E.Layer(ctx.W, ctx.H); g.d.ellipse([ctx.cx - r * 2, cy - r * 2, ctx.cx + r * 2, cy + r * 2], fill=rgba(col, 70))
        L.im.alpha_composite(E.apply_alpha(g.im.filter(ImageFilter.GaussianBlur(60 * s)), p))
    tmp = E.Layer(ctx.W, ctx.H)
    _padlock(tmp.d, ctx.cx, cy + 30 * s * (1 - p), r, col, 255, cr)
    L.im.alpha_composite(E.apply_alpha(tmp.im, p))
    if has_txt:
        f = font("black", sc.get("size", 80) * s)
        lines = wrap_tokens(tokens(sc["text"]), f, ctx.maxw)
        draw_rich(d, lines, f, ctx.cx, cy + r * 1.05, f.size * 1.12, reveal=clamp((t - 0.3) / 0.9))

# Rompecabezas estilo ARC: la regla es "espejar horizontalmente y pintar de amarillo"
_A = [".....", ".bb..", ".b...", ".bbb.", "....."]
_B = ["..t..", ".tt..", "..t..", "..t..", "....."]
def _mirror(g, col):
    return ["".join(col if ch != "." else "." for ch in row[::-1]) for row in g]
_PAL = {"b": "blue", "t": "teal", "a": "accent", "r": "red"}

def _grid(d, x, y, cell, g, a=255, reveal=1.0):
    n = len(g)
    rrect(d, (x - 8, y - 8, x + n * cell + 8, y + n * cell + 8), 14, rgba(C["card"], a))
    k = 0; tot = n * n
    for r, row in enumerate(g):
        for c, ch in enumerate(row):
            k += 1
            fill = C["card2"] if ch == "." or k / tot > reveal else C[_PAL[ch]]
            d.rectangle([x + c * cell + 3, y + r * cell + 3, x + (c + 1) * cell - 3, y + (r + 1) * cell - 3], fill=rgba(fill, a))

def _arrow(d, x0, x1, y, s, a):
    d.line([(x0, y), (x1 - 16 * s, y)], fill=rgba(C["muted"], a), width=int(8 * s))
    d.polygon([(x1, y), (x1 - 30 * s, y - 22 * s), (x1 - 30 * s, y + 22 * s)], fill=rgba(C["muted"], a))

def sc_arc(ctx, L, sc, t, dur):
    s = ctx.s; d = L.d
    cell = 40 * s; gw = 5 * cell; gap = 150 * s; vgap = 50 * s
    rows = [(_A, _mirror(_A, "a")), (_B, None)]
    totw = gw * 2 + gap
    x0 = ctx.cx - totw / 2
    th = 70 * s if sc.get("title") else 0
    y0 = ctx.mid - (gw * 2 + vgap + th) / 2 + th
    if sc.get("title"):
        d.text((ctx.cx, y0 - th), sc["title"], font=font("xb", 50 * s), fill=rgba(C["text"], 255 * ease(t / 0.4)), anchor="mm")
    for i, (inp, out) in enumerate(rows):
        a = 255 * ease((t - i * 0.8) / 0.4)
        if a <= 0: continue
        y = y0 + i * (gw + vgap)
        _grid(d, x0, y, cell, inp, a)
        _arrow(d, x0 + gw + 30 * s, x0 + gw + gap - 30 * s, y + gw / 2, s, a)
        if out is not None:
            _grid(d, x0 + gw + gap, y, cell, out, a)
        else:
            sol_at = sc.get("solve_at")
            if sol_at is not None and t > sol_at:
                _grid(d, x0 + gw + gap, y, cell, _mirror(_B, "a"), a, reveal=clamp((t - sol_at) / 1.2))
            else:
                rrect(d, (x0 + gw + gap - 8, y - 8, x0 + 2 * gw + gap + 8, y + gw + 8), 14, rgba(C["card"], a))
                d.text((x0 + gw + gap + gw / 2, y + gw / 2), "?", font=font("black", 150 * s), fill=rgba(C["accent"], a), anchor="mm")

E.sc_padlock = sc_padlock; E.sc_arc = sc_arc

SCENES = [
 # ---------- GANCHO ----------
 dict(at=0, type="padlock", text="La *NSA* dijo algo que casi nunca se escucha", r=140, glow=True, size=74),
 dict(at=1, type="padlock", text="Descubrimientos que afectan *el cifrado*", r=140, crack_at=1.2, size=78),
 dict(at=2, type="list", title="LO QUE PROTEGE EL CIFRADO", items=["Tus *contraseñas*", "Tus *pagos*", "Tus *mensajes*"], stagger=0.6),
 dict(at=3, type="number", value=9, suffix=" gigantes", color="accent", label="firmaron juntos un *pedido urgente*"),
 dict(at=4, type="headline", text="Y no fue lo *único*", size=140),
 dict(at=5, type="headline", icon="clock", text="Anthropic *frena* a propósito su próxima IA", size=100),
 dict(at=6, type="headline", icon="chart_down", icon_col="red", text="OpenAI se *estanca* en ventas", size=110),
 dict(at=7, type="headline", kicker="SIN DUEÑO DESDE 2024", icon="money", text="Un premio que por fin *tiene ganador*", size=100),
 dict(at=8, type="list", title="LAS 5 NOTICIAS DE LA SEMANA", size=46, nums=[5, 4, 3, 2, 1], items=["Amazon *regala* un modelo gigante", "Cae el rompecabezas *imposible*", "OpenAI *se frena* en ventas", "Anthropic *pisa el freno*", "Alerta por *el cifrado*"], stagger=0.5),
 dict(at=9, type="headline", text="Empezamos por la *número cinco*", size=110),
 # ---------- 5 · AMAZON ERGO ----------
 dict(at=10, type="chapter", num="05", title="Amazon *regala* un modelo gigante"),
 dict(at=10.4, type="headline", kicker="1 DE DICIEMBRE · LAS VEGAS", text="Amazon presenta *Ergo*", size=130),
 dict(at=11, type="list", title="PARA QUÉ SIRVE ERGO", items=["*Programar*", "Trabajar como *agente*", "Tareas de *varios pasos*, por su cuenta"], stagger=1.0),
 dict(at=12, type="headline", text="Pero lo llamativo *no es eso*", size=110),
 dict(at=13, type="headline", icon="money", icon_col="teal", text="Amazon *lo regala*", size=150),
 dict(at=14, type="headline", kicker="PESOS ABIERTOS", text="El modelo *completo*, para descargar", size=110),
 dict(at=15, type="list", title="CUALQUIERA PUEDE", items=["*Descargarlo* gratis", "Usarlo en *sus máquinas*", "*Modificarlo*", "Usarlo en *un negocio*"], stagger=0.7),
 dict(at=16, type="headline", text="Y no es *pequeño*", size=150),
 dict(at=17, type="stats", title="ERGO EN NÚMEROS", cards=[("1,1 billones", "de parámetros", "accent"), ("55.000 M", "activos por palabra", "teal")], stagger=1.6),
 dict(at=18, type="number", value=1, suffix=" millón", color="blue", kicker="DE UNA SOLA VEZ", label="de tokens: el equivalente a *varios libros*"),
 dict(at=19, type="headline", text="¿Qué tan *bueno* es?", size=150),
 dict(at=20, type="number", value=7, suffix=" de 7", color="teal", kicker="SEGÚN AMAZON", label="pruebas de programación: el mejor modelo abierto *de EE. UU.*"),
 dict(at=21, type="headline", icon="search", text="Ojo con la *letra chica*", size=120),
 dict(at=22, type="headline", icon="warning", icon_col="red", kicker="MODELO CHINO", text="*Kimi K3.1 Pro* sigue por delante en algunas", size=96),
 dict(at=23, type="compare", title="Lo que reconoce Amazon", left=("Ergo", "Muy bueno", "teal"), right=("cerrados más nuevos", "Por delante", "accent"), stagger=1.4),
 dict(at=24, type="headline", text="¿Por qué *importa*?", size=150),
 dict(at=25, type="headline", kicker="HASTA AHORA", text="Los mejores modelos abiertos venían de *China*", size=100),
 dict(at=26, type="compare", title="Modelos abiertos", left=("antes", "Casi todo China", "red"), right=("ahora", "EE. UU. entra", "blue"), stagger=1.2),
 dict(at=27, type="stats", title="UNA TAREA TÍPICA · SEGÚN AMAZON", cards=[("14 min", "de trabajo", "teal"), ("US$ 1,41", "de costo", "accent")], stagger=1.4),
 dict(at=28, type="headline", text="Eso *cambia las cuentas*", size=130),
 # ---------- 4 · ARC PRIZE ----------
 dict(at=29, type="chapter", num="04", title="Cae el rompecabezas *imposible*"),
 dict(at=30, type="arc", title="¿Cuál es la regla?", solve_at=9.0),
 dict(at=33, type="compare", left=("para una persona", "Fácil", "teal"), right=("para la IA", "Pesadilla", "red"), stagger=1.6),
 dict(at=34, type="headline", kicker="CREADO POR FRANÇOIS CHOLLET", text="*ARC-AGI*", size=200),
 dict(at=35, type="compare", title="Lo que mide", left=("no", "Repetir", "muted"), right=("sí", "Aprender algo nuevo", "accent"), stagger=1.6),
 dict(at=36, type="headline", kicker="ARC PRIZE", text="Un concurso con *reglas muy duras*", size=110),
 dict(at=37, type="list", title="LAS CONDICIONES", items=["*Sin* internet", "Computadora *limitada*", "*Nada* de modelos gigantes"], reveal=[37, 37.5, 38]),
 dict(at=39, type="number", value=85, suffix=" %", color="accent", kicker="LA META", label="de los rompecabezas *secretos*"),
 dict(at=40, type="headline", kicker="4 DE DICIEMBRE", text="Resultados de *2026*", size=130),
 dict(at=41, type="headline", icon="check", icon_col="teal", text="La meta *cayó*", size=170),
 dict(at=42, type="number", value=91.25, dec=2, suffix=" %", color="teal", kicker="YI-CHIA CHEN · FIELDS MODEL", label="el *ganador*"),
 dict(at=43, type="number", value=4, suffix=" equipos", color="accent", label="superaron el *85 %*"),
 dict(at=44, type="stats", title="ARC PRIZE 2026", cards=[("+3.500", "equipos", "blue"), ("US$ 275.000", "gran premio", "accent")], stagger=1.4),
 dict(at=45, type="headline", text="Un detalle que *me encanta*", size=120),
 dict(at=46, type="headline", icon="code", icon_col="teal", text="Las 4 soluciones, en *código abierto*", size=100),
 dict(at=47, type="headline", text="¿Ya llegó la *inteligencia general*?", size=110),
 dict(at=48, type="headline", icon="cross", icon_col="red", text="*No*", size=240),
 dict(at=49, type="headline", kicker="EL SIGUIENTE EXAMEN", text="*ARC-AGI-3*: juegos interactivos", size=110),
 dict(at=50, type="number", value=700000, prefix="US$ ", color="red", kicker="GRAN PREMIO", label="todavía *sin dueño*", size=190),
 dict(at=51, type="headline", kicker="ANUNCIADO", text="Versión 4 para *2027*", size=130),
 # ---------- 3 · OPENAI ----------
 dict(at=52, type="chapter", num="03", title="OpenAI *se frena* en ventas"),
 dict(at=53, type="headline", icon="money", text="*Mucho* dinero", size=150),
 dict(at=54, type="number", value=50000, prefix="US$ ", suffix=" M", color="accent", kicker="WALL STREET JOURNAL · 3 DIC.", label="al año: el ritmo de ingresos de *OpenAI*", size=190),
 dict(at=55, type="headline", text="Una cifra *enorme*", size=140),
 dict(at=56, type="headline", text="El problema es *otro*", size=140),
 dict(at=57, type="headline", icon="clock", text="Casi *no cambió* en dos meses", size=110),
 dict(at=58, type="number", value=20, prefix="≈ −", suffix=" %", color="red", kicker="SEGÚN EL WSJ", label="por debajo de lo que *esperaba* la empresa"),
 dict(at=59, type="headline", text="¿Qué *pasó*?", size=170),
 dict(at=60, type="compare", left=("septiembre", "GPT-6: se vendió bien", "teal"), right=("noviembre", "GPT-6.2: debut flojo", "red"), reveal=[60, 61]),
 dict(at=62, type="headline", icon="chart_down", icon_col="red", text="Gastaron *menos* de lo previsto", size=110),
 dict(at=63, type="headline", text="La clave: la *velocidad*", size=130),
 dict(at=64, type="number", value=70, prefix="+", suffix=" %", color="teal", kicker="SARAH FRIAR · 10 DE NOVIEMBRE", label="de crecimiento en *un solo trimestre*"),
 dict(at=65, type="compare", left=("antes", "+70 %", "teal"), right=("ahora", "Casi quieto", "red"), stagger=1.2),
 dict(at=66, type="headline", text="El mercado *lo sintió*", size=130),
 dict(at=67, type="headline", icon="chart_down", icon_col="red", kicker="SEGÚN BLOOMBERG", text="Caída *global* de las acciones de IA", size=100),
 dict(at=68, type="number", value=4.8, dec=1, prefix="−", suffix=" %", color="red", kicker="SOFTBANK · TOKIO", label="uno de los grandes *inversores* de OpenAI"),
 dict(at=69, type="bars", title="Anthropic en la bolsa (US$ por acción)", items=[("salida a bolsa", 83, "blue", "83"), ("jueves 3 dic.", 121, "teal", "121")]),
 dict(at=70, type="quote", text="Estamos en las *primeras etapas* de aprovechar el potencial económico de esta tecnología.", author="Vocero de OpenAI, según el WSJ (traducción)", size=58),
 dict(at=71, type="number", value=3000, prefix="US$ ", suffix=" M", color="accent", kicker="PUBLICIDAD EN CHATGPT", label="al año, según la empresa", size=190),
 dict(at=72, type="headline", text="La gran *pregunta*", size=150),
 dict(at=73, type="headline", icon="human", text="¿Cómo convertir *cientos de millones* de usuarios en dinero?", size=86),
 # ---------- 2 · ANTHROPIC ----------
 dict(at=74, type="chapter", num="02", title="Anthropic *pisa el freno*"),
 dict(at=75, type="headline", icon="clock", text="Una empresa que decide ir *más lento*", size=110),
 dict(at=76, type="quote", text="Debemos ponerle *ritmo* a la frontera, segunda parte.", author="Dario Amodei, director general de Anthropic · 30 de noviembre (título traducido)", size=66),
 dict(at=77, type="headline", text="Decisiones *concretas*", size=140),
 dict(at=78, type="number", value=6, prefix="+", suffix=" semanas", color="accent", kicker="1 · ENTRENAMIENTO", label="de retraso para su próximo *gran modelo*"),
 dict(at=79, type="timeline", title="El entrenamiento", points=[("Noviembre", "Iba a empezar"), ("Enero", "Ahora empieza")], active=1),
 dict(at=80, type="headline", text="¿El *motivo*?", size=170),
 dict(at=81, type="list", title="SEGÚN ANTHROPIC", items=["Que *nadie* robe el modelo", "Que se *comporte* como debe"], stagger=1.4),
 dict(at=82, type="headline", kicker="2 · LANZAMIENTOS", icon="warning", text="Pausa hasta mejorar los filtros contra el *mal uso*", size=92),
 dict(at=83, type="number", value=14, suffix=" días", color="blue", kicker="3 · INVESTIGACIÓN", label="sin usar un modelo nuevo para *acelerarse*"),
 dict(at=84, type="number", value=100, prefix="+", suffix=" personas", color="teal", label="más del equipo técnico, a *seguridad*"),
 dict(at=85, type="headline", icon="check", icon_col="teal", text="*Ningún* incidente detrás", size=120, sub="según Amodei"),
 dict(at=86, type="headline", icon="clock", text="Si en enero no está conforme, *más retraso*", size=100),
 dict(at=87, type="headline", kicker="CONGRESO DE EE. UU.", text="Lo más *fuerte*: lo que pide", size=110),
 dict(at=88, type="list", title="LO QUE PROPONE", items=["Pruebas del gobierno o *evaluadores con licencia*", "Poder para *bloquear* un lanzamiento"], stagger=1.6),
 dict(at=89, type="number", value=90, prefix="60–", suffix=" días", color="accent", kicker="QUIZÁS", label="de espera antes de que la IA mejore *a su sucesora*"),
 dict(at=90, type="compare", left=("antes de", "IA que se mejora sola", "red"), right=("primero", "Pausa para revisar", "teal"), stagger=1.4),
 dict(at=91, type="headline", text="No es la *primera vez*", size=130),
 dict(at=92, type="quote", text="Estoy de acuerdo con Dario en que necesitamos ponerle *ritmo* a la frontera.", author="Sam Altman, septiembre de 2026 (traducción)", size=60),
 dict(at=93, type="headline", icon="search", text="Las dudas: la empresa decide *cuándo está lista*", size=96),
 dict(at=94, type="headline", text="Una señal que vale la pena *mirar*", size=110),
 # ---------- 1 · CIFRADO ----------
 dict(at=95, type="chapter", num="01", title="Alerta por *el cifrado*"),
 dict(at=96, type="headline", kicker="MIÉRCOLES 2 DE DICIEMBRE", text="La *NSA* habla", size=150),
 dict(at=97, type="quote", text="Empresas líderes de IA revelaron *descubrimientos recientes* que afectan la seguridad de algunos sistemas de cifrado.", author="NSA, según la agencia AP (traducción)", size=54),
 dict(at=98, type="headline", icon="search", text="*¿Cuáles?* No lo dijo", size=130),
 dict(at=99, type="padlock", text="Un *candado* matemático", r=150, glow=True),
 dict(at=100, type="list", title="PROTEGE", items=["Tu *banco*", "Tus *chats*", "Casi *todo* en internet"], stagger=0.6),
 dict(at=101, type="headline", text="Problemas *casi imposibles* de resolver", size=110),
 dict(at=102, type="stats", title="SEGUNDA DECLARACIÓN", cards=[("NSA", "inteligencia", "blue"), ("CISA", "ciberseguridad", "teal"), ("ONCD", "Casa Blanca", "accent")], stagger=0.6),
 dict(at=103, type="headline", icon="check", icon_col="teal", text="*Todavía no* hay amenaza inmediata", size=110),
 dict(at=104, type="headline", icon="warning", text="Pero hay una *advertencia*", size=120),
 dict(at=105, type="headline", icon="vault", icon_col="red", text="Ya están *guardando* datos cifrados", size=110, sub="para descifrarlos más adelante"),
 dict(at=106, type="compare", left=("hoy", "Guardar", "red"), right=("mañana", "Abrir", "accent"), stagger=0.9),
 dict(at=107, type="number", value=9, suffix=" empresas", color="accent", kicker="EL MISMO DÍA", label="un *comunicado conjunto*"),
 dict(at=108, type="list", title="LAS 9 FIRMANTES", items=["Amazon · Apple · *Google*", "Microsoft · Meta · *Oracle*", "OpenAI · Anthropic · *Cloudflare*"], stagger=1.2),
 dict(at=109, type="headline", text="Competidores *feroces*, mismo texto", size=110),
 dict(at=110, type="headline", text="¿Qué *piden*?", size=170),
 dict(at=111, type="padlock", text="Criptografía *poscuántica*, cuanto antes", r=130, col="teal", size=74),
 dict(at=112, type="headline", kicker="ESTÁNDARES DEL NIST", text="Resisten incluso *computadoras cuánticas*", size=100),
 dict(at=113, type="timeline", title="Fechas límite", points=[("2027", "Cloudflare"), ("Fines de 2030", "Unión Europea"), ("Inicio de 2031", "EE. UU. y Reino Unido")], active=2),
 dict(at=115, type="headline", kicker="CLOUDFLARE", text="*No quiso esperar*", size=130),
 dict(at=116, type="compare", title="Cloudflare", left=("antes", "2029", "muted"), right=("ahora", "2027", "teal"), stagger=1.0),
 dict(at=117, type="headline", kicker="FUNCIONARIOS BRITÁNICOS", text="Sin relación con los trabajos *de Anthropic*", size=96),
 dict(at=118, type="padlock", text="El cifrado de hoy *no está roto*", r=140, col="teal"),
 dict(at=119, type="headline", text="¿Tienes que *hacer algo*?", size=130),
 dict(at=121, type="list", title="ACTUALIZA", items=["Tu *teléfono*", "Tu *navegador*", "Tus *aplicaciones*"], stagger=0.5),
 dict(at=122, type="headline", icon="check", icon_col="teal", text="Ahí llegan los *candados nuevos*", size=110),
 dict(at=123, type="compare", left=("lo nuevo no es", "El riesgo", "muted"), right=("lo nuevo es", "La IA acelera el reloj", "accent"), reveal=[123, 124]),
 # ---------- CIERRE ----------
 dict(at=125, type="headline", text="Un mismo *patrón*", size=150),
 dict(at=126, type="list", title="ESTA SEMANA", items=["Cae un rompecabezas *imposible*", "Regalan modelos *gigantes*", "El dinero crece *más lento*", "Piden *frenar y blindar*"], reveal=[126, 127, 128, 129]),
 dict(at=130, type="compare", left=("la tecnología", "Corre", "teal"), right=("todos miran", "El freno", "accent"), stagger=1.2),
 dict(at=132, type="end", text="¿Cuál te pareció la *más importante*?", button="COMENTA", btn_at=0.6),
 dict(at=134, type="end", text="Suscríbete a *Pulso IA*: la IA que importa, con datos y sin humo", button="SUSCRÍBETE"),
 dict(at=135, type="headline", text="Nos vemos en el *próximo*", size=110),
]

SHORTS = [
 dict(name="short1_arc", title="La meta cayó: 91,25 %", sents=[29, 30, 39, 41, 42]),
]
