# Miniatura 2026-12-17: "¿QUÉ HORA ES?" + reloj gigante y robot confundido
import sys; sys.argv = ["x"]
import engine as E, scenes as S
from PIL import Image, ImageDraw, ImageFilter
W, H = 1280, 720
bg = E.Background(W, H).frame(3.0).convert("RGBA")
glow = Image.new("RGBA", (W, H), (0, 0, 0, 0)); g = ImageDraw.Draw(glow)
g.ellipse([600, 20, 1280, 700], fill=(255, 199, 56, 110)); bg.alpha_composite(glow.filter(ImageFilter.GaussianBlur(90)))
L = E.Layer(W, H); S.clock(L, 940, 350, 300, 7, 22, "plain", ring="accent"); bg.alpha_composite(L.im)
d = ImageDraw.Draw(bg, "RGBA")
E.rrect(d, (530, 478, 752, 696), 44, E.rgba(E.C["dark"], 255)); E.icon(d, "robot", 641, 602, 78, "red")
d.text((738, 470), "?", font=E.font("black", 150), fill=E.C["red"], anchor="mm", stroke_width=12, stroke_fill=E.C["dark"])
for y, tx, sz, col in ((150, "¿QUÉ", 230, "text"), (355, "HORA", 230, "accent"), (560, "ES?", 225, "text")):
    d.text((44, y), tx, font=E.fit("black", sz, tx, 590), fill=E.C[col], anchor="lm", stroke_width=12, stroke_fill=E.C["dark"])
E.rrect(d, (44, 660, 244, 706), 16, E.rgba(E.C["dark"], 220)); d.text((144, 683), "PULSO IA", font=E.font("b", 32), fill=E.C["accent"], anchor="mm")
bg.convert("RGB").save("thumb.jpg", quality=90)
