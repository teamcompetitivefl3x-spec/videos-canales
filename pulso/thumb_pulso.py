# Miniatura 2026-12-15: "80 HACKEADOS CON IA" + red de organismos en rojo
import sys; sys.argv = ["x"]
import math
import engine as E
from PIL import Image, ImageDraw, ImageFilter
W, H = 1280, 720
bg = E.Background(W, H).frame(3.0).convert("RGB")
glow = Image.new("RGBA", (W, H), (0, 0, 0, 0)); g = ImageDraw.Draw(glow)
g.ellipse([760, 100, 1260, 620], fill=(255, 92, 96, 95)); glow = glow.filter(ImageFilter.GaussianBlur(90))
bg.paste(glow, (0, 0), glow); d = ImageDraw.Draw(bg, "RGBA")
cx, cy = 985, 350
pos = []
for ring, (n, R) in enumerate(((7, 175), (13, 255), (18, 335))):
    for k in range(n):
        th = 2 * math.pi * k / n + ring * .35
        pos.append((cx + R * math.cos(th) * .92, cy + R * math.sin(th) * .95, ring))
for x, y, r in pos: d.line([(cx, cy), (x, y)], fill=(255, 92, 96, 95), width=3)
for i, (x, y, r) in enumerate(pos):
    q = (19, 17, 15)[r]; d.ellipse([x - q, y - q, x + q, y + q], fill=E.C["red"] if i % 6 else E.C["blue"], outline=E.C["dark"], width=4)
d.ellipse([cx - 138, cy - 148, cx + 138, cy + 128], fill=E.C["dark"])
E.icon(d, "robot", cx, cy + 5, 88, "red")
for ex in (-1, 1):  # cejas de enojo
    d.line([(cx + ex * 52, cy - 34), (cx + ex * 16, cy - 14)], fill=E.C["dark"], width=13)
d.text((40, 235), "80", font=E.font("black", 440), fill=E.C["accent"], anchor="lm", stroke_width=12, stroke_fill=E.C["dark"])
d.text((50, 490), "HACKEADOS", font=E.fit("black", 130, "HACKEADOS", 640), fill=E.C["text"], anchor="lm", stroke_width=9, stroke_fill=E.C["dark"])
d.text((50, 602), "CON IA", font=E.font("black", 112), fill=E.C["red"], anchor="lm", stroke_width=9, stroke_fill=E.C["dark"])
E.rrect(d, (1000, 640, 1250, 702), 20, E.rgba(E.C["dark"], 220)); d.text((1125, 671), "PULSO IA", font=E.font("b", 36), fill=E.C["accent"], anchor="mm")
bg.save("thumb.jpg", quality=90)
