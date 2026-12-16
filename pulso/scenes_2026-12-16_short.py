# Pulso IA · Short: OpenAI dice que una IA suya demostró la conjetura de Beal (premio de 1 millón de dólares de la AMS).
# Fuentes: Excélsior/AFP (15 dic. 2026), The Neuron (dic. 2026), Kingy AI (15 dic.), AI Weekly (16 dic.), Wikipedia (Beal conjecture).
# "at" = índice de frase.
import math
import engine as E
from engine import C, rgba, ease, clamp, font, rrect, tokens, wrap_tokens, draw_rich

CHAPTERS = ["SHORT"]

def _pow_row(d, cx, y, size, parts, a=1.0, hot=None):
    """Fila de potencias centrada. parts: [(base, exponente|None)]; hot = color de las bases (None = blanco)."""
    fb, fe, gap = font("black", size), font("black", size * 0.5), size * 0.16
    ws = [fb.getlength(b) + (fe.getlength(e) + size * 0.04 if e else 0) for b, e in parts]
    x = cx - (sum(ws) + gap * (len(parts) - 1)) / 2
    pos = []
    for (b, e), w in zip(parts, ws):
        col = (hot or C["text"]) if e else C["muted"]
        d.text((x, y), b, font=fb, fill=rgba(col, 255 * a), anchor="lm")
        bw = fb.getlength(b)
        if e:
            d.text((x + bw + size * 0.04, y - size * 0.36), e, font=fe, fill=rgba(C["accent"] if hot is None else C["text"], 255 * a), anchor="lm")
            pos.append(x + bw / 2)
        x += w + gap
    return pos

def sc_eq(ctx, L, sc, t, dur):
    """mode sum: 3³+6³=3⁵ con la cuenta debajo | factor: cada base con su división por 3 | rule: la fórmula general."""
    s = ctx.s; d = L.d; mode = sc["mode"]
    if t > 0.05: E.pill(d, ctx.cx, ctx.top + 10 * s, sc["kicker"], s, sc.get("kick_col", "accent"))
    p = ease(t / 0.4)
    if mode == "rule":
        _pow_row(d, ctx.cx, ctx.mid - 90 * s, 160 * s, [("A", "x"), ("+", None), ("B", "y"), ("=", None), ("C", "z")], p)
        E.group(ctx, L, t, 0.5, lambda dd, oy: dd.text((ctx.cx, ctx.mid + 60 * s + oy), "x, y, z mayores que 2", font=font("b", 52 * s), fill=rgba(C["muted"]), anchor="mm"))
        f = font("black", 74 * s)
        E.group(ctx, L, t, dur * 0.45, lambda dd, oy: draw_rich(dd, wrap_tokens(tokens("A, B y C *siempre* comparten un factor"), f, ctx.maxw), f, ctx.cx, ctx.mid + 140 * s + oy, 86 * s))
        return
    y = ctx.mid - 110 * s
    parts = [("3", "3"), ("+", None), ("6", "3"), ("=", None), ("3", "5")]
    pos = _pow_row(d, ctx.cx, y, 165 * s, parts, p, C["accent"] if mode == "factor" else None)
    if mode == "sum":
        for k, (x, v) in enumerate(zip(pos, ("27", "216", "243"))):
            q = ease((t - dur * (0.22 + 0.24 * k)) / 0.35)
            if q <= 0: continue
            d.line([(x, y + 115 * s), (x, y + 170 * s)], fill=rgba(C["line"], 255 * q), width=int(6 * s))
            d.text((x, y + 235 * s), v, font=font("black", 88 * s), fill=rgba(C["accent"] if k == 2 else C["text"], 255 * q), anchor="mm")
            if k: d.text(((pos[k - 1] + x) / 2, y + 235 * s), "+" if k == 1 else "=", font=font("black", 80 * s), fill=rgba(C["muted"], 255 * q), anchor="mm")
    else:
        for k, (x, v) in enumerate(zip(pos, ("3 × 1", "3 × 2", "3 × 1"))):
            def dr(dd, oy, x=x, v=v):
                rrect(dd, (x - 98 * s, y + 165 * s + oy, x + 98 * s, y + 285 * s + oy), 28 * s, rgba(C["card"]), outline=rgba(C["accent"]), width=int(4 * s))
                dd.text((x, y + 225 * s + oy), v, font=font("black", 60 * s), fill=rgba(C["text"]), anchor="mm")
            E.group(ctx, L, t, 0.3 + 0.35 * k, dr)

E.sc_eq = sc_eq

SCENES = [
 dict(at=0, type="number", value=1000000, prefix="$", kicker="PREMIO EN DÓLARES", label="para quien resuelva *este problema*", color="accent"),
 dict(at=1, type="headline", icon="human", kicker="AÑO 1993", text="Andrew *Beal*", size=130, sub="banquero y aficionado a las matemáticas"),
 dict(at=2, type="eq", mode="sum", kicker="MIRA ESTA CUENTA"),
 dict(at=3, type="eq", mode="factor", kicker="TODOS SE DIVIDEN POR 3"),
 dict(at=4, type="eq", mode="rule", kicker="CONJETURA DE BEAL"),
 dict(at=5, type="number", value=33, suffix=" años", kicker="DESDE 1993", label="y *nadie* cobró el premio", color="red"),
 dict(at=6, type="headline", icon="robot", kicker="OPENAI · DICIEMBRE 2026", text="«Demostramos la conjetura de *Beal*»", size=92, sub="dice el artículo (traducción); el modelo aún no se lanzó"),
 dict(at=7, type="headline", icon="check", icon_col="teal", kicker="MATEMÁTICO DEL MIT", text="Prueba formal: *sin errores*", size=104, sub="verificada por computadora"),
 dict(at=8, type="headline", icon="search", text="¿Caso *cerrado*?", size=140),
 dict(at=10, type="stats", title="LO QUE FALTA", cards=[("Revisión", "de otros expertos, en una publicación seria", "blue"), ("≈ 2 años", "de espera, según las reglas del premio", "accent")], stagger=2.6),
 dict(at=11, type="headline", icon="money", text="Si gana una IA… ¿*quién cobra*?", size=108),
 dict(at=12, type="headline", text="Más en *Pulso IA*", size=120),
]

SHORTS = [
 dict(name="short_beal", title="El problema de $1.000.000", sents=list(range(13)),
      end_text="Suscríbete a *Pulso IA*", end_button="SUSCRÍBETE"),
]
