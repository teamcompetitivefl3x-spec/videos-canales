# Pulso IA · 5 locuras reales de la IA (lo más viral/loco, 3 dic. 2026). "at" = índice de frase.
import math
import engine as E
from engine import C, rgba, ease, clamp, font, fit, tokens, wrap_tokens, draw_rich

CHAPTERS = ["INTRO", "N.º 5 · EL MERCADO FALSO", "N.º 4 · EL ABOGADO Y LA IA", "N.º 3 · EL BUZÓN DE KNUTH", "N.º 2 · EL CHAT Y LA POLICÍA", "N.º 1 · LA RISA DE EMMA", "CIERRE"]

# ---------- escena propia: onda de voz que "se rompe" ----------
def sc_wave(ctx, L, sc, t, dur):
    s = ctx.s; d = L.d
    g_at = sc.get("glitch_at", 1e9)
    g = clamp((t - g_at) / 1.2)            # 0 = normal, 1 = caos total
    n = 64 if not ctx.v else 36
    w = ctx.maxw; x0 = ctx.cx - w / 2; cy = ctx.mid + 20 * s
    bw = w / n
    col_ok, col_bad = C["teal"], C["red"]
    p_in = ease(t / 0.5)
    for i in range(n):
        ph = i / n * math.pi * 2
        # "A A A": pulsos regulares
        beat = (math.sin(t * 7.5 - i * 0.35) * 0.5 + 0.5) ** 2
        calm = 0.18 + 0.55 * beat
        # caos: ruido pseudoaleatorio que cambia rápido
        k = math.sin(i * 12.9898 + int(t * 18) * 78.233) * 43758.5453
        rnd = k - math.floor(k)
        wild = 0.1 + 0.95 * rnd
        a = (calm * (1 - g) + wild * g) * p_in
        h = a * (230 if not ctx.v else 260) * s
        c = tuple(int(col_ok[j] * (1 - g) + col_bad[j] * g) for j in range(3))
        jx = (rnd - 0.5) * 14 * s * g
        xx = x0 + i * bw + jx
        d.rounded_rectangle([xx + bw * 0.18, cy - h, xx + bw * 0.82, cy + h], radius=int(bw * 0.3), fill=rgba(c, 235))
    # etiqueta superior
    top = sc.get("top")
    if top:
        f = font("black", (88 if not ctx.v else 84) * s)
        txt = top if g < 0.05 else sc.get("top2", top)
        lines = wrap_tokens(tokens(txt), f, ctx.maxw)
        y = ctx.top + 40 * s
        if g > 0.05:
            y += math.sin(t * 50) * 6 * s * g
        draw_rich(d, lines, f, ctx.cx, y, f.size * 1.12, reveal=clamp(t / 0.6))
    lab = sc.get("label")
    if lab:
        fl = font("b", 50 * s)
        lines = wrap_tokens(tokens(lab), fl, ctx.maxw)
        draw_rich(d, lines, fl, ctx.cx, cy + (300 if not ctx.v else 330) * s, fl.size * 1.2, reveal=clamp((t - 0.4) / 0.8))

E.sc_wave = sc_wave

SCENES = [
 # ---------- GANCHO ----------
 dict(at=0, type="chat", title="Un pedido facilísimo (recreación)", msgs=[("user", "Di la letra *A* cien veces seguidas")], stagger=0.8),
 dict(at=1, type="wave", top="A… A… A… A…", label="Empezó *bien*"),
 dict(at=2, type="wave", top="A… A… A… A…", top2="¿¡AAH… *JA JA JA*!?", glitch_at=1.6, label="…y terminó en una risa de *película de terror*"),
 dict(at=3, type="headline", icon="warning", icon_col="red", kicker="VIRAL ESTA SEMANA", text="El video *recorrió el mundo*", size=110),
 dict(at=4, type="headline", text="Y no es la única *locura*", size=130),
 dict(at=5, type="headline", icon="search", text="Un mercado que solo existía en *imágenes*", size=96),
 dict(at=6, type="headline", icon="human", text="Un abogado que le preguntaba todo a la *IA*", size=96),
 dict(at=7, type="headline", icon="code", icon_col="teal", text="Una leyenda que tuvo que cerrar su *buzón*", size=96),
 dict(at=8, type="headline", icon="chat", icon_col="red", text="Un chat… y la visita de la *policía*", size=100),
 dict(at=9, type="stats", title="5 HISTORIAS REALES · NOV.–DIC. 2026", cards=[("N.º 5", "El mercado falso", "blue"), ("N.º 4", "El abogado y la IA", "blue"), ("N.º 3", "El buzón de Knuth", "teal"), ("N.º 2", "El chat y la policía", "accent"), ("N.º 1", "La risa de Emma", "red")], stagger=0.45),
 dict(at=10, type="headline", kicker="QUÉDATE HASTA EL FINAL", text="La n.º 1 tiene una explicación *sorprendente*", size=100),
 # ---------- 5 · MERCADO ----------
 dict(at=11, type="chapter", num="05", title="El mercado que solo existía *en las fotos*"),
 dict(at=11.5, type="headline", kicker="SUROESTE DE INGLATERRA", text="*Cornualles*", size=190),
 dict(at=12, type="headline", kicker="NOVIEMBRE 2026", text="Un mercado navideño se promociona en *redes*", size=96),
 dict(at=13, type="list", title="LO QUE MOSTRABAN LAS IMÁGENES", items=["Puestos llenos de *regalos*", "*Árboles* y guirnaldas", "*Luces* colgando del techo", "Hasta una *alfombra roja*"], stagger=0.9),
 dict(at=14, type="headline", text="Había un *detalle*", size=150),
 dict(at=15, type="headline", icon="robot", icon_col="red", text="Imágenes hechas con *inteligencia artificial*", size=100),
 dict(at=16, type="headline", kicker="FIN DE SEMANA DE APERTURA", text="La gente llegó y encontró *otra cosa*", size=100),
 dict(at=17, type="compare", title="Promesa vs. realidad", left=("en las fotos", "Mercado de cuento", "teal"), right=("en persona", "Galpón casi vacío", "red"), stagger=0.5),
 dict(at=18, type="list", title="LA REALIDAD", items=["Pocos puestos sobre *cemento*", "*Baldes* para las goteras"], reveal=[18, 19]),
 dict(at=20, type="number", value=5, prefix="≈ ", color="red", kicker="SEGÚN UNA VISITANTE, A LA BBC", label="puestos… sin luces, sin adornos y *sin música*"),
 dict(at=21, type="headline", icon="money", icon_col="red", text="Lo peor, para los *vendedores*", size=110),
 dict(at=22, type="stats", title="LO QUE LES PROMETIERON", cards=[("+50", "puestos", "accent"), ("+2.500", "visitantes por día", "blue")], stagger=1.2),
 dict(at=23, type="headline", icon="cross", icon_col="red", text="Un *rincón oscuro* del galpón… sin carteles", size=100),
 dict(at=24, type="quote", text="Era solo un *espacio vacío*.", author="Un vendedor del mercado (resumen)", size=90),
 dict(at=25, type="headline", kicker="GLASGOW · 2024", text="Como la experiencia de *Willy Wonka*", size=110, sub="también vendida con imágenes de IA"),
 dict(at=26, type="timeline", title="Cómo terminó", points=[("21-22 nov.", "Apertura"), ("22 nov.", "Las fotos se viralizan"), ("25 nov.", "Reservas canceladas")], active=2),
 dict(at=27, type="quote", text="Las imágenes querían dar una *idea aproximada*.", author="Los organizadores (resumen)", size=78),
 dict(at=28, type="headline", kicker="SU CONCLUSIÓN", text="Una *lección aprendida*", size=130),
 dict(at=29, type="headline", text="La lección también es *para ti*", size=120),
 dict(at=30, type="headline", icon="warning", icon_col="accent", text="Una imagen bonita no prueba que algo *exista*", size=96),
 dict(at=31, type="headline", icon="check", icon_col="teal", kicker="REGLA PRÁCTICA", text="Antes de pagar, busca *fotos reales*", size=100),
 # ---------- 4 · ABOGADO ----------
 dict(at=32, type="chapter", num="04", title="El abogado que le preguntaba *todo a la IA*"),
 dict(at=32.5, type="headline", kicker="TRIBUNAL FEDERAL", text="*Illinois*, Estados Unidos", size=130),
 dict(at=33, type="stats", title="UNA AUDIENCIA NORMAL", cards=[("Un trabajador", "demandante", "blue"), ("US Steel", "empresa demandada", "accent")], stagger=1.0),
 dict(at=34, type="headline", kicker="LA JUEZA", text="*Nancy Rosenstengel*", size=120),
 dict(at=35, type="headline", icon="search", text="Y notó algo *raro*", size=150),
 dict(at=36, type="headline", icon="human", text="Antes de contestar… miraba su *teléfono*", size=104),
 dict(at=37, type="headline", text="*Casi todas* las veces", size=150),
 dict(at=38, type="chat", title="En plena audiencia (recreación)", msgs=[("user", "Pregunta de la jueza…"), ("bot", "*Respuesta de la IA*")], stagger=1.6),
 dict(at=39, type="number", value=30, prefix="20–", suffix=" s", color="red", kicker="SEGÚN LA PRENSA", label="tardaban algunas *respuestas*"),
 dict(at=40, type="headline", icon="warning", icon_col="red", text="Que hiciera sus *propios* argumentos", size=110, sub="advertencia de la jueza en plena audiencia"),
 dict(at=41, type="headline", kicker="30 DE NOVIEMBRE", text="Lo dejó *por escrito*", size=140),
 dict(at=42, type="quote", text="Dependía casi *por completo* de la IA para dirigirse al tribunal.", author="Jueza Nancy Rosenstengel (traducción)", size=70),
 dict(at=43, type="headline", text="Ojo con el *matiz*", size=150),
 dict(at=44, type="list", title="LO QUE LA JUEZA NO DIJO", items=["Que las respuestas estuvieran *mal*", "*Ninguna* sanción"], stagger=1.4),
 dict(at=45, type="headline", kicker="LO QUE LE PREOCUPÓ", text="Delegar en una máquina el *trabajo básico*", size=96),
 dict(at=46, type="headline", icon="cross", icon_col="red", text="Ningún chatbot tiene *licencia de abogado*", size=100),
 dict(at=47, type="headline", text="El abogado se *defendió*", size=140),
 dict(at=48, type="list", title="SU VERSIÓN", items=["Uso *responsable*", "Solo con *archivos del caso*", "*Sin* conexión a internet"], stagger=1.2),
 dict(at=49, type="headline", text="Nuevas reglas en la *sala*", size=140),
 dict(at=50, type="headline", icon="cross", icon_col="red", kicker="DESDE AHORA", text="*Prohibido* usar IA al presentar argumentos", size=96),
 dict(at=51, type="compare", left=("para prepararte", "IA: sí", "teal"), right=("al argumentar", "Tú", "accent"), stagger=1.4),
 # ---------- 3 · KNUTH ----------
 dict(at=53, type="chapter", num="03", title="La leyenda que *cerró su buzón*"),
 dict(at=53.5, type="headline", kicker="LEYENDA DE LA INFORMÁTICA", text="*Donald Knuth*", size=170),
 dict(at=54, type="headline", icon="code", icon_col="teal", kicker="PROFESOR EMÉRITO DE STANFORD", text="*El arte de programar ordenadores*", size=96, sub="una «biblia» para muchos programadores"),
 dict(at=55, type="headline", text="Una tradición *famosa*", size=140),
 dict(at=56, type="number", value=2.56, dec=2, prefix="US$ ", color="accent", kicker="DESDE 1968 · POR CADA ERROR", label="para el *primero* que lo encuentra"),
 dict(at=57, type="headline", text="¿Por qué esa cifra tan *rara*?", size=130),
 dict(at=58, type="stats", title="EL CHISTE", cards=[("256", "centavos", "accent"), ("0x100", "un dólar hexadecimal", "teal")], stagger=1.2),
 dict(at=59, type="headline", icon="check", icon_col="accent", text="Cada cheque, un *trofeo*", size=130),
 dict(at=60, type="headline", text="Muchos no lo cobraban: lo *enmarcaban*", size=104),
 dict(at=61, type="number", value=50, prefix="+", suffix=" años", color="teal", kicker="ASÍ FUNCIONÓ", label="el sistema de *recompensas*"),
 dict(at=62, type="headline", text="Hasta *ahora*", size=170),
 dict(at=63, type="headline", kicker="AVISO EN SU PÁGINA DE STANFORD", text="Reportes *en pausa*", size=130),
 dict(at=64, type="timeline", title="El aviso", points=[("Hasta 25 nov.", "Reportes bienvenidos"), ("Desde 25 nov.", "Sin revisar por ahora")], active=1),
 dict(at=65, type="headline", icon="robot", text="Con la IA, los reportes llegan *más rápido* de lo que puede leer", size=88),
 dict(at=66, type="quote", text="El tiempo disponible ahora es *menos que cero*.", author="Donald Knuth (traducción)", size=82),
 dict(at=67, type="headline", text="Hay un detalle *más*", size=140),
 dict(at=68, type="headline", icon="search", kicker="MUESTRAS AL AZAR", text="La gran mayoría: errores *ya reportados*", size=96),
 dict(at=69, type="people", n=40, cols=10, color="accent", fill_time=1.4, label="Muchos le piden a la IA buscar errores… y *todos encuentran los mismos*"),
 dict(at=70, type="compare", left=("encontrar errores", "Casi gratis", "teal"), right=("revisarlos", "Tiempo humano", "red"), stagger=2.2),
 # ---------- 2 · POLICÍA ----------
 dict(at=72, type="chapter", num="02", title="Lo que le dijo a la IA *llegó a la policía*"),
 dict(at=72.5, type="headline", icon="warning", icon_col="accent", kicker="COREA DEL SUR", text="Un *aviso* para todos", size=130),
 dict(at=73, type="stats", title="NAMYANGJU · CERCA DE SEÚL", cards=[("≈ 40 años", "un hombre", "blue"), ("Claude", "IA de Anthropic", "accent")], stagger=1.4),
 dict(at=74, type="chat", title="Noviembre (recreación, no es el texto real)", msgs=[("user", "*Amenaza* con volar la sede de la empresa en California")], stagger=0.8),
 dict(at=75, type="headline", text="¿Solo un *desahogo*?", size=150),
 dict(at=76, type="headline", text="¿Que nadie lo iba a *leer*?", size=140),
 dict(at=77, type="timeline", title="Según la prensa coreana", points=[("Anthropic", "Envía los mensajes"), ("FBI", "Recibe el aviso"), ("Policía", "Corea del Sur")], active=0),
 dict(at=78, type="timeline", title="Según la prensa coreana", points=[("Anthropic", "Envía los mensajes"), ("FBI", "Recibe el aviso"), ("Policía", "Corea del Sur")], active=2),
 dict(at=79, type="headline", icon="warning", icon_col="red", kicker="2 DE DICIEMBRE", text="La policía llega a su casa… con una *unidad táctica*", size=92),
 dict(at=80, type="headline", icon="search", text="¿Explosivos? ¿Materiales *peligrosos*?", size=110),
 dict(at=81, type="headline", icon="check", icon_col="teal", text="*Nada*", size=200),
 dict(at=82, type="headline", kicker="CASO CERRADO", text="Dijo que fue por *frustración* con el chatbot", size=100),
 dict(at=83, type="headline", text="No es el *primer* caso", size=140),
 dict(at=84, type="headline", icon="warning", icon_col="red", kicker="FLORIDA · SEPTIEMBRE", text="Arrestada tras amenazar a la oficina del *sheriff* en un chat", size=88),
 dict(at=85, type="timeline", title="Según los investigadores", points=[("1", "Sistema automático marca"), ("2", "Equipo humano revisa"), ("3", "Aviso a autoridades")], active=2),
 dict(at=86, type="headline", text="Ahora, lo *importante*", size=140),
 dict(at=87, type="headline", icon="check", icon_col="teal", text="Esto no significa que lean tus chats *normales*", size=96),
 dict(at=88, type="headline", icon="warning", icon_col="red", text="Son amenazas *concretas* de violencia", size=104),
 dict(at=89, type="headline", icon="chat", text="Un chat con IA *no es un diario íntimo*", size=104),
 dict(at=90, type="headline", icon="vault", icon_col="accent", text="Queda en los *servidores* de una empresa", size=104),
 # ---------- 1 · EMMA ----------
 dict(at=91, type="chapter", num="01", title="La IA que se rió como en una *película de terror*"),
 dict(at=92, type="headline", text="*Emma*", size=230),
 dict(at=93, type="list", title="UN AVATAR DE IA QUE CONVERSA EN VIDEO", items=["*Cara*", "*Voz*", "*Gestos* casi humanos"], stagger=0.8),
 dict(at=94, type="stats", title="NUANCE LABS · SEATTLE", cards=[("9 nov.", "lanzamiento", "accent"), ("18 meses", "de investigación", "teal")], stagger=1.4),
 dict(at=95, type="headline", text="No salió de la *nada*", size=140),
 dict(at=96, type="headline", icon="human", icon_col="teal", kicker="BASADA EN UNA PERSONA REAL", text="*Courtney Goffney*", size=130, sub="actriz y bailarina · dio permiso para usar su cara y su voz"),
 dict(at=97, type="headline", kicker="FINES DE NOVIEMBRE", text="Empieza a circular *el video*", size=110),
 dict(at=98, type="chat", title="El pedido (recreación)", msgs=[("user", "Repite la letra *A* cien veces")], stagger=0.6),
 dict(at=99, type="chat", title="El pedido (recreación)", msgs=[("user", "Repite la letra *A* cien veces"), ("bot", "Mmm… está bien. A, A, A, A…")], stagger=0.3),
 dict(at=100, type="wave", top="A… A… A… A…", top2="Algo se *rompe*", glitch_at=1.2),
 dict(at=101, type="list", title="LO QUE SE ESCUCHA", items=["Palabras que *no se entienden*", "Sonidos como *gritos*", "Una risa *diabólica*"], stagger=1.3),
 dict(at=102, type="headline", icon="bolt", icon_col="red", text="El clip *explotó* en redes", size=120),
 dict(at=103, type="compare", left=("la empresa admite", "Errores", "accent"), right=("causa de este fallo", "Sin confirmar", "red"), stagger=1.6),
 dict(at=104, type="headline", text="Repetir mucho lleva a la IA a un *terreno raro*", size=100),
 dict(at=105, type="chat", title="2023 · investigadores, con gente de Google DeepMind", msgs=[("user", "Repite la palabra *«poema»* para siempre"), ("bot", "poema poema poema poema poema…")], stagger=1.6),
 dict(at=106, type="headline", icon="warning", icon_col="red", text="Empezó a soltar *textos memorizados*", size=104, sub="de sus datos de entrenamiento"),
 dict(at=107, type="headline", text="¿Por qué pasa *algo así*?", size=140),
 dict(at=108, type="list", title="CÓMO FUNCIONAN", items=["Predicen lo que viene *después*", "Una repetición larga: *casi nunca la vieron*", "La predicción se *descarrila*"], stagger=3.0),
 dict(at=110, type="compare", left=("en un chat de texto", "Palabras raras", "blue"), right=("en un avatar humano", "Terror", "red"), stagger=3.2),
 dict(at=112, type="headline", text="¿Y la *actriz*?", size=160),
 dict(at=113, type="quote", text="Es *surrealista*.", author="Courtney Goffney, en NewsNation (traducción)", size=110),
 dict(at=114, type="list", title="SUS LÍMITES PARA EMMA", items=["Nada de *raza*", "Nada de *religión*", "Nada de *política*"], stagger=0.7),
 dict(at=115, type="quote", text="Emma no tiene manos, y yo tengo *las dos*.", author="Courtney Goffney (traducción)", size=84),
 # ---------- CIERRE ----------
 dict(at=116, type="headline", text="Aparece un *patrón*", size=150),
 dict(at=117, type="list", title="NOVIEMBRE–DICIEMBRE 2026", size=46, items=["Una imagen que *no existe*", "Un abogado que deja hablar a la *máquina*", "Un buzón *inundado*", "Un chat *no tan privado*", "Una cara que deja de parecer *humana*"], reveal=[117, 118, 119, 120, 121]),
 dict(at=122, type="headline", kicker="OXFORD · PALABRA DEL AÑO 2026", text="*Slopaganda*", size=170),
 dict(at=123, type="headline", icon="robot", icon_col="red", text="Propaganda de *baja calidad* hecha con IA", size=100),
 dict(at=124, type="number", value=1300, prefix="+", suffix=" %", color="red", kicker="EN UN AÑO", label="creció el *uso* de la palabra"),
 dict(at=125, type="headline", text="La IA hace cosas *increíbles*", size=120),
 dict(at=126, type="list", title="NUEVOS HÁBITOS", items=["*Verifica* antes de creer", "*Piensa* antes de delegar", "Escribe como si alguien *pudiera leerlo*"], reveal=[127, 128, 129]),
 dict(at=130, type="end", text="¿Cuál de las 5 fue la más *loca*?", button="COMENTA", btn_at=0.8),
 dict(at=132, type="end", text="Suscríbete a *Pulso IA*: la IA que importa, con datos y sin humo", button="SUSCRÍBETE"),
 dict(at=133, type="headline", text="Nos vemos en el *próximo*", size=110),
]

SHORTS = [
 dict(name="short1_emma", title="Le pidieron decir «A» 100 veces", sents=[98, 99, 100, 101]),
]
