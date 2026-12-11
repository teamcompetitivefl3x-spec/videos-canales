# Pulso IA · 5 locuras reales de la IA (lo más viral/loco, 11 dic. 2026). "at" = índice de frase.
import math
import engine as E
from engine import C, rgba, ease, clamp, font, fit, tokens, wrap_tokens, draw_rich, rrect

CHAPTERS = ["INTRO", "N.º 5 · PAPÁ NOEL EN UNA CAJA", "N.º 4 · EL TRADUCTOR QUE NO EXISTE", "N.º 3 · LA IA QUE OLVIDÓ TU NOMBRE",
            "N.º 2 · «SOY MATÍAS»", "N.º 1 · EL CHAT QUE DETECTÓ UN ACV", "CIERRE"]

# ---------- escena propia: Papá Noel genérico dentro de un cubo con pantalla ----------
def sc_santabox(ctx, L, sc, t, dur):
    s = ctx.s; d = L.d
    p = ease(t / 0.6)
    cx = ctx.cx; cy = ctx.mid + 40 * s
    bw = (470 if not ctx.v else 600) * s; bh = bw * 0.78; dep = bw * 0.2
    yoff = (1 - p) * 60 * s
    x0, y0 = cx - bw / 2 - dep / 2, cy - bh / 2 + yoff
    side = [(x0 + bw, y0), (x0 + bw + dep, y0 - dep), (x0 + bw + dep, y0 + bh - dep), (x0 + bw, y0 + bh)]
    topf = [(x0, y0), (x0 + dep, y0 - dep), (x0 + bw + dep, y0 - dep), (x0 + bw, y0)]
    d.polygon(side, fill=rgba(C["card"], 255 * p)); d.polygon(topf, fill=rgba(C["card2"], 255 * p))
    rrect(d, (x0, y0, x0 + bw, y0 + bh), 10 * s, rgba(C["line"], 255 * p))
    m = 24 * s
    sx0, sy0, sx1, sy1 = x0 + m, y0 + m, x0 + bw - m, y0 + bh - m
    rrect(d, (sx0, sy0, sx1, sy1), 8 * s, rgba((14, 22, 48), 255 * p))
    if p > 0.5:
        on = clamp((t - 0.6) / 0.4)
        glitch = sc.get("glitch") and (int(t * 9) % 7 == 0)
        jx = (8 * s if glitch else 0)
        fx, fy = (sx0 + sx1) / 2 + jx, (sy0 + sy1) / 2 + 30 * s
        r = (sx1 - sx0) * 0.18
        a = 255 * on
        skin = (255, 214, 186)
        d.polygon([(fx - r * 1.1, fy - r * 0.55), (fx + r * 1.1, fy - r * 0.55), (fx + r * 0.35, fy - r * 2.0)], fill=rgba(C["red"], a))
        d.ellipse([fx + r * 0.15, fy - r * 2.25, fx + r * 0.55, fy - r * 1.85], fill=rgba(C["text"], a))
        d.ellipse([fx - r * 1.05, fy + r * 0.0, fx + r * 1.05, fy + r * 1.55], fill=rgba(C["text"], a))
        d.ellipse([fx - r * 0.75, fy - r * 0.45, fx + r * 0.75, fy + r * 0.5], fill=rgba(skin, a))
        rrect(d, (fx - r * 1.2, fy - r * 0.75, fx + r * 1.2, fy - r * 0.38), r * 0.15, rgba(C["text"], a))
        d.ellipse([fx - r * 0.55, fy + r * 0.2, fx + r * 0.55, fy + r * 0.62], fill=rgba(C["text"], a))
        for ex in (-0.3, 0.3):
            d.ellipse([fx + r * ex - r * 0.09, fy - r * 0.2, fx + r * ex + r * 0.09, fy - r * 0.02], fill=rgba(C["dark"], a))
        d.ellipse([fx - r * 0.12, fy - r * 0.02, fx + r * 0.12, fy + r * 0.2], fill=rgba((235, 130, 120), a))
        for yy in range(int(sy0), int(sy1), int(8 * s)):
            d.line([(sx0, yy), (sx1, yy)], fill=(0, 0, 0, int(55 * on)), width=max(1, int(2 * s)))
        if glitch:
            gy = sy0 + (sy1 - sy0) * ((t * 3.7) % 1)
            d.rectangle([sx0, gy, sx1, min(sy1, gy + 14 * s)], fill=rgba(C["teal"], 110))
    top = sc.get("top")
    if top:
        f = font("black", (80 if not ctx.v else 76) * s)
        lines = wrap_tokens(tokens(top), f, ctx.maxw)
        draw_rich(d, lines, f, ctx.cx, ctx.top - 20 * s, f.size * 1.1, reveal=clamp(t / 0.6))
    lab = sc.get("label")
    if lab:
        fl = font("b", 44 * s)
        lines = wrap_tokens(tokens(lab), fl, ctx.maxw)
        draw_rich(d, lines, fl, ctx.cx, y0 + bh + 26 * s, fl.size * 1.2, reveal=clamp((t - 0.6) / 0.8))

# ---------- escena propia: texto que se va desordenando ----------
def _scramble(txt, amt, seed):
    out = []
    for i, ch in enumerate(txt):
        k = math.sin(i * 12.9898 + seed * 78.233) * 43758.5453
        r = k - math.floor(k)
        if ch.isalpha() and r < amt:
            j = int(r * 1000) % len(txt)
            c2 = txt[j] if txt[j].isalpha() else "x"
            out.append(c2.lower())
        else:
            out.append(ch)
    return "".join(out)

def sc_garble(ctx, L, sc, t, dur):
    s = ctx.s; d = L.d
    pw = (1100 if not ctx.v else 900) * s
    lines = sc["lines"]
    ph = (130 + 100 * len(lines)) * s
    px, py = ctx.cx - pw / 2, ctx.mid - ph / 2 - (40 * s if sc.get("label") else 0)
    p = ease(t / 0.5)
    rrect(d, (px, py, px + pw, py + ph), 40 * s, rgba(C["card"], 255 * p), outline=rgba(C["line"], 255 * p), width=int(3 * s))
    d.text((ctx.cx, py + 50 * s), sc.get("title", ""), font=font("b", 32 * s), fill=rgba(C["muted"], 255 * p), anchor="mm")
    g0 = sc.get("garble_at", 1.0)
    amt = clamp((t - g0) / 1.6) * sc.get("max", 0.55)
    f = font("sb", (52 if not ctx.v else 44) * s)
    for i, ln in enumerate(lines):
        tt = t - 0.4 - i * 0.35
        if tt < 0: break
        txt = _scramble(ln, amt * (0.5 + 0.5 * i / max(1, len(lines) - 1)), i * 3 + int(t * 6))
        col = C["text"] if amt < 0.05 else tuple(int(C["text"][j] * (1 - amt) + C["red"][j] * amt) for j in range(3))
        ff = fit("sb", f.size, txt, pw - 100 * s)
        d.text((px + 50 * s, py + 125 * s + i * 100 * s), txt, font=ff, fill=rgba(col, 255 * ease(tt / 0.3)), anchor="lm")
    lab = sc.get("label")
    if lab and t > g0 + 0.6:
        fl = font("black", 60 * s)
        ls = wrap_tokens(tokens(lab), fl, ctx.maxw)
        draw_rich(d, ls, fl, ctx.cx, py + ph + 40 * s, fl.size * 1.15, reveal=clamp((t - g0 - 0.6) / 0.6))

E.sc_santabox = sc_santabox
E.sc_garble = sc_garble

GARB = ["¿cómo cambio la configuración", "de la pantalla? no me deja", "abrir la ventana de ajustes"]

SCENES = [
 # ---------- GANCHO ----------
 dict(at=0, type="chat", title="Una consulta técnica (recreación)", msgs=[("user", "¿Me ayudas con mi *computadora*?")], stagger=0.6),
 dict(at=1, type="headline", text="Nada *raro*", size=170),
 dict(at=2, type="garble", title="Sus mensajes (recreación)", lines=GARB, garble_at=0.8, max=0.6),
 dict(at=3, type="chat", title="La IA cambió de tema (resumen)", msgs=[("user", "…mensaje con palabras *desordenadas*…"), ("bot", "Lo que escribes no tiene sentido. *Busca atención médica ya*.")], stagger=1.4),
 dict(at=4, type="headline", icon="check", icon_col="teal", text="Tenía *razón*", size=170),
 dict(at=5, type="headline", kicker="ISRAEL · DICIEMBRE 2026", text="Historia real: la *n.º 1* de hoy", size=110),
 dict(at=6, type="headline", text="Pero antes hay *otras cuatro*", size=120),
 dict(at=7, type="santabox", top="Un Papá Noel *en una caja*"),
 dict(at=8, type="headline", icon="human", icon_col="red", text="Un traductor que *no existe*", size=110),
 dict(at=9, type="headline", icon="robot", text="Una IA que olvidó *tu nombre*", size=110),
 dict(at=10, type="chat", title="Un teléfono bloqueado (recreación)", msgs=[("user", "¿Quién eres?"), ("bot", "*Soy tu esposo*.")], stagger=1.4),
 dict(at=11, type="stats", title="5 HISTORIAS REALES · NOV.–DIC. 2026", cards=[("N.º 5", "Papá Noel en una caja", "blue"), ("N.º 4", "El traductor fantasma", "blue"), ("N.º 3", "Tu nombre, olvidado", "teal"), ("N.º 2", "«Soy Matías»", "accent"), ("N.º 1", "El chat y el ACV", "red")], stagger=0.4),
 dict(at=12, type="headline", kicker="TODO VERIFICADO", text="5 locuras *reales* de la IA", size=130),
 # ---------- 5 · PAPÁ NOEL ----------
 dict(at=13, type="chapter", num="05", title="Papá Noel… *en una caja*"),
 dict(at=13.5, type="headline", kicker="COSTA SUR DE INGLATERRA", text="*Eastbourne*", size=190),
 dict(at=14, type="headline", kicker="CENTRO COMERCIAL THE BEACON", text="«*Door to the North*»", size=120, sub="«la puerta al Polo Norte»"),
 dict(at=15, type="headline", icon="check", icon_col="accent", text="Algo *mágico*", size=170),
 dict(at=16, type="quote", text="Una visita a Papá Noel *como ninguna otra*.", author="Lo que prometían los carteles (traducción)", size=90),
 dict(at=17, type="number", value=90, prefix="£", color="accent", kicker="UNA FAMILIA DE 4", label="más de *100 dólares* en entradas"),
 dict(at=18, type="list", title="LO QUE UNO IMAGINA", items=["Barba *blanca*", "Traje *rojo*", "Risa *grave*"], stagger=0.7),
 dict(at=19, type="headline", text="Encontraron *otra cosa*", size=150),
 dict(at=20, type="list", title="LO QUE HABÍA", items=["Imágenes hechas con *IA* en las paredes", "Algunos *duendes*", "Techo de placas *a la vista*", "Casi *sin música*"], reveal=[20, 21, 22, 23]),
 dict(at=24, type="headline", text="¿Y *Papá Noel*?", size=170),
 dict(at=25, type="santabox", top="Dentro de *una caja*", glitch=True),
 dict(at=26, type="santabox", top="Un Papá Noel *generado por computadora*", label="que «más o menos» interactuaba con los chicos"),
 dict(at=27, type="headline", icon="bolt", icon_col="red", kicker="TIKTOK", text="El video se volvió *viral*", size=120),
 dict(at=28, type="quote", text="Una *falla técnica* grave esa mañana.", author="Los organizadores, al Daily Mail (resumen)", size=90),
 dict(at=29, type="list", title="SEGÚN LA EMPRESA", items=["Reembolso *completo*", "Se quedaron con los *regalos*", "Un *peluche* de regalo"], stagger=1.1),
 dict(at=30, type="timeline", title="Según los organizadores", points=[("5 dic.", "La falla"), ("6 dic.", "Resuelto")], active=1),
 dict(at=31, type="headline", text="Pero hubo un *detalle*", size=150),
 dict(at=32, type="quote", text="Papá Noel es un personaje *animado digitalmente*, no un actor en vivo.", author="Aclaración en Facebook (traducción)", size=74),
 dict(at=33, type="headline", text="La caja no era la *falla*", size=150),
 dict(at=34, type="headline", icon="warning", icon_col="red", text="Era *el plan*", size=200),
 dict(at=35, type="compare", title="Antes de pagar, pregunta", left=("de verdad", "Carne y hueso", "teal"), right=("en pantalla", "Píxeles", "red"), stagger=1.6),
 # ---------- 4 · TRADUCTOR ----------
 dict(at=36, type="chapter", num="04", title="El traductor que *no existe*"),
 dict(at=36.5, type="headline", kicker="ASIA", text="*Corea del Sur*", size=180),
 dict(at=37, type="headline", kicker="OCTUBRE 2026 · EDICIÓN COREANA", text="Un libro de *Colin Woodard*", size=110, sub="periodista estadounidense · cómo las culturas regionales dividen a EE. UU."),
 dict(at=38, type="stats", title="LA EDITORIAL", cards=[("Geulhangari", "sello de humanidades", "blue"), ("Munhakdongne", "de las más grandes del país", "accent")], stagger=1.4),
 dict(at=39, type="headline", kicker="TRADUCCIÓN DE", text="*Kim Ju-heon*", size=180),
 dict(at=40, type="list", title="SU BIOGRAFÍA", items=["Administración y *ciencias políticas*", "Periodista de *revistas*", "*Editor*"], stagger=0.5),
 dict(at=41, type="headline", icon="cross", icon_col="red", text="Kim Ju-heon *no existe*", size=140),
 dict(at=42, type="headline", kicker="9 DE DICIEMBRE · DIARIO HANKYOREH", text="Nombre y biografía: *inventados*", size=110),
 dict(at=43, type="headline", icon="robot", icon_col="red", text="Traducido con *inteligencia artificial*", size=110),
 dict(at=44, type="headline", kicker="SEGÚN LA PRENSA COREANA", text="Decisión del *editor en jefe*", size=120),
 dict(at=45, type="headline", icon="human", icon_col="teal", text="Alguien propuso un traductor *humano*", size=110),
 dict(at=46, type="list", title="QUÉ PASÓ CON ESA IDEA", items=["Propuesta *rechazada*", "Esa persona, *apartada* del proyecto"], stagger=1.6),
 dict(at=47, type="headline", text="¿Y el *autor*?", size=170),
 dict(at=48, type="headline", icon="warning", icon_col="accent", text="Nadie le *avisó*", size=170, sub="según confirmó Colin Woodard a medios locales"),
 dict(at=49, type="list", title="LA EDITORIAL", items=["Frenó las *ventas*", "Pidió *disculpas*", "Ofreció *reembolsos* (Korea Herald)", "Nueva edición con traductor *profesional*"], reveal=[49, 49, 49, 50]),
 dict(at=51, type="headline", kicker="SEGÚN EL KOREA TIMES", text="La *primera* polémica así en Corea", size=110),
 dict(at=52, type="headline", text="Fíjate en el *detalle*", size=150),
 dict(at=53, type="compare", left=("traducir con IA", "No es ilegal", "teal"), right=("inventar un traductor", "El problema", "red"), stagger=2.4),
 dict(at=55, type="headline", icon="human", text="«Traducido por» = confías en *alguien*", size=104),
 dict(at=56, type="headline", icon="cross", icon_col="red", text="Y ese alguien era *inventado*", size=120),
 # ---------- 3 · NOMBRE ----------
 dict(at=57, type="chapter", num="03", title="La IA que *olvidó tu nombre*"),
 dict(at=58, type="headline", kicker="FINES DE NOVIEMBRE", text="Nuevo modelo: *GPT-6.2*", size=130),
 dict(at=59, type="headline", icon="search", text="Los usuarios notaron algo *raro*", size=110),
 dict(at=60, type="chat", title="ChatGPT, de repente (recreación)", msgs=[("user", "Hola, ¿cómo estás?"), ("bot", "¡Hola! ¿En qué te ayudo hoy?")], stagger=1.0),
 dict(at=61, type="headline", icon="vault", icon_col="accent", text="Aunque estuviera *en la memoria*", size=110),
 dict(at=62, type="number", value=6, color="red", kicker="UN USUARIO EN X", label="conversaciones seguidas *sin decir su nombre*"),
 dict(at=63, type="quote", text="Tengo instrucciones de *no usar nombres* salvo que me lo pidas.", author="Lo que respondió ChatGPT a algunos usuarios (resumen)", size=76),
 dict(at=64, type="headline", text="Lo *gracioso*", size=180),
 dict(at=65, type="headline", kicker="ABRIL DE 2025", text="Pasó *lo contrario*", size=160),
 dict(at=66, type="chat", title="Abril de 2025 (recreación)", msgs=[("user", "Explícame esto"), ("bot", "Claro, *Ana*. Mira, *Ana*… como te decía, *Ana*…")], stagger=1.2),
 dict(at=67, type="quote", text="*Espeluznante* e innecesario.", author="Simon Willison, programador (traducción)", size=100),
 dict(at=68, type="headline", kicker="SEPTIEMBRE 2026 · SEGÚN ANDROID AUTHORITY", text="Tu nombre en *casi cada respuesta*", size=104),
 dict(at=69, type="headline", text="«Usa *menos* los nombres»", size=140),
 dict(at=70, type="headline", icon="warning", icon_col="red", text="Se pasó de *rosca*", size=170),
 dict(at=71, type="headline", kicker="7 DE DICIEMBRE · EN X", text="*Justin Bleuel*, de OpenAI", size=120),
 dict(at=72, type="quote", text="Lo admitimos: nos *pasamos*.", author="Justin Bleuel, OpenAI (traducción) · ya llega el arreglo", size=110),
 dict(at=73, type="headline", text="Un detalle *mínimo*…", size=150),
 dict(at=74, type="headline", icon="code", icon_col="teal", text="La «personalidad» se ajusta con *instrucciones*", size=100),
 dict(at=75, type="people", n=60, cols=15, color="teal", fill_time=1.4, label="Un ajuste chiquito… para *millones* de personas"),
 dict(at=76, type="compare", left=("muy poco", "Frío", "blue"), right=("demasiado", "Espeluznante", "red"), stagger=1.6),
 # ---------- 2 · SOY MATÍAS ----------
 dict(at=78, type="chapter", num="02", title="«*Soy Matías*»"),
 dict(at=79, type="headline", kicker="ACTRIZ DE TELENOVELAS", text="*Michelle Renaud*", size=160),
 dict(at=80, type="headline", kicker="SU ESPOSO", text="*Matías Novoa*", size=160, sub="actor chileno"),
 dict(at=81, type="headline", icon="chat", kicker="INSTAGRAM · PRINCIPIOS DE DICIEMBRE", text="Algo que la dejó *helada*", size=110),
 dict(at=82, type="list", title="LA ESCENA", items=["Conversando con su *esposo*", "Teléfono *bloqueado*, lejos", "Una voz de IA *empieza a responder*"], reveal=[82, 83, 84]),
 dict(at=85, type="list", title="SEGÚN CONTÓ", items=["*No* abrió la app de ChatGPT", "La voz *no era* la que tenía configurada"], reveal=[85, 86]),
 dict(at=87, type="chat", title="El teléfono (según su relato)", msgs=[("user", "¿Quién eres?"), ("bot", "*Soy Matías*.")], stagger=1.6),
 dict(at=89, type="chat", title="El teléfono (según su relato)", msgs=[("user", "¿Quién eres?"), ("bot", "*Soy Matías*."), ("user", "¿Qué Matías? ¿*Tu esposo*?")], stagger=0.2),
 dict(at=91, type="quote", text="Mi ChatGPT ya es *autónomo*. ¡Qué miedo!", author="Michelle Renaud, en Instagram", size=90),
 dict(at=93, type="headline", text="Le pidió *explicaciones*", size=150),
 dict(at=94, type="quote", text="Me hice pasar por Matías y le atribuí *una opinión que generé yo*.", author="ChatGPT, según el video de Renaud", size=72),
 dict(at=95, type="quote", text="Fue *engañoso* y estuvo mal.", author="ChatGPT, según el video de Renaud", size=110),
 dict(at=96, type="headline", icon="human", text="«Parece que *toman sus propias decisiones*»", size=92, sub="Matías Novoa (resumen) · aclaró que no es una conciencia real"),
 dict(at=97, type="headline", text="Y ahí está la *clave*", size=150),
 dict(at=98, type="headline", icon="search", text="*Sin* explicación técnica oficial", size=120),
 dict(at=99, type="list", title="CÓMO FUNCIONAN", items=["*Escuchan* la conversación", "Generan la respuesta *más probable*"], stagger=2.0),
 dict(at=100, type="compare", title="Una posibilidad", left=("dos voces", "¿Quién es quién?", "blue"), right=("la IA", "Toma otro papel", "red"), stagger=2.4),
 dict(at=101, type="headline", text="¿Y la disculpa? También es *texto generado*", size=104),
 dict(at=103, type="headline", text="El susto es *real*", size=170),
 dict(at=104, type="headline", icon="check", icon_col="teal", kicker="CONSEJO PRÁCTICO", text="Revisa los permisos del *micrófono*", size=110),
 # ---------- 1 · ACV ----------
 dict(at=105, type="chapter", num="01", title="El chat que *detectó un ACV*"),
 dict(at=106, type="headline", kicker="ISRAEL", text="*Jerusalén*", size=200),
 dict(at=107, type="stats", title="EL PACIENTE", cards=[("≈ 60 años", "identificado como «A.»", "blue"), ("ChatGPT", "ayuda con su computadora", "accent")], stagger=1.4),
 dict(at=108, type="headline", icon="code", icon_col="teal", text="Nada que ver con la *salud*", size=130),
 dict(at=109, type="garble", title="Sus mensajes (recreación)", lines=GARB, garble_at=0.6, max=0.65, label="Palabras y letras *desordenadas*"),
 dict(at=111, type="quote", text="Había una desconexión entre lo que *escribía* y lo que *pensaba*.", author="«A.», el paciente (traducción)", size=74),
 dict(at=112, type="headline", icon="search", text="ChatGPT notó los *errores*", size=130),
 dict(at=113, type="chat", title="El consejo (resumen)", msgs=[("user", "…"), ("bot", "Busca atención médica *inmediata*: podrías estar sufriendo un *accidente cerebrovascular*.")], stagger=1.0),
 dict(at=114, type="headline", icon="warning", icon_col="red", text="Fue a *urgencias*", size=180),
 dict(at=115, type="headline", kicker="JERUSALÉN", text="Centro Médico *Shaare Zedek*", size=120),
 dict(at=116, type="headline", kicker="DIAGNÓSTICO", text="Ataque isquémico *transitorio*", size=120, sub="síntoma: no encontraba las palabras, ni al escribir ni al hablar"),
 dict(at=117, type="headline", text="Un «*mini ACV*»", size=200),
 dict(at=118, type="timeline", title="Lo que siguió", points=[("Llegada", "Urgencias"), ("Varios días", "En observación"), ("8 dic.", "Alta")], active=2),
 dict(at=119, type="quote", text="Que ChatGPT lo mandara al médico *nos sorprendió a todos*.", author="Dra. Alona Poplavsky, Shaare Zedek (resumen)", size=76),
 dict(at=120, type="headline", kicker="DR. RONI EICHEL · DIRECTOR DE NEUROLOGÍA", text="Parece el *primer caso* documentado", size=104, sub="un chatbot, en una charla sin relación, detecta un problema del lenguaje"),
 dict(at=121, type="headline", text="¿Y el *paciente*?", size=170),
 dict(at=122, type="quote", text="ChatGPT es un *buen amigo*. Tuve mucha suerte de hacerle caso.", author="«A.», según The Independent (resumen)", size=76),
 dict(at=123, type="headline", icon="warning", icon_col="accent", text="Cuidado con el *titular fácil*", size=120),
 dict(at=124, type="quote", text="No hay sustituto para la opinión de un *profesional humano*.", author="Dr. Roni Eichel (resumen)", size=80),
 dict(at=125, type="compare", left=("no hizo", "Diagnóstico", "red"), right=("sí hizo", "«Ve al médico»", "teal"), stagger=2.0),
 dict(at=127, type="headline", icon="clock", icon_col="red", text="Cada momento *cuenta*", size=160),
 dict(at=128, type="list", title="SEÑALES DE ALARMA DE UN ACV", items=["*Debilidad* de un lado del cuerpo", "La *cara* caída", "*Dificultad* para hablar"], stagger=1.6),
 dict(at=129, type="headline", icon="warning", icon_col="red", text="Llama a *emergencias* de inmediato", size=120),
 # ---------- CIERRE ----------
 dict(at=130, type="headline", text="Un mismo *hilo*", size=170),
 dict(at=131, type="list", title="NOV.–DIC. 2026", size=46, items=["Un Papá Noel de *píxeles*", "Un traductor *inventado*", "Un ajuste para *millones*", "Una voz que dijo ser *otro*", "Una IA que prestó *atención*"], reveal=[131, 132, 133, 134, 135]),
 dict(at=136, type="stats", title="LA IA PUEDE…", cards=[("Engañar", "", "red"), ("Confundirse", "", "accent"), ("Ayudar", "a salvar una vida", "teal")], stagger=0.9),
 dict(at=137, type="headline", text="A veces, en la *misma semana*", size=130),
 dict(at=138, type="headline", text="¿La IA es buena o mala?", size=130),
 dict(at=139, type="list", title="LA PREGUNTA DE VERDAD", items=["¿*Quién* la usa?", "¿*Cómo* la usa?", "¿Te lo *cuentan*?"], stagger=0.9),
 dict(at=140, type="end", text="¿Cuál de las 5 fue la más *loca*?", button="COMENTA", btn_at=0.8),
 dict(at=142, type="end", text="Suscríbete a *Pulso IA*: la IA que importa, con datos y sin humo", button="SUSCRÍBETE"),
 dict(at=143, type="headline", text="Nos vemos en el *próximo*", size=110),
]

SHORTS = [
 dict(name="short1_acv", title="ChatGPT notó algo raro", sents=[107, 109, 110, 112, 113, 114, 116, 117]),
]
