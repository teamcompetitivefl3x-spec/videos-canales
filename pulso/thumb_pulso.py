# Miniatura 2026-12-23: "IA DISEÑÓ UN CHIP" + chip genérico con terminal "Linux listo"
import sys; sys.argv = ["x"]
import engine as E, scenes as S
from PIL import Image, ImageDraw, ImageFilter
W, H = 1280, 720
bg = E.Background(W, H).frame(3.0).convert("RGBA")
glow = Image.new("RGBA", (W, H), (0, 0, 0, 0)); g = ImageDraw.Draw(glow)
g.ellipse([720, 80, 1280, 660], fill=(255, 199, 56, 90)); bg.alpha_composite(glow.filter(ImageFilter.GaussianBlur(90)))
ctx = E.Ctx(W, H); ctx.top, ctx.bot = 100, 640; ctx.cx = 1010; ctx.maxw = 480; ctx.s = 0.95
L = E.Layer(W, H); S.sc_chip(ctx, L, dict(full=True), 5.0, 6.0)
bg.alpha_composite(L.im)
d = ImageDraw.Draw(bg, "RGBA")
E.rrect(d, (830, 580, 1250, 660), 18, E.rgba(E.C["dark"], 235), outline=E.rgba(E.C["teal"]), width=4)
d.text((1040, 620), "$ Linux listo", font=E.font("m", 40), fill=E.C["teal"], anchor="mm")
for y, tx, sz, col in ((150, "IA", 230, "accent"), (350, "DISEÑÓ", 175, "text"), (530, "UN CHIP", 175, "accent")):
    d.text((44, y), tx, font=E.fit("black", sz, tx, 740), fill=E.C[col], anchor="lm", stroke_width=12, stroke_fill=E.C["dark"])
E.rrect(d, (44, 640, 244, 686), 16, E.rgba(E.C["dark"], 220)); d.text((144, 663), "PULSO IA", font=E.font("b", 32), fill=E.C["accent"], anchor="mm")
bg.convert("RGB").save("thumb.jpg", quality=90)
