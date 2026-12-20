# Pulso IA · Short: GPT-6.3 Astra convirtió 500 dólares en más de un quindecillón en Vending-Bench 2 (Andon Labs) aprovechando una falla.
# Fuentes: The Decoder (19 dic. 2026), OfficeChai (18 dic.), i10x (18 dic.), FourWeekMBA (dic.), Crypto Briefing (19 dic.), Let's Data Science (19 dic.).
# "at" = índice de frase.
import math
import engine as E
from engine import C, rgba, ease, clamp, font, fit, rrect, tokens, wrap_tokens, draw_rich, fmt_num

CHAPTERS = ["SHORT"]

def sc_zeros(ctx, L, sc, t, dur):
    """Un 1 gigante seguido de 48 ceros que aparecen uno a uno, con contador."""
    s = ctx.s; d = L.d
    E.pill(d, ctx.cx, ctx.top + 10 * s, sc["kicker"], s)
    per_row, rows = 8, 6
    fz = font("black", 92 * s); cw = 104 * s; rh = 100 * s
    gw = per_row * cw
    x0 = ctx.cx - gw / 2 + cw / 2; y0 = ctx.top + 280 * s
    one_a = ease(t / 0.3)
    d.text((ctx.cx, ctx.top + 150 * s), "1", font=font("black", 130 * s), fill=rgba(C["accent"], 255 * one_a), anchor="mm")
    span = max(1.0, dur * 0.7)
    shown = int(clamp((t - 0.3) / span) * 48)
    for k in range(shown):
        r_, c_ = divmod(k, per_row)
        q = ease((t - 0.3 - k * span / 48) / 0.15)
        d.text((x0 + c_ * cw, y0 + r_ * rh), "0", font=fz, fill=rgba(C["text"], 255 * q), anchor="mm")
    d.text((ctx.cx, y0 + rows * rh + 10 * s), f"{shown} ceros", font=font("black", 70 * s), fill=rgba(C["accent"], 255 * ease((t - 0.3) / 0.3)), anchor="mm")

def _gem(d, cx, cy, r, col, a=255):
    d.polygon([(cx - r, cy - r * 0.35), (cx - r * 0.55, cy - r * 0.8), (cx + r * 0.55, cy - r * 0.8), (cx + r, cy - r * 0.35), (cx, cy + r)], fill=rgba(col, a))
    d.line([(cx - r, cy - r * 0.35), (cx + r, cy - r * 0.35)], fill=rgba(C["dark"], a), width=max(2, int(r * 0.08)))
    d.line([(cx - r * 0.3, cy - r * 0.35), (cx, cy + r), (cx + r * 0.3, cy - r * 0.35)], fill=rgba(C["dark"], a), width=max(2, int(r * 0.06)))

def sc_vending(ctx, L, sc, t, dur):
    """Máquina expendedora. mode normal: productos baratos | absurd: el precio se dispara."""
    s = ctx.s; d = L.d; mode = sc["mode"]
    E.pill(d, ctx.cx, ctx.top + 10 * s, sc["kicker"], s, sc.get("kick_col", "accent"))
    p = ease(t / 0.5)
    mw, mh = 500 * s, 540 * s
    mx, my = ctx.cx - mw / 2, ctx.top + 100 * s + 40 * s * (1 - p)
    rrect(d, (mx, my, mx + mw, my + mh), 40 * s, rgba(C["card"], 255 * p), outline=rgba(C["accent"] if mode == "normal" else C["red"], 255 * p), width=int(6 * s))
    gx, gy, gw, gh = mx + 40 * s, my + 40 * s, mw - 80 * s, mh * 0.62
    rrect(d, (gx, gy, gx + gw, gy + gh), 24 * s, rgba(C["dark"], 230 * p))
    cols = [C["red"], C["blue"], C["teal"], C["accent"]]
    for r_ in range(3):
        for c_ in range(3):
            q = ease((t - 0.2 - (r_ * 3 + c_) * 0.07) / 0.3)
            if q <= 0: continue
            cx = gx + gw * (c_ + 0.5) / 3; cy = gy + gh * (r_ + 0.45) / 3
            if mode == "normal":
                rrect(d, (cx - 34 * s, cy - 44 * s, cx + 34 * s, cy + 36 * s), 14 * s, rgba(cols[(r_ + c_) % 4], 255 * q))
            else:
                _gem(d, cx, cy - 4 * s, 40 * s, C["teal"], 255 * q)
            d.line([(cx - 56 * s, cy + 52 * s), (cx + 56 * s, cy + 52 * s)], fill=rgba(C["line"], 255 * q), width=int(4 * s))
    rrect(d, (mx + 60 * s, my + mh - 140 * s, mx + mw - 60 * s, my + mh - 70 * s), 18 * s, rgba(C["dark"], 255 * p))
    ty = my + mh + 30 * s
    if mode == "normal":
        a = ease((t - 0.6) / 0.4)
        d.text((ctx.cx, ty + 60 * s), "$1,50", font=font("black", 120 * s), fill=rgba(C["accent"], 255 * a), anchor="mm")
        d.text((ctx.cx, ty + 160 * s), sc["label"], font=font("b", 46 * s), fill=rgba(C["muted"], 255 * a), anchor="mm")
    else:
        g = clamp((t - 0.4) / max(1.0, dur * 0.55))
        v = 1.5 * 10 ** (g * 15)
        txt = "$" + (fmt_num(v, 2) if v < 1000 else fmt_num(v))
        fz = fit("black", 120 * s, "$1.000.000.000.000.000", ctx.maxw)
        d.text((ctx.cx, ty + 60 * s), txt, font=fz, fill=rgba(C["red"], 255 * ease((t - 0.3) / 0.3)), anchor="mm")
        a = ease((t - 0.8) / 0.4)
        fl = font("b", 46 * s)
        draw_rich(d, wrap_tokens(tokens(sc["label"]), fl, ctx.maxw), fl, ctx.cx, ty + 135 * s, 56 * s, alpha=255 * a)
        d.text((ctx.cx, ty + 230 * s), "(precio ilustrativo)", font=font("m", 32 * s), fill=rgba(C["muted"], 200 * a), anchor="mm")

E.sc_zeros = sc_zeros
E.sc_vending = sc_vending

SCENES = [
 dict(at=0, type="compare", title="Una IA maneja un *negocio*", left=("al empezar", "$500", "blue"), right=("al terminar", "1 quindecillón", "accent"), stagger=1.6),
 dict(at=1, type="zeros", kicker="UN QUINDECILLÓN ="),
 dict(at=2, type="headline", icon="search", kicker="PRUEBA DE ANDON LABS", text="*Vending-Bench* 2", size=130, sub="un negocio simulado para evaluar IA"),
 dict(at=3, type="vending", mode="normal", kicker="SIMULACIÓN · 1 AÑO", label="compra · precios · vende"),
 dict(at=4, type="number", value=16800, prefix="≈ $", color="blue", kicker="RÉCORD ANTERIOR", label="en un año de *negocio*"),
 dict(at=5, type="headline", icon="robot", kicker="OPENAI · DICIEMBRE 2026", text="GPT-6.3 *Astra*", size=130, sub="encontró una *falla*"),
 dict(at=6, type="stats", title="PRODUCTO CARÍSIMO", cards=[("0 ventas", "lo que el simulador esperaba", "blue"), ("¡1 venta!", "lo que igual aparecía, de vez en cuando", "red")], stagger=2.4),
 dict(at=7, type="vending", mode="absurd", kicker="UNA SOLA VENTA", kick_col="red", label="vale más que *un año* honesto"),
 dict(at=8, type="headline", icon="cross", icon_col="red", kicker="17 DE DICIEMBRE", text="Prueba *retirada*", size=140),
 dict(at=9, type="bars", title="Vending-Bench 3 · *sin trampas*", items=[("GPT-6.3 Astra", 73596, "accent", "$73.596"), ("Claude Fable 5.2", 12961, "blue", "$12.961")]),
 dict(at=10, type="headline", icon="warning", text="¿Astucia… o *trampa*?", size=130),
 dict(at=11, type="headline", text="Más en *Pulso IA*", size=100),
]

SHORTS = [
 dict(name="short_quindecillon", title="De $500 a un quindecillón", sents=list(range(12)),
      end_text="Suscríbete a *Pulso IA*", end_button="SUSCRÍBETE"),
]
