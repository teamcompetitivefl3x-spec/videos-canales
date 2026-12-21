# Miniatura 2026-12-21: "¿CURAR EL CÁNCER?" + robot genérico sobre tablero de concurso con cruz roja
import sys; sys.argv = ["x"]
import engine as E, scenes as S
from PIL import Image, ImageDraw, ImageFilter
W, H = 1280, 720
bg = E.Background(W, H).frame(3.0).convert("RGBA")
glow = Image.new("RGBA", (W, H), (0, 0, 0, 0)); g = ImageDraw.Draw(glow)
g.ellipse([700, 60, 1300, 700], fill=(92, 140, 255, 120)); bg.alpha_composite(glow.filter(ImageFilter.GaussianBlur(90)))
ctx = E.Ctx(W, H); ctx.top, ctx.bot = 90, 640; ctx.cx = 990; ctx.maxw = 520; ctx.s = 0.8
L = E.Layer(W, H); S.sc_quizboard(ctx, L, dict(hl_at=99), 5.0, 6.0)
bg.alpha_composite(E.apply_alpha(L.im, 0.45))
d = ImageDraw.Draw(bg, "RGBA")
d.ellipse([820, 200, 1160, 540], fill=E.rgba(E.C["dark"], 210))
E.icon(d, "robot", 990, 390, 130, "accent")
E.rrect(d, (1090, 150, 1240, 300), 40, E.rgba(E.C["red"], 255)); E.icon(d, "cross", 1165, 225, 55, "text")
for y, tx, sz, col in ((210, "¿CURAR", 190, "text"), (380, "EL", 150, "text"), (540, "CÁNCER?", 190, "accent")):
    d.text((44, y), tx, font=E.fit("black", sz, tx, 720), fill=E.C[col], anchor="lm", stroke_width=12, stroke_fill=E.C["dark"])
E.rrect(d, (44, 640, 244, 686), 16, E.rgba(E.C["dark"], 220)); d.text((144, 663), "PULSO IA", font=E.font("b", 32), fill=E.C["accent"], anchor="mm")
bg.convert("RGB").save("thumb.jpg", quality=90)
