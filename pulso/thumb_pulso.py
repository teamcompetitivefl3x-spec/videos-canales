# Miniatura 2026-12-19: "¿PELUCHE PELIGROSO?" + panda genérico con ojos rojos y globo de alerta
import sys; sys.argv = ["x"]
import engine as E, scenes as S
from PIL import Image, ImageDraw, ImageFilter
W, H = 1280, 720
bg = E.Background(W, H).frame(3.0).convert("RGBA")
glow = Image.new("RGBA", (W, H), (0, 0, 0, 0)); g = ImageDraw.Draw(glow)
g.ellipse([640, 40, 1280, 720], fill=(255, 92, 96, 120)); bg.alpha_composite(glow.filter(ImageFilter.GaussianBlur(90)))
ctx = E.Ctx(W, H); ctx.top, ctx.bot = 120, 560; ctx.cx = 960; ctx.maxw = 560
L = E.Layer(W, H); ctx.s = 1.25
S.sc_panda(ctx, L, dict(red_eyes=True), 3.0, 5.0); bg.alpha_composite(L.im)
d = ImageDraw.Draw(bg, "RGBA")
E.rrect(d, (1080, 60, 1240, 220), 40, E.rgba(E.C["red"], 255)); E.icon(d, "warning", 1160, 140, 58, "accent")
for y, tx, sz, col in ((130, "5 LOCURAS", 96, "teal"), (300, "¿PELUCHE", 190, "text"), (480, "PELIGROSO?", 180, "accent")):
    d.text((44, y), tx, font=E.fit("black", sz, tx, 700), fill=E.C[col], anchor="lm", stroke_width=12, stroke_fill=E.C["dark"])
E.rrect(d, (44, 640, 244, 686), 16, E.rgba(E.C["dark"], 220)); d.text((144, 663), "PULSO IA", font=E.font("b", 32), fill=E.C["accent"], anchor="mm")
bg.convert("RGB").save("thumb.jpg", quality=90)
