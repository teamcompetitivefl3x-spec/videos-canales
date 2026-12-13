import sys; sys.argv = ["x"]
import math, random
import engine as E
from PIL import Image, ImageDraw, ImageFilter
W, H = 1280, 720
bg = E.Background(W, H).frame(3.0).convert("RGB")
# brillo detrás del tablero
glow = Image.new("RGBA", (W, H), (0, 0, 0, 0)); g = ImageDraw.Draw(glow)
g.ellipse([780, 120, 1240, 600], fill=(255, 199, 56, 70)); glow = glow.filter(ImageFilter.GaussianBlur(90))
bg.paste(glow, (0, 0), glow); d = ImageDraw.Draw(bg, "RGBA")
# tablero de go en perspectiva simple (vista frontal recortada)
bx, by, size = 668, 75, 580; N = 19; sp = size / (N + 1)
E.rrect(d, (bx, by, bx + size, by + size), 28, E.rgba(E.C["card"]), outline=E.rgba(E.C["line"]), width=4)
for i in range(N):
    d.line([(bx + sp, by + sp * (i + 1)), (bx + sp * N, by + sp * (i + 1))], fill=(92, 104, 150, 255), width=2)
    d.line([(bx + sp * (i + 1), by + sp), (bx + sp * (i + 1), by + sp * N)], fill=(92, 104, 150, 255), width=2)
def stone(c, r, col, k=1.0):
    x, y = bx + sp * (c + 1), by + sp * (r + 1); R = sp * 0.46 * k
    if col == "b": d.ellipse([x - R, y - R, x + R, y + R], fill=E.C["dark"], outline=(150, 160, 200), width=3)
    else: d.ellipse([x - R, y - R, x + R, y + R], fill=E.C["text"])
    return x, y, R
rnd = random.Random(5)
for k in range(30):
    c, r = rnd.randrange(2, 17), rnd.randrange(2, 17)
    if abs(c - 14) <= 2 and abs(r - 9) <= 2: continue
    stone(c, r, "b" if k % 2 else "w")
x, y, R = stone(14, 9, "b", 1.9)
for rr, a in ((R * 2.2, 255), (R * 3.0, 140)):
    d.ellipse([x - rr, y - rr, x + rr, y + rr], outline=E.C["accent"] + (a,), width=7)
d.text((x, y), "37", font=E.font("black", R * 1.0), fill=E.C["accent"], anchor="mm")
# texto principal
d.text((60, 200), "LA JUGADA", font=E.fit("black", 120, "LA JUGADA", 640), fill=E.C["text"], anchor="lm", stroke_width=8, stroke_fill=E.C["dark"])
d.text((50, 430), "37", font=E.font("black", 330), fill=E.C["accent"], anchor="lm", stroke_width=10, stroke_fill=E.C["dark"])
E.rrect(d, (40, 640, 300, 705), 20, E.rgba(E.C["dark"], 220))
d.text((170, 672), "PULSO IA", font=E.font("b", 36), fill=E.C["accent"], anchor="mm")
bg.save("thumb.jpg", quality=90); print(bg.size)
