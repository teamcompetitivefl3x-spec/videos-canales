# Pulso IA · La IA que encontró una grieta "galáctica" en el cifrado post-cuántico (explicador, 1 dic. 2026). "at" = índice de frase.
import math
import engine as E
from engine import C, rgba, ease, clamp, font, rrect, tokens, wrap_tokens, draw_rich

CHAPTERS = ["INTRO", "EL CANDADO INVISIBLE", "LA AMENAZA CUÁNTICA", "LAS REDES", "LO QUE ENCONTRÓ LA IA", "UN ATAQUE GALÁCTICO", "QUÉ CAMBIA DE VERDAD", "CIERRE"]

# ---------- escenas propias ----------
def _padlock(d, cx, cy, r, col, a=255, crack=0.0):
    """Candado: arco + cuerpo. crack 0..1 dibuja una grieta progresiva."""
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

def sc_lattice(ctx, L, sc, t, dur):
    """Red de puntos 2D; 'target' agrega un punto con ruido; 'nearest' marca el cruce más cercano; 'skew' inclina la red."""
    s = ctx.s; d = L.d
    step = sc.get("step", 110) * s
    sk = sc.get("skew", 0.35)
    b1 = (step, 0); b2 = (step * sk, step * 0.92)
    cx, cy = ctx.cx, ctx.mid - 40 * s
    pts = []
    for i in range(-14, 15):
        for j in range(-8, 9):
            x = cx + i * b1[0] + j * b2[0]; y = cy + i * b1[1] + j * b2[1]
            if ctx.W * 0.04 < x < ctx.W * 0.96 and ctx.top - 30 * s < y < ctx.bot + 40 * s:
                pts.append((x, y, i, j))
    lp = ease(t / 0.9)
    for j in range(-8, 9):
        y = cy + j * b2[1]; xo = j * b2[0]
        d.line([(cx - 14 * step + xo, y), (cx - 14 * step + xo + 28 * step * lp, y)], fill=rgba(C["line"], 110), width=max(1, int(2 * s)))
    for i in range(-14, 15):
        x0 = cx + i * b1[0] - 8 * b2[0]; y0 = cy - 8 * b2[1]; x1 = cx + i * b1[0] + 8 * b2[0]; y1 = cy + 8 * b2[1]
        d.line([(x0, y0), (x0 + (x1 - x0) * lp, y0 + (y1 - y0) * lp)], fill=rgba(C["line"], 110), width=max(1, int(2 * s)))
    for (x, y, i, j) in pts:
        q = ease((t * 3 - (abs(i) + abs(j)) * 0.08) / 0.5)
        if q <= 0: continue
        r = 9 * s
        d.ellipse([x - r, y - r, x + r, y + r], fill=rgba(C["blue"], 230 * q))
    if sc.get("target"):
        tx, ty = cx + 0.45 * b1[0] + 0.4 * b2[0], cy + 0.4 * b2[1]
        q = ease((t - sc.get("target_at", 1.0)) / 0.5)
        if q > 0:
            r = 16 * s * (1 + 0.15 * math.sin(t * 6))
            d.ellipse([tx - r * 2.2, ty - r * 2.2, tx + r * 2.2, ty + r * 2.2], outline=rgba(C["red"], 160 * q), width=int(3 * s))
            d.ellipse([tx - r, ty - r, tx + r, ty + r], fill=rgba(C["red"], 255 * q))
            if sc.get("target_label"):
                d.text((tx + 50 * s, ty - 30 * s), sc["target_label"], font=font("b", 36 * s), fill=rgba(C["red"], 255 * q), anchor="ls")
        if sc.get("nearest"):
            qn = ease((t - sc.get("nearest_at", 2.2)) / 0.5)
            if qn > 0:
                best = min(pts, key=lambda p: (p[0] - tx) ** 2 + (p[1] - ty) ** 2)
                bx, by = best[0], best[1]
                d.line([(tx, ty), (tx + (bx - tx) * qn, ty + (by - ty) * qn)], fill=rgba(C["accent"], 255), width=int(5 * s))
                r = 22 * s
                d.ellipse([bx - r, by - r, bx + r, by + r], outline=rgba(C["accent"], 255 * qn), width=int(6 * s))
    if sc.get("text"):
        f = font("black", sc.get("size", 70) * s)
        lines = wrap_tokens(tokens(sc["text"]), f, ctx.maxw)
        hh = len(lines) * f.size * 1.15
        y0 = ctx.bot - hh - 40 * s
        a = ease((t - sc.get("text_at", 0.4)) / 0.5)
        rrect(d, (ctx.cx - ctx.maxw / 2 - 20 * s, y0 - 28 * s, ctx.cx + ctx.maxw / 2 + 20 * s, y0 + hh + 20 * s), 30 * s, rgba(C["dark"], 220 * a))
        draw_rich(d, lines, f, ctx.cx, y0, f.size * 1.15, alpha=255 * a)

def sc_power(ctx, L, sc, t, dur):
    """Comparación de potencias de 2: barras horizontales proporcionales al exponente."""
    s = ctx.s; d = L.d; items = sc["items"]
    title = sc.get("title"); y = ctx.top + 20 * s
    if title:
        f = font("xb", 54 * s); tl = wrap_tokens(tokens(title), f, ctx.maxw)
        draw_rich(d, tl, f, ctx.cx, y, 64 * s, alpha=255 * ease(t / 0.4)); y += len(tl) * 64 * s + 60 * s
    emax = max(it[1] for it in items)
    x0 = ctx.cx - ctx.maxw / 2; wmax = ctx.maxw
    rowh = min(200 * s, (ctx.bot - y) / len(items))
    y = max(y, ctx.mid - rowh * len(items) / 2 + 20 * s)
    for i, (lab, e, txt, col) in enumerate(items):
        p = ease((t - 0.3 - i * sc.get("stagger", 1.0)) / 1.0)
        if p <= 0: continue
        yy = y + i * rowh
        d.text((x0, yy), lab, font=font("sb", 38 * s), fill=rgba(C["muted"], 255 * p), anchor="la")
        w = max(8 * s, wmax * e / emax * p)
        rrect(d, (x0, yy + 56 * s, x0 + w, yy + 56 * s + 76 * s), 18 * s, rgba(C[col]))
        fv = font("black", 60 * s); tw = fv.getlength(txt)
        inside = x0 + w + 24 * s + tw > x0 + wmax
        tx = x0 + w - tw - 24 * s if inside else x0 + w + 24 * s
        d.text((tx, yy + 94 * s), txt, font=fv, fill=rgba(C["dark"] if inside else C["text"], 255 * p), anchor="lm")

E.sc_padlock = sc_padlock; E.sc_lattice = sc_lattice; E.sc_power = sc_power

SCENES = [
 # ---------- GANCHO ----------
 dict(at=0, type="padlock", text="Un candado *invisible*", r=150, glow=True),
 dict(at=1, type="padlock", text="Una IA encontró una *grieta*", r=150, crack_at=1.0),
 dict(at=2, type="compare", left=("el de hoy", "Cifrado actual", "blue"), right=("el del futuro", "Post-cuántico", "red"), stagger=1.2),
 dict(at=3, type="headline", icon="check", icon_col="teal", kicker="LOS EXPERTOS", text="«No hay que entrar en *pánico*»", size=110),
 dict(at=4, type="headline", text="¿Las dos cosas *a la vez*?", size=130),
 dict(at=5, type="list", title="EN ESTE VIDEO", size=48, items=["Cómo funciona el *cifrado*", "La amenaza *cuántica*", "Qué encontró la *IA*"], reveal=[5, 6, 7]),
 # ---------- EL CANDADO INVISIBLE ----------
 dict(at=8, type="chapter", num="01", title="El candado *invisible*"),
 dict(at=9, type="headline", icon="money", text="Tus datos viajan como una *carta*", size=100),
 dict(at=10, type="headline", icon="human", icon_col="muted", text="…que pasa por *muchas manos*", size=110),
 dict(at=11, type="compare", title="Necesitan una clave secreta", left=("tu teléfono", "Tú", "blue"), right=("el servidor", "Tu banco", "teal"), stagger=1.0),
 dict(at=12, type="headline", icon="search", icon_col="red", text="Acordada *a la vista de todos*", size=110),
 dict(at=13, type="headline", kicker="EL TRUCO", text="Criptografía de *clave pública*", size=110),
 dict(at=14, type="compare", left=("cerrar", "Cualquiera", "teal"), right=("abrir", "Solo uno", "accent"), stagger=1.4),
 dict(at=15, type="compare", title="Problemas de una sola vía", left=("hacer", "Fácil", "teal"), right=("deshacer", "Casi imposible", "red"), stagger=1.6),
 dict(at=16, type="headline", kicker="EJEMPLO", text="Primo × primo = *fácil*", size=130),
 dict(at=17, type="headline", icon="clock", icon_col="red", text="Volver atrás: más que *la edad del universo*", size=96),
 dict(at=18, type="stats", title="LOS CANDADOS DE SIEMPRE", cards=[("RSA", "números primos gigantes", "accent"), ("Curvas elípticas", "su primo más eficiente", "blue")], stagger=1.6),
 dict(at=19, type="headline", text="Décadas protegiendo *casi todo*", size=120),
 # ---------- LA AMENAZA CUÁNTICA ----------
 dict(at=20, type="chapter", num="02", title="La amenaza *cuántica*"),
 dict(at=20.45, type="headline", kicker="1994", text="Peter *Shor*", size=170, sub="matemático"),
 dict(at=21, type="headline", icon="bolt", icon_col="red", text="Una computadora cuántica *grande* los rompería", size=96),
 dict(at=22, type="headline", text="No es solo *más rápida*", size=130),
 dict(at=23, type="headline", icon="bolt", text="Usa las reglas de la *física cuántica*", size=100),
 dict(at=24, type="headline", icon="warning", icon_col="red", text="Para los primos: *devastador*", size=110),
 dict(at=25, type="headline", icon="check", icon_col="teal", kicker="HOY", text="Esa máquina *no existe*", size=120),
 dict(at=26, type="headline", text="Pero las estimaciones *se acortan*", size=110),
 dict(at=27, type="number", value=1, prefix="< ", suffix=" millón", color="red", kicker="GOOGLE · 2025", label="de cúbits para romper *RSA-2048*"),
 dict(at=28, type="bars", title="Cúbits estimados para romper RSA-2048", items=[("Antes", 20, "blue", "≈ 20 M"), ("2025", 1, "red", "< 1 M")]),
 dict(at=29, type="headline", icon="warning", icon_col="red", text="Un peligro que empieza *hoy*", size=120),
 dict(at=30, type="headline", kicker="HARVEST NOW, DECRYPT LATER", text="Guardar ahora, *descifrar después*", size=100),
 dict(at=31, type="timeline", title="El plan del espía", points=[("Hoy", "Graba tus datos cifrados"), ("Años", "Los guarda"), ("Futuro", "Los abre con una cuántica")], active=2),
 dict(at=32, type="headline", text="Una *mudanza* enorme", size=140),
 dict(at=33, type="headline", kicker="13 DE AGOSTO DE 2024", text="NIST publica los estándares *post-cuánticos*", size=96),
 dict(at=34, type="padlock", text="Candados contra *computadoras cuánticas*", r=130, col="teal", size=70),
 dict(at=35, type="stats", title="LOS DOS MÁS IMPORTANTES", cards=[("ML-KEM", "acordar claves secretas", "teal"), ("ML-DSA", "firmas digitales", "blue")], stagger=1.6),
 dict(at=36, type="headline", text="Ya los estás *usando*", size=140),
 dict(at=37, type="timeline", title="Activado por defecto", points=[("2024", "Chrome"), ("2025", "Sistemas de Apple")], active=1),
 dict(at=38, type="number", value=50, prefix="+", suffix=" %", color="teal", kicker="CLOUDFLARE · FINES DE 2025", label="del tráfico humano ya iba con cifrado *post-cuántico*"),
 # ---------- LAS REDES ----------
 dict(at=39, type="chapter", num="03", title="Candados hechos de *redes*"),
 dict(at=40, type="headline", icon="cross", icon_col="red", text="Ya no son *números primos*", size=120),
 dict(at=41, type="headline", kicker="EN INGLÉS: LATTICES", text="*Retículos*", size=190),
 dict(at=42, type="lattice", text="Una cuadrícula *infinita* de puntos", size=64, skew=0.0),
 dict(at=43, type="headline", kicker="NO EN 2 DIMENSIONES", text="En *cientos* de dimensiones", size=120),
 dict(at=44, type="lattice", target=True, target_at=0.5, target_label="punto con ruido", text="Un punto *con ruido*", size=60, skew=0.35),
 dict(at=45, type="lattice", target=True, target_at=0.0, nearest=True, nearest_at=0.6, text="Encuentra el cruce *más cercano*", size=60, skew=0.35, text_at=0.0),
 dict(at=46, type="headline", icon="check", icon_col="teal", text="En 2D: *juego de niños*", size=120),
 dict(at=47, type="headline", icon="bolt", icon_col="red", text="En cientos: los caminos *explotan*", size=110),
 dict(at=48, type="compare", title="¿Quién lo resuelve rápido?", left=("computadoras normales", "Nadie", "red"), right=("cuánticas conocidas", "Nadie", "red"), stagger=1.6),
 dict(at=49, type="headline", kicker="LEARNING WITH ERRORS", text="Aprender *con errores*", size=130, sub="el corazón de ML-KEM"),
 dict(at=50, type="headline", text="Un detalle *importante*", size=130),
 dict(at=51, type="compare", left=("en teoría", "Redes al azar", "blue"), right=("lo que se usa", "Redes ordenadas", "accent"), stagger=1.6),
 dict(at=52, type="lattice", text="Estructura *ordenada*, simetrías que *se repiten*", size=56, skew=0.0),
 dict(at=53, type="headline", icon="bolt", text="En un celular: *milisegundos*", size=110),
 dict(at=54, type="headline", icon="search", icon_col="red", text="¿Esa estructura esconde un *atajo*?", size=110),
 # ---------- LO QUE ENCONTRÓ LA IA ----------
 dict(at=55, type="chapter", num="04", title="Lo que encontró *la IA*"),
 dict(at=55.35, type="headline", kicker="30 DE NOVIEMBRE DE 2026", text="Anthropic publica *4 artículos*", size=110),
 dict(at=56, type="headline", icon="robot", kicker="SEGÚN ANTHROPIC", text="Los descubrió un modelo *interno* de Claude", size=96, sub="no disponible al público"),
 dict(at=57, type="number", value=283, color="accent", kicker="ARTÍCULO PRINCIPAL", label="páginas"),
 dict(at=58, type="headline", icon="bolt", text="Un algoritmo *cuántico* que usa el *orden* de la red", size=92),
 dict(at=59, type="headline", kicker="EN JERGA", text="Tiempo *cuasi polinomial*", size=120),
 dict(at=60, type="bars", title="Costo del ataque con redes enormes (ilustrativo)", items=[("Lo que se creía", 100, "blue", "muchísimo"), ("El nuevo ataque", 40, "red", "bastante menos")]),
 dict(at=61, type="padlock", text="Una grieta *teórica*", r=140, crack_at=0.4),
 dict(at=62, type="headline", text="Algo todavía *más llamativo*", size=120),
 dict(at=63, type="headline", icon="code", text="No quedó solo *en papel*", size=120),
 dict(at=64, type="headline", kicker="LEAN", text="Una computadora revisa *cada paso*", size=100),
 dict(at=65, type="stats", title="VERIFICADO POR MÁQUINA", cards=[("132", "teoremas principales", "teal"), ("190", "enunciados más", "blue")], stagger=1.4),
 dict(at=66, type="headline", icon="robot", text="Esa traducción también la escribió *la IA*", size=96),
 dict(at=67, type="headline", text="Un *antecedente*", size=150),
 dict(at=68, type="headline", kicker="ABRIL DE 2024", text="Otro supuesto ataque *cuántico*", size=110, sub="publicado por el investigador Yilei Chen"),
 dict(at=69, type="headline", icon="warning", icon_col="red", text="La comunidad *en alerta*", size=120),
 dict(at=70, type="timeline", title="Abril de 2024", points=[("Día 1", "Se publica"), ("≈ 9 días", "Encuentran un error"), ("Después", "Se retira la afirmación")], active=1),
 dict(at=71, type="compare", left=("2024", "Revisión humana", "blue"), right=("2026", "Verificado por máquina", "teal"), stagger=1.2),
 dict(at=72, type="headline", text="No es la *primera vez*", size=130),
 dict(at=73, type="headline", kicker="JULIO DE 2026", text="Claude Mythos Preview debilitó a *HAWK*", size=96, sub="candidato a firma digital basado en redes"),
 dict(at=74, type="headline", icon="cross", icon_col="red", text="HAWK: *retirado*", size=140),
 # ---------- UN ATAQUE GALÁCTICO ----------
 dict(at=75, type="chapter", num="05", title="Un ataque *galáctico*"),
 dict(at=75.3, type="headline", text="¿Se rompió el cifrado de *internet*?", size=110),
 dict(at=76, type="headline", text="*No*", size=280),
 dict(at=77, type="headline", text="La parte *más interesante*", size=120),
 dict(at=78, type="timeline", title="Antes de publicar", points=[("16 nov.", "Borradores a criptógrafos"), ("30 nov.", "Publicación")], active=0),
 dict(at=79, type="number", value=21, color="blue", kicker="STANFORD · MIT · IBM · Y MÁS", label="expertos en criptografía evaluaron el hallazgo"),
 dict(at=80, type="headline", kicker="SU VEREDICTO", text="*Galáctico*", size=200),
 dict(at=81, type="headline", icon="search", text="Mejor… solo para problemas *gigantescos*", size=100, sub="que nunca aparecen en la vida real"),
 dict(at=82, type="headline", text="Los *números*", size=150),
 dict(at=83, type="headline", kicker="NI SIQUIERA", text="2¹⁰⁰⁰ *operaciones cuánticas*", size=110, sub="alcanzarían contra la versión más chica de ML-KEM"),
 dict(at=84, type="power", title="Potencias de 2 (largo de barra = exponente)", items=[("Átomos del universo observable", 265, "≈ 2²⁶⁵", "blue"), ("Ni esto alcanza para el ataque", 1000, "2¹⁰⁰⁰", "red")], stagger=0.9),
 dict(at=85, type="headline", text="Sin comparación *física*", size=130),
 dict(at=86, type="quote", text="No es práctico para los tamaños de *ML-KEM y ML-DSA*.", author="Artículo principal (paráfrasis)", size=70),
 dict(at=87, type="headline", icon="cross", icon_col="teal", kicker="ANTHROPIC LO INTENTÓ", text="¿Amenaza práctica? *No pudo*", size=104),
 dict(at=88, type="headline", icon="check", icon_col="teal", text="Sin mejoras contra computadoras *normales*", size=100),
 dict(at=89, type="headline", text="¿Y *RSA*?", size=190),
 dict(at=90, type="headline", icon="cross", icon_col="muted", text="Nada que ver", size=140),
 dict(at=92, type="compare", title="Computadora cuántica necesaria", left=("para RSA", "Mucho menor", "red"), right=("para este ataque", "Galáctica", "blue"), stagger=1.4),
 # ---------- QUÉ CAMBIA ----------
 dict(at=93, type="chapter", num="06", title="Qué cambia *de verdad*"),
 dict(at=93.35, type="headline", text="¿Por qué es *noticia*?", size=140),
 dict(at=95, type="headline", kicker="RAZÓN 1", text="La *matemática*", size=150),
 dict(at=96, type="compare", title="Confianza de Anthropic a largo plazo", left=("redes ordenadas", "Baja", "red"), right=("redes al azar", "Sube", "teal"), stagger=1.6),
 dict(at=98, type="headline", icon="check", icon_col="teal", text="ML-KEM y ML-DSA: entre los *más fuertes*", size=100),
 dict(at=99, type="headline", kicker="REGLA DE ORO", text="Los ataques solo *mejoran*", size=120),
 dict(at=100, type="headline", icon="warning", text="Se espera que este ataque se *perfeccione*", size=100),
 dict(at=101, type="list", title="LOS EXPERTOS RECOMIENDAN", size=48, items=["Seguir con la mudanza *post-cuántica*", "Combinarla con el cifrado *clásico*", "Poder cambiar de candado *rápido*"], stagger=0.9),
 dict(at=102, type="headline", kicker="RAZÓN 2", text="Algo *más grande*", size=150),
 dict(at=103, type="headline", icon="clock", text="Normalmente: *años* de especialistas", size=104),
 dict(at=104, type="list", title="ESTA VEZ", size=48, items=["Una IA encontró la *idea*", "Otros modelos escribieron la *prueba formal*", "Una computadora la *verificó*"], stagger=1.3),
 dict(at=105, type="headline", icon="bolt", text="Candados puestos a prueba *mucho más rápido*", size=100),
 dict(at=106, type="headline", icon="robot", text="Quienes buscan grietas ya *no son solo personas*", size=96),
 # ---------- CIERRE ----------
 dict(at=107, type="chapter", num="07", title="¿Y tú qué *haces*?"),
 dict(at=108, type="headline", text="Prácticamente *nada*", size=150),
 dict(at=109, type="list", title="SOLO ESTO", size=50, items=["Actualiza tu *navegador*", "Actualiza tu *teléfono*", "Actualiza tus *apps*"], stagger=0.6),
 dict(at=110, type="padlock", text="La grieta está a distancia *galáctica*", r=130, col="teal", crack_at=0.3, size=70),
 dict(at=111, type="headline", icon="robot", text="Lo que cambió es *quién la encontró*", size=110),
 dict(at=112, type="end", text="¿Te da *tranquilidad* o *miedo*?", button="COMENTA", btn_at=0.8),
 dict(at=113, type="end", text="Suscríbete a *Pulso IA*: la IA que importa, con datos y sin humo", button="SUSCRÍBETE"),
 dict(at=114, type="headline", text="Nos vemos en el *próximo*", size=110),
]

SHORTS = [
 dict(name="short1_grieta", title="Una IA encontró una grieta", sents=[0, 1, 3]),
]
