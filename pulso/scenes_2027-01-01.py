# Pulso IA · Historia real: Zillow Offers, el algoritmo que compraba casas (1 ene. 2027). "at" = índice de frase.
# Fuentes: GeekWire (2 y 3 nov. 2021; 30 ene. 2019), Fortune (2 nov. 2021), CNN vía KRDO (9 nov. 2021),
# Bloomberg Businessweek (nov. 2021), Slate (3 nov. 2021), Inc. (23 nov. 2021), The Real Deal e Inverse (feb. 2022, citando al WSJ),
# VentureBeat (30 ene. 2019), IEEE Spectrum (ene. 2019).
import math
import engine as E
from engine import C, rgba, ease, clamp, font, fit, tokens, wrap_tokens, draw_rich, rrect, icon

CHAPTERS = ["INTRO", "LA CALCULADORA DE CASAS", "LA GRAN APUESTA", "LA FIEBRE DE 2021", "EL DERRUMBE", "POR QUÉ FALLÓ", "LECCIONES"]

def caption(ctx, L, sc, t, size=60, key="text"):
    if not sc.get(key): return ctx.bot
    s = ctx.s; f = font("black", sc.get("size", size) * s); ln = wrap_tokens(tokens(sc[key]), f, ctx.maxw)
    h = len(ln) * f.size * 1.15; y = ctx.bot - h
    draw_rich(L.d, ln, f, ctx.cx, y, f.size * 1.15, alpha=255 * ease((t - sc.get("text_at", 0.3)) / 0.5))
    return y

def top_title(ctx, L, sc, t):
    if not sc.get("top"): return ctx.top
    s = ctx.s; f = font("xb", 56 * s); ln = wrap_tokens(tokens(sc["top"]), f, ctx.maxw)
    draw_rich(L.d, ln, f, ctx.cx, ctx.top, 66 * s, alpha=255 * ease(t / 0.4))
    return ctx.top + len(ln) * 66 * s + 30 * s

def stamp(L, cx, cy, txt, q, s, col="red", rot=-8, size=64):
    if q <= 0: return
    f = font("black", size * s); w = f.getlength(txt) + 64 * s; h = size * 1.7 * s; sc_ = 1.6 - 0.6 * q
    tmp = E.Image.new("RGBA", (int(w + 20), int(h + 20)), (0, 0, 0, 0)); td = E.ImageDraw.Draw(tmp)
    rrect(td, (10, 10, 10 + w, 10 + h), 24, rgba(C[col]), outline=rgba(C["text"]), width=int(5 * s))
    td.text((10 + w / 2, 10 + h / 2), txt, font=f, fill=rgba(C["text"] if col != "accent" else C["dark"]), anchor="mm")
    tmp = tmp.rotate(rot, E.Image.BICUBIC, expand=True)
    tmp = tmp.resize((max(1, int(tmp.width * sc_)), max(1, int(tmp.height * sc_))), E.Image.BICUBIC)
    L.im.alpha_composite(E.apply_alpha(tmp, q), (int(cx - tmp.width / 2), int(cy - tmp.height / 2)))

# ---------- casa ----------
WIN = (255, 228, 160)
def house(d, cx, by, w, col="blue", a=255, roof="accent", light=True, simple=False):
    """Casa genérica; by = línea de base, w = ancho."""
    h = w * 0.62; x0 = cx - w / 2; y0 = by - h
    if not simple:
        d.rectangle([x0 + w * 0.68, y0 - w * 0.34, x0 + w * 0.8, y0 - w * 0.05], fill=rgba(C["card2"], a))
    d.polygon([(x0 - w * 0.09, y0 + 2), (cx, y0 - w * 0.42), (x0 + w * 1.09, y0 + 2)], fill=rgba(C[roof], a))
    d.rectangle([x0, y0, x0 + w, by], fill=rgba(C[col], a))
    if simple: return
    dw = w * 0.2
    d.rounded_rectangle([int(cx - dw / 2), int(by - h * 0.58), int(cx + dw / 2), int(by)], radius=max(1, int(w * 0.03)), fill=rgba(C["dark"], a))
    wc = WIN if light else C["card2"]
    for wx in (x0 + w * 0.1, x0 + w * 0.68):
        d.rectangle([wx, y0 + h * 0.22, wx + w * 0.22, y0 + h * 0.52], fill=rgba(wc, a))
        d.line([(wx + w * 0.11, y0 + h * 0.22), (wx + w * 0.11, y0 + h * 0.52)], fill=rgba(C[col], a), width=max(1, int(w * 0.015)))

def price_card(d, x, y, w, label, value, col, q, s, sub=None):
    if q <= 0: return
    h = (230 if sub else 190) * s; y = y + (1 - q) * 30 * s
    rrect(d, (x, y, x + w, y + h), 30 * s, rgba(C["card"], 255 * q), outline=rgba(C[col], 255 * q), width=int(4 * s))
    d.text((x + w / 2, y + 44 * s), label, font=fit("b", 32 * s, label, w - 40 * s), fill=rgba(C["muted"], 255 * q), anchor="mm")
    d.text((x + w / 2, y + 115 * s), value, font=fit("black", 86 * s, value, w - 50 * s), fill=rgba(C[col], 255 * q), anchor="mm")
    if sub:
        d.text((x + w / 2, y + 185 * s), sub, font=fit("sb", 36 * s, sub, w - 40 * s), fill=rgba(C["text"], 230 * q), anchor="mm")

def sc_house(ctx, L, sc, t, dur):
    """Casa con tarjeta de precio. price=(label, valor, color, sub, at); stamp=(txt, at, col); sign=(txt, at)."""
    s = ctx.s; d = L.d; y0 = top_title(ctx, L, sc, t); yb = caption(ctx, L, sc, t) - 60 * s
    q = ease(t / 0.5); sz = sc.get("scale", 1.0)
    side = sc.get("price") is not None
    hx = ctx.cx - (ctx.maxw * 0.2 if side else 0); w = min(460 * s * sz, (yb - y0) * 0.95)
    house(d, hx, yb + (1 - q) * 40 * s, w, sc.get("col", "blue"), 255 * q, light=sc.get("light", True))
    d.rectangle([hx - w * 0.8, yb, hx + w * 0.8, yb + 6 * s], fill=rgba(C["line"], 255 * q))
    if sc.get("sign"):
        txt, at = sc["sign"]; qq = ease((t - at) / 0.4)
        if qq > 0:
            px = hx - w * 0.75; d.rectangle([px - 5 * s, yb - 230 * s, px + 5 * s, yb], fill=rgba(C["muted"], 255 * qq))
            fw = font("black", 34 * s); bw = fw.getlength(txt) + 40 * s
            rrect(d, (px - bw / 2, yb - 280 * s, px + bw / 2, yb - 200 * s), 12 * s, rgba(C["red"], 255 * qq))
            d.text((px, yb - 240 * s), txt, font=fw, fill=rgba(C["text"], 255 * qq), anchor="mm")
    if side:
        lab, val, col, sub, at = sc["price"]
        cw = ctx.maxw * 0.36; px = ctx.cx + ctx.maxw * 0.08
        price_card(d, px, (y0 + yb) / 2 - 120 * s, cw, lab, val, col, ease((t - at) / 0.45), s, sub)
    if sc.get("stamp"):
        txt, at, col = sc["stamp"]; stamp(L, hx + w * 0.15, yb - w * 0.45, txt, ease((t - at) / 0.35), s, col)

def sc_houses(ctx, L, sc, t, dur):
    """Grilla de casitas. n celdas; fill=(desde, hasta) celdas encendidas en fill_time; mark=(fracción, at): en rojo;
    counter=(v0, v1, sufijo): número grande arriba; legend: texto chico."""
    s = ctx.s; d = L.d; y0 = top_title(ctx, L, sc, t); yb = caption(ctx, L, sc, t) - 40 * s
    if sc.get("counter"):
        v0, v1, suf = sc["counter"]; p = ease((t - 0.2) / sc.get("fill_time", 2.0))
        txt = E.fmt_num(v0 + (v1 - v0) * p) + suf
        d.text((ctx.cx, y0 + 60 * s), txt, font=fit("black", 120 * s, E.fmt_num(v1) + suf, ctx.maxw), fill=rgba(C[sc.get("ccol", "accent")], 255 * ease(t / 0.3)), anchor="mm")
        y0 += 150 * s
    if sc.get("legend"):
        d.text((ctx.cx, yb - 10 * s), sc["legend"], font=font("sb", 34 * s), fill=rgba(C["muted"], 255 * ease((t - 0.4) / 0.4)), anchor="md")
        yb -= 60 * s
    n = sc.get("n", 100); cols = sc.get("cols", 20); rows = math.ceil(n / cols)
    cell = min(ctx.maxw / cols, (yb - y0) / rows / 0.95); gw = cols * cell
    x0 = ctx.cx - gw / 2; gy = y0 + ((yb - y0) - rows * cell * 0.95) / 2
    f0, f1 = sc.get("fill", (0, n)); ft = sc.get("fill_time", 2.0)
    lit = f0 + (f1 - f0) * ease((t - 0.2) / ft)
    mark = sc.get("mark"); nm = 0
    if mark:
        nm = int(round(n * mark[0] * ease((t - mark[1]) / 1.0)))
    order = [(i * 37) % n for i in range(n)]  # orden "salteado" para el rojo
    red = set(order[:nm])
    for i in range(n):
        r_, c_ = divmod(i, cols)
        on = i < lit
        cx = x0 + c_ * cell + cell / 2; by = gy + r_ * cell * 0.95 + cell * 0.82
        if on:
            pp = clamp(lit - i)
            col = "red" if i in red else sc.get("color", "blue")
            house(d, cx, by, cell * 0.62, col, 255 * pp, roof="accent" if i not in red else "red", simple=True)
        elif sc.get("ghost", True):
            house(d, cx, by, cell * 0.62, "card", 120, roof="card", simple=True)

V_NOW = 0.25 + 0.38 + 0.03 * math.sin(17) + 0.02 * math.sin(41)
def sc_forecast(ctx, L, sc, t, dur):
    """Precio: línea del pasado hasta HOY y cono de incertidumbre hacia el futuro (spread=0: sin cono). real=at: el precio real se sale del cono."""
    s = ctx.s; d = L.d; y0 = top_title(ctx, L, sc, t); yb = caption(ctx, L, sc, t) - 70 * s
    x0, x1 = ctx.cx - ctx.maxw / 2 + 40 * s, ctx.cx + ctx.maxw / 2 - 40 * s
    xn = x0 + (x1 - x0) * sc.get("now", 0.58)
    q = ease(t / 0.4)
    d.line([(x0, yb), (x1, yb)], fill=rgba(C["line"], 255 * q), width=int(3 * s))
    def py(v): return yb - 30 * s - (yb - y0 - 60 * s) * v
    pts = []
    N = 40
    for k in range(N + 1):
        u = k / N; v = 0.25 + 0.38 * u + 0.03 * math.sin(u * 17) + 0.02 * math.sin(u * 41)
        pts.append((x0 + (xn - x0) * u, py(v)))
    p = ease((t - 0.2) / 1.2); m = max(2, int(len(pts) * p))
    d.line(pts[:m], fill=rgba(C["teal"], 255), width=int(7 * s), joint="curve")
    d.text((x0, y0 + 10 * s), sc.get("ylab", "PRECIO DE LA CASA"), font=font("b", 30 * s), fill=rgba(C["muted"], 255 * q), anchor="la")
    if p < 1: return
    vx, vy = pts[-1]
    d.ellipse([vx - 14 * s, vy - 14 * s, vx + 14 * s, vy + 14 * s], fill=rgba(C["teal"]))
    d.line([(xn, y0 + 10 * s), (xn, yb)], fill=rgba(C["muted"], 160), width=int(3 * s))
    d.text((xn, yb + 20 * s), "HOY", font=font("black", 40 * s), fill=rgba(C["teal"]), anchor="ma")
    if sc.get("spread", 0.28) <= 0:
        qq = ease((t - 1.4) / 0.4)
        if qq > 0:
            f = font("black", 56 * s); txt = "✓ ERROR ≈ 2 %"
            rrect(d, (vx - 200 * s, vy - 140 * s, vx + 200 * s, vy - 50 * s), 24 * s, rgba(C["teal"], 255 * qq))
            d.text((vx, vy - 95 * s), "ERROR ≈ 2 %", font=f, fill=rgba(C["dark"], 255 * qq), anchor="mm")
        return
    cq = ease((t - 1.4) / 1.0)
    if cq > 0:
        xe = xn + (x1 - xn) * cq; spread = sc.get("spread", 0.28) * cq
        up = py(V_NOW + 0.12 * cq + spread); dn = py(V_NOW + 0.12 * cq - spread)
        d.polygon([(xn, vy), (xe, up), (xe, dn)], fill=rgba(C["accent"], 60))
        d.line([(xn, vy), (xe, py(V_NOW + 0.12 * cq))], fill=rgba(C["accent"], 255), width=int(5 * s))
        d.line([(xn, vy), (xe, up)], fill=rgba(C["accent"], 140), width=int(2 * s))
        d.line([(xn, vy), (xe, dn)], fill=rgba(C["accent"], 140), width=int(2 * s))
        if cq >= 1:
            d.text((x1, yb + 20 * s), sc.get("future", "+3 A 6 MESES"), font=font("black", 40 * s), fill=rgba(C["accent"]), anchor="ra")
            d.text(((xn + x1) / 2, y0 + 10 * s), "¿?", font=font("black", 90 * s), fill=rgba(C["accent"], 200 * ease((t - 2.4) / 0.5)), anchor="ma")
    if sc.get("real") is not None:
        rq = ease((t - 1.4 - sc["real"]) / 1.2)
        if rq > 0:
            rp = [(xn + (x1 - xn) * u * rq, py(V_NOW + 0.06 * math.sin(u * 3) * rq - 0.34 * (u * rq) ** 1.6)) for u in [k / 20 for k in range(21)]]
            d.line(rp, fill=rgba(C["red"]), width=int(7 * s), joint="curve")
            if rq >= 1:
                ex, ey = rp[-1]; d.text((ex - 10 * s, ey - 24 * s), "REAL", font=font("black", 40 * s), fill=rgba(C["red"]), anchor="rb")

OFFERS = [6, -5, 3, -4, 4, -4]   # error de la oferta (%); promedio 0
def sc_offers(ctx, L, sc, t, dur):
    """Maldición del ganador. stage 1: ofertas con error ±; 2: los vendedores aceptan/rechazan; 3: promedio de las compradas."""
    s = ctx.s; d = L.d; y0 = top_title(ctx, L, sc, t); yb = caption(ctx, L, sc, t) - 40 * s
    st = sc.get("stage", 1); n = len(OFFERS)
    cw = ctx.maxw / n; hw = min(cw * 0.55, 200 * s)
    base = y0 + (yb - y0) * (0.62 if st < 3 else 0.5)
    for i, e in enumerate(OFFERS):
        cx = ctx.cx - ctx.maxw / 2 + cw * (i + 0.5)
        qi = ease((t - (0.15 * i if st == 1 else 0)) / 0.45)
        if qi <= 0: continue
        acc = e > 0
        fade = 1.0
        if st >= 2 and not acc:
            fade = 1 - 0.7 * ease((t - (0.4 + 0.25 * i if st == 2 else -1)) / 0.5)
        house(d, cx, base, hw, "blue" if not (st >= 2 and acc) else "red", 255 * qi * fade, light=True)
        txt = f"{'+' if e > 0 else '−'}{abs(e)} %"
        col = "accent" if e > 0 else "muted"
        rrect(d, (cx - cw * 0.42, base + 24 * s, cx + cw * 0.42, base + 104 * s), 20 * s, rgba(C["card"], 255 * qi * fade), outline=rgba(C[col], 255 * qi * fade), width=int(3 * s))
        d.text((cx, base + 64 * s), txt, font=font("black", 48 * s), fill=rgba(C[col], 255 * qi * fade), anchor="mm")
        if st >= 2:
            sq = ease((t - (0.4 + 0.25 * i if st == 2 else -1)) / 0.35)
            if sq > 0:
                stamp(L, cx, base - hw * 1.04 - 48 * s, "SÍ" if acc else "NO", sq, s, "red" if acc else "card2", rot=-10, size=52)
    d.text((ctx.cx, y0 + 6 * s), sc.get("head", "ERROR DE CADA OFERTA vs. VALOR REAL"), font=font("b", 34 * s), fill=rgba(C["muted"], 255 * ease(t / 0.4)), anchor="ma")
    if st >= 3:
        pos = [e for e in OFFERS if e > 0]; avg = sum(pos) / len(pos)
        for k, (lab, val, col) in enumerate((("promedio de todas las ofertas", "0 %", "teal"), ("promedio de las casas compradas", f"+{avg:.0f} %", "red"))):
            qq = ease((t - 0.3 - k * 1.2) / 0.45)
            if qq <= 0: continue
            bw = ctx.maxw * 0.42; bx = ctx.cx - ctx.maxw / 2 + k * (ctx.maxw - bw); by = base + 140 * s
            rrect(d, (bx, by, bx + bw, by + 150 * s), 26 * s, rgba(C["card"], 255 * qq), outline=rgba(C[col], 255 * qq), width=int(4 * s))
            d.text((bx + bw / 2, by + 62 * s), val, font=font("black", 70 * s), fill=rgba(C[col], 255 * qq), anchor="mm")
            d.text((bx + bw / 2, by + 122 * s), lab, font=fit("sb", 32 * s, lab, bw - 30 * s), fill=rgba(C["muted"], 255 * qq), anchor="mm")

def sc_stock(ctx, L, sc, t, dur):
    """Línea que sube; tag=(texto, índice, color) al llegar a ese punto."""
    s = ctx.s; d = L.d; y0 = top_title(ctx, L, sc, t); yb = caption(ctx, L, sc, t) - 70 * s
    x0, x1 = ctx.cx - ctx.maxw / 2 + 40 * s, ctx.cx + ctx.maxw / 2 - 40 * s
    vals = sc.get("vals", [0.1, 0.2, 0.4, 0.6, 0.8])
    d.line([(x0, yb), (x1, yb)], fill=rgba(C["line"], 255 * ease(t / 0.3)), width=int(3 * s))
    pts = [(x0 + (x1 - x0) * k / (len(vals) - 1), yb - 20 * s - (yb - y0 - 150 * s) * v) for k, v in enumerate(vals)]
    dr = sc.get("draw", 1.6)
    p = ease((t - 0.2) / dr) * (len(pts) - 1)
    for k in range(int(p) + 1):
        if k + 1 >= len(pts): break
        fr = clamp(p - k); a, b = pts[k], pts[k + 1]
        e = (a[0] + (b[0] - a[0]) * fr, a[1] + (b[1] - a[1]) * fr)
        d.line([a, e], fill=rgba(C["teal"]), width=int(8 * s))
    for k, lab in sc.get("labels", []):
        if p >= k - 0.001:
            x, y = pts[k]; d.text((x, yb + 20 * s), lab, font=font("b", 32 * s), fill=rgba(C["muted"]), anchor="ma")
    if sc.get("tag") and p >= len(pts) - 1.001:
        txt, k, col = sc["tag"]; x, y = pts[k]; qq = ease((t - 0.2 - dr) / 0.4)
        f = font("black", 64 * s); w = f.getlength(txt) + 50 * s
        bx = min(max(x - w / 2, x0), x1 - w)
        rrect(d, (bx, y - 130 * s, bx + w, y - 40 * s), 24 * s, rgba(C[col], 255 * qq))
        d.text((bx + w / 2, y - 85 * s), txt, font=f, fill=rgba(C["dark"], 255 * qq), anchor="mm")

for _n in ("house", "houses", "forecast", "offers", "stock"): setattr(E, "sc_" + _n, globals()["sc_" + _n])

SCENES = [
 # ---------- GANCHO ----------
 dict(at=0, type="houses", n=60, cols=15, fill=(0, 60), fill_time=4.0, top="Verano de *2021*", text="*Más de 100* casas por día", size=64),
 dict(at=1, type="house", price=("PRECIO", "$ ???", "muted", None, 0.6), text="¿Quién ponía el *precio*?", size=64),
 dict(at=2, type="headline", icon="code", text="Un *algoritmo*", size=190),
 dict(at=3, type="number", value=9680, color="accent", label="casas compradas en *solo tres meses*", size=280),
 dict(at=4, type="stats", title="POCAS SEMANAS DESPUÉS", cards=[("Cierre", "del negocio de comprar casas", "red"), ("1 de cada 4", "empleados, despedidos", "red")], stagger=1.4),
 dict(at=5, type="number", value=881, prefix="−$", suffix=" M", color="red", label="perdidos en *2021* en ese negocio", size=300),
 dict(at=6, type="house", stamp=("PAGÓ DE MÁS", 0.9, "red"), text="¿Cómo los que mejor conocían los precios *pagaron de más*?", size=56),
 dict(at=7, type="headline", kicker="UNA HISTORIA REAL", text="*Zillow*", size=240),
 dict(at=8, type="compare", left=("la explicación fácil", "Algoritmo malo", "muted"), right=("la verdadera", "Otra cosa", "accent"), stagger=1.4),
 # ---------- LA CALCULADORA ----------
 dict(at=9, type="chapter", num="1", title="La calculadora *de casas*"),
 dict(at=9.5, type="headline", kicker="SEATTLE, ESTADOS UNIDOS", text="Zillow lanza su web en *2006*", size=120),
 dict(at=10, type="chat", title="zillow.com (ejemplo)", msgs=[("user", "Calle Ejemplo 123, Phoenix"), ("bot", "Esta casa vale *$312.000*")], stagger=1.5),
 dict(at=11, type="house", price=("ESTIMACIÓN", "$312.000", "accent", "no está en venta", 0.3), text="Aunque no esté *en venta*", size=60),
 dict(at=12, type="house", col="teal", price=("LA CASA DE TU VECINO", "$287.000", "accent", None, 0.3), text="Aunque sea la de tu *vecino*", size=60),
 dict(at=13, type="headline", kicker="ZILLOW + ESTIMATE (ESTIMACIÓN)", text="*Zestimate*", size=220),
 dict(at=14, type="list", title="LO QUE MIRA EL MODELO", items=["Ventas *recientes* de la zona", "El *tamaño*", "Las *habitaciones*", "Y *muchos datos* más"], stagger=0.9, size=56),
 dict(at=15, type="number", value=14, suffix=" %", color="red", kicker="AL PRINCIPIO", label="de error típico, *hasta*", size=300),
 dict(at=16, type="house", price=("CASA DE", "$300.000", "muted", "error: más de $40.000", 0.3), text="Equivocarse en *más de 40.000 dólares*", size=58),
 dict(at=17, type="headline", icon="check", icon_col="teal", text="Año tras año, *mejoró*", size=140),
 dict(at=18, type="stats", title="COMIENZOS DE 2019", cards=[("110 M", "viviendas estimadas", "blue"), ("4,5 %", "de error a nivel nacional", "teal")], stagger=1.6),
 dict(at=19, type="headline", text="Y Zillow quería *más*", size=150),
 dict(at=20, type="headline", kicker="2017", text="El *Zillow Prize*", size=180),
 dict(at=21, type="number", value=1, prefix="$", suffix=" millón", color="accent", label="para quien superara a *su propio algoritmo*", size=240),
 dict(at=22, type="stats", title="EL CONCURSO", cards=[("+3.800", "equipos", "blue"), ("91", "países", "teal")], stagger=1.4),
 dict(at=23, type="headline", kicker="ENERO DE 2019 · GANADOR", text="Equipo *ChaNJestimate*", size=130, sub="Estados Unidos · Marruecos · Canadá"),
 dict(at=24, type="number", value=13, prefix="≈", suffix=" %", color="teal", label="mejor que el modelo *de Zillow*", size=300),
 dict(at=25, type="headline", icon="robot", text="Una de las mejores máquinas para *adivinar precios*", size=110),
 dict(at=26, type="headline", icon="warning", text="Una pregunta *peligrosa*", size=150),
 dict(at=27, type="compare", left=("hasta ahora", "Adivinar", "muted"), right=("¿y si…?", "Comprar", "accent"), stagger=1.2),
 # ---------- LA GRAN APUESTA ----------
 dict(at=28, type="chapter", num="2", title="La gran *apuesta*"),
 dict(at=28.5, type="house", sign=("SE VENDE", 0.4), text="Quieres vender *tu casa*", size=64),
 dict(at=29, type="chat", title="Vender en pocos días (ejemplo)", msgs=[("user", "Quiero vender mi casa"), ("bot", "Cuéntanos: dirección, tamaño, fotos…"), ("bot", "Te ofrecemos *$305.000* en efectivo")], stagger=1.6),
 dict(at=30, type="list", title="EL NEGOCIO", items=["La empresa te *compra* la casa", "La *arregla*", "La *vuelve a vender*"], stagger=1.0, size=60),
 dict(at=31, type="headline", kicker="EN ESTADOS UNIDOS", text="*iBuying*", size=230),
 dict(at=32, type="headline", kicker="ABRIL DE 2018", text="Nace *Zillow Offers*", size=150),
 dict(at=33, type="timeline", title="DÓNDE COMPRABA", points=[("2018", "Phoenix y Las Vegas"), ("Después", "Más de 20 ciudades")], active=1),
 dict(at=34, type="stats", title="NO ESTABA SOLA", cards=[("Opendoor", "ya compraba casas", "blue"), ("Offerpad", "ya compraba casas", "teal")], stagger=1.2),
 dict(at=35, type="stats", title="LA META", cards=[("5.000", "casas vendidas por mes", "accent"), ("$20.000 M", "de ingresos al año para 2024", "accent")], stagger=1.6),
 dict(at=36, type="headline", icon="code", text="El mismo tipo de modelo que el *Zestimate*", size=110),
 dict(at=37, type="house", price=("OPINIÓN", "≈ $300.000", "muted", "«vale más o menos esto»", 0.3), text="Decir cuánto *vale*…", size=64),
 dict(at=38, type="house", price=("TU DINERO", "$300.000", "accent", "«te la compro»", 0.3), stamp=("COMPRADA", 1.3, "accent"), text="…o *pagarlo* de tu bolsillo", size=64),
 dict(at=39, type="headline", text="Piensa en el *margen*", size=160),
 dict(at=40, type="compare", left=("margen por casa (ejemplo)", "Pocos %", "teal"), right=("error en el precio", "2–3 %", "red"), stagger=1.8),
 dict(at=41, type="headline", icon="warning", icon_col="red", text="Casi acertar *no alcanza*", size=150),
 # ---------- LA FIEBRE ----------
 dict(at=42, type="chapter", num="3", title="La fiebre *de 2021*"),
 dict(at=42.5, type="headline", text="Llega la *pandemia*", size=170),
 dict(at=43, type="stock", vals=[0.15, 0.2, 0.3, 0.42, 0.55, 0.68, 0.8], tag=("EN ALZA", 6, "accent"), labels=[(0, "2020"), (6, "2021")], top="Precio de la vivienda en EE. UU. (ilustrativo)", text="El mercado *se dispara*", size=64),
 dict(at=44, type="number", value=17, prefix="+", suffix=" %", color="accent", label="subieron los precios en promedio (*fines de 2020 a fines de 2021*)", size=300),
 dict(at=45, type="stock", vals=[0.08, 0.1, 0.18, 0.3, 0.42, 0.55, 0.75, 0.95], tag=("+650 %", 7, "teal"), labels=[(0, "Mar. 2020"), (7, "Feb. 2021")], top="La acción de *Zillow*"),
 dict(at=46, type="headline", icon="bolt", text="Zillow *acelera*", size=170),
 dict(at=47, type="stats", title="PRIMEROS 9 MESES DE 2021", cards=[("+2.500", "personas contratadas", "blue"), ("+45 %", "de personal", "teal")], stagger=1.5),
 dict(at=48, type="houses", n=60, cols=15, fill=(10, 60), fill_time=3.0, text="Más y más *casas*", size=64),
 dict(at=49, type="number", value=9680, color="accent", kicker="3.er TRIMESTRE DE 2021", label="casas compradas", size=280),
 dict(at=50, type="headline", text="Más del *doble* que el trimestre anterior", size=120),
 dict(at=51, type="bars", title="3.er trimestre de 2021", items=[("Compradas", 9680, "accent", "9.680"), ("Vendidas", 3032, "red", "3.032")]),
 dict(at=52, type="headline", text="Las casas se *acumulaban*", size=140),
 dict(at=53, type="houses", n=100, cols=25, fill=(31, 98), fill_time=3.5, counter=(3142, 9790, " casas"), legend="en inventario · cada casita = 100 casas", color="blue"),
 dict(at=54, type="list", title="EL MUNDO REAL", items=["Faltaban *obreros*", "Faltaban *materiales*", "Todo se *demoraba*"], stagger=0.8, size=60),
 dict(at=55, type="compare", title="Tiempo típico para revender una casa (según *Bloomberg*)", left=("marzo de 2021", "≈50 días", "teal"), right=("octubre de 2021", "84 días", "red"), stagger=1.8),
 dict(at=56, type="headline", text="¿Por qué *importa*?", size=170),
 dict(at=57, type="forecast", spread=0.0, text="No bastaba con el precio de *hoy*", size=60),
 dict(at=58, type="forecast", text="Había que adivinar el precio *meses después*", size=58),
 dict(at=59, type="quote", text="El desafío era pronosticar el precio de las casas a *tres o seis meses*.", author="Vocero de Zillow, a CNN (resumido)", size=76),
 # ---------- EL DERRUMBE ----------
 dict(at=60, type="chapter", num="4", title="El *derrumbe*"),
 dict(at=60.5, type="headline", kicker="MEDIADOS DE OCTUBRE DE 2021", icon="cross", icon_col="red", text="No más *ofertas nuevas*", size=130, sub="hasta fin de año"),
 dict(at=61, type="list", title="LA EXPLICACIÓN OFICIAL", items=["Falta de *obreros*", "Falta de *materiales*"], stagger=0.9, size=62),
 dict(at=62, type="number", value=9, prefix="−", suffix=" %", color="red", label="la acción, al día siguiente del *reporte de Bloomberg* (más de)", size=300),
 dict(at=63, type="houses", n=30, cols=10, fill=(0, 30), fill_time=0.8, mark=(0.66, 1.2), top="Análisis de *KeyBanc* · ≈650 casas", text="*2 de cada 3*, publicadas por debajo de lo que pagó", size=54),
 dict(at=64, type="number", value=4.5, dec=1, prefix="−", suffix=" %", color="red", label="por debajo, *en promedio*", size=300),
 dict(at=65, type="headline", kicker="2 DE NOVIEMBRE DE 2021", text="El *golpe*", size=220),
 dict(at=66, type="house", col="card2", light=False, stamp=("CERRADO", 0.5, "red"), text="Zillow Offers cierra *para siempre*", size=64),
 dict(at=67, type="number", value=2000, prefix="≈", color="red", label="despidos: *1 de cada 4* en la empresa", size=280),
 dict(at=68, type="stats", title="SOLO EL 3.er TRIMESTRE", cards=[("−$380 M", "pérdida de la división de casas", "red"), ("−$304 M", "rebaja en el valor de sus casas", "red")], stagger=1.8),
 dict(at=69, type="headline", icon="human", icon_col="blue", kicker="DIRECTOR GENERAL", text="Rich Barton", size=150),
 dict(at=70, type="quote", text="La imprevisibilidad al pronosticar el precio de las casas supera por mucho *lo que anticipamos*.", author="Rich Barton, 2 de noviembre de 2021 (traducido)", size=70),
 dict(at=71, type="quote", text="Hoy es un día *difícil* en Zillow.", author="Rich Barton, en redes (traducido)", size=90),
 dict(at=72, type="number", value=18, prefix="−", suffix=" %", color="red", label="la acción al día siguiente (*más de*)", size=300),
 dict(at=73, type="number", value=10, prefix="×", color="accent", label="más grande tenía que ser el negocio *para funcionar*", size=300),
 dict(at=74, type="compare", left=("un error a escala chica", "Mal trimestre", "muted"), right=("un error a esa escala", "Riesgo total", "red"), stagger=1.8),
 dict(at=75, type="number", value=881, prefix="−$", suffix=" M", color="red", kicker="2021 · SEGÚN THE WALL STREET JOURNAL", label="perdió el negocio de *comprar casas*", size=300),
 dict(at=76, type="house", price=("POR CASA VENDIDA", "−$25.000", "red", "en promedio, sin intereses", 0.3), text="Por *cada* casa", size=64),
 # ---------- POR QUÉ FALLÓ ----------
 dict(at=77, type="chapter", num="5", title="¿Por qué *falló*?"),
 dict(at=78, type="headline", icon="robot", text="«El algoritmo *era malo*»", size=130),
 dict(at=79, type="headline", icon="cross", icon_col="red", text="No es *tan así*", size=170),
 dict(at=80, type="headline", icon="check", icon_col="teal", text="El Zestimate era *muy bueno* en lo suyo", size=116),
 dict(at=81, type="number", value=1.9, dec=1, suffix=" %", color="teal", kicker="2021 · SEGÚN ZILLOW", label="de error medio en casas *a la venta*", size=300),
 dict(at=82, type="headline", text="Comprar exige *otra cosa*", size=150),
 dict(at=83, type="headline", icon="warning", text="*4* trampas", size=220),
 dict(at=84, type="headline", kicker="TRAMPA 1", text="El presente no es *el futuro*", size=140),
 dict(at=85, type="forecast", spread=0.0, text="El precio de hoy: *bastante bien*", size=60),
 dict(at=86, type="forecast", real=0.6, text="En *cuatro meses*: otro juego", size=60),
 dict(at=87, type="headline", text="El pasado no trae el futuro *adentro*", size=120),
 dict(at=88, type="headline", kicker="TRAMPA 2", text="¿Quién *acepta* tu oferta?", size=140),
 dict(at=89, type="offers", stage=1, text="Se equivoca para arriba y para abajo… en promedio, *acierta*", size=54),
 dict(at=90, type="headline", text="Suena bien, *¿no?*", size=170),
 dict(at=91, type="offers", stage=1, head="AHORA MIRA A LOS VENDEDORES", text="Piensa en los *vendedores*", size=60),
 dict(at=92, type="offers", stage=2, text="Oferta baja: *NO*, vende por otro lado", size=58),
 dict(at=93, type="offers", stage=2, text="Oferta alta: *SÍ*, encantado", size=60),
 dict(at=94, type="offers", stage=3, text="Compra justo las casas *sobrevaloradas*", size=58),
 dict(at=95, type="headline", kicker="LOS ECONOMISTAS LO LLAMAN", text="La maldición *del ganador*", size=130),
 dict(at=96, type="headline", icon="money", text="Si ganas, quizá fuiste el que más *sobrestimó*", size=110),
 dict(at=97, type="headline", kicker="TRAMPA 3", text="La velocidad *multiplica*", size=140),
 dict(at=98, type="house", stamp=("1 ERROR", 0.6, "red"), text="Un tasador se equivoca: pierde en *una* casa", size=58),
 dict(at=99, type="houses", n=100, cols=25, fill=(0, 100), fill_time=3.0, mark=(1.0, 0.5), text="Un sistema repite el sesgo *100 veces por día*", size=58),
 dict(at=100, type="houses", n=100, cols=25, fill=(100, 100), mark=(1.0, -2.0), counter=(100, 9000, " casas"), ccol="red", fill_time=2.0, text="Y de pronto, *miles*", size=64),
 dict(at=101, type="headline", kicker="TRAMPA 4", text="La presión por *crecer*", size=140),
 dict(at=102, type="number", value=5000, color="accent", label="casas por mes: *la meta*", size=280),
 dict(at=103, type="headline", icon="money", text="Lo más fácil: ofrecer *un poco más*", size=120, sub="algo que señalaron varios analistas"),
 dict(at=104, type="headline", icon="warning", text="Ojo con el *titular opuesto*", size=130),
 dict(at=105, type="stats", title="CUANDO ZILLOW CERRÓ", cards=[("Opendoor", "seguía abierta y haciendo negocios", "blue"), ("Redfin", "seguía apostando al modelo", "teal")], stagger=1.5),
 # ---------- LECCIONES ----------
 dict(at=106, type="chapter", num="6", title="¿Qué nos deja *Zillow*?"),
 dict(at=107, type="headline", icon="money", text="IA que decide con *dinero de verdad*", size=120),
 dict(at=108, type="compare", left=("no es lo mismo", "Buen modelo", "teal"), right=("que un", "Buen negocio", "accent"), stagger=1.6),
 dict(at=109, type="headline", text="El error *promedio* no alcanza", size=130),
 dict(at=110, type="headline", icon="money", text="Importa cuánto *cuesta* cada error", size=120),
 dict(at=111, type="headline", kicker="LECCIÓN 2", text="¿Quién elige *tus errores*?", size=130),
 dict(at=112, type="offers", stage=3, text="Se quedan con los errores que *los favorecen*", size=58),
 dict(at=113, type="headline", icon="human", icon_col="teal", kicker="LECCIÓN 3", text="Límites claros y alguien que diga *«no»*", size=110),
 dict(at=114, type="headline", kicker="LECCIÓN 4", text="Crece *despacio*", size=170),
 dict(at=115, type="houses", n=100, cols=25, fill=(0, 100), fill_time=2.0, mark=(1.0, 0.3), text="Un error pequeño × miles = *grande*", size=60),
 dict(at=116, type="headline", text="También a escala *chica*", size=150),
 dict(at=117, type="list", title="SI USAS IA PARA…", items=["Ponerles *precio* a tus productos", "Aprobar *descuentos*", "Decidir a quién vendes *en cuotas*"], stagger=1.0, size=56),
 dict(at=118, type="headline", icon="warning", text="¿Y si se equivoca siempre *para el mismo lado*?", size=110),
 dict(at=119, type="compare", left=("¿quién lo nota primero?", "Tú", "teal"), right=("o…", "Tus clientes", "red"), stagger=1.6),
 dict(at=120, type="quote", text="Nuestra empresa se construyó sobre *grandes apuestas*, y vamos a seguir haciéndolas.", author="Rich Barton, feb. de 2022 (traducido)", size=72),
 dict(at=121, type="number", value=881, prefix="$", suffix=" M", color="red", label="el precio de *la lección*", size=300),
 dict(at=122, type="forecast", real=0.3, text="Estimar bien… en un mundo que *ya cambió*", size=58),
 dict(at=123, type="house", price=("¿DEJARÍAS QUE UNA IA…", "¿Tu casa?", "accent", "…le ponga precio?", 0.3), text=None),
 dict(at=124, type="end", text="¿Dejarías que una IA le ponga precio a *tu casa*?", button="COMENTA", btn_at=0.6),
 dict(at=125, type="end", text="Suscríbete a *Pulso IA*: la IA que importa, con datos y sin humo", button="SUSCRÍBETE"),
 dict(at=126, type="headline", text="Nos vemos en el *próximo*", size=120),
]

SHORTS = [dict(name="short1_zillow", title="El algoritmo que compraba casas", sents=[0, 1, 2, 3, 4, 5])]
