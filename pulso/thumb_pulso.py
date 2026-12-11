import sys; sys.argv = ["x"]
import engine as E
from PIL import Image, ImageDraw, ImageFilter
W, H = 1280, 720
bg = E.Background(W, H).frame(3.0).convert("RGB")
glow = Image.new("RGBA", (W, H), (0, 0, 0, 0)); g = ImageDraw.Draw(glow)
g.ellipse([760, 80, 1260, 640], fill=(255, 92, 96, 80)); glow = glow.filter(ImageFilter.GaussianBlur(90))
bg.paste(glow, (0, 0), glow); d = ImageDraw.Draw(bg, "RGBA")
# ventana de chat a la derecha con texto desordenado y alerta
E.rrect(d, (790, 120, 1230, 600), 36, E.rgba(E.C["card"]), outline=E.rgba(E.C["line"]), width=4)
E.rrect(d, (830, 170, 1190, 240), 24, E.rgba(E.C["blue"]))
E.rrect(d, (830, 270, 1190, 340), 24, E.rgba(E.C["blue"]))
import random
rnd = random.Random(3)
for yb in (205, 305):
    x = 860
    while x < 1160:
        w = rnd.randint(30, 80)
        if x + w > 1165: break
        d.rounded_rectangle([x, yb - 9, x + w, yb + 9], radius=9, fill=(255, 255, 255, 200)); x += w + 16
E.rrect(d, (830, 380, 1190, 560), 28, E.rgba(E.C["red"]))
E.icon(d, "warning", 1010, 470, 60, "text")
# texto principal
d.text((60, 270), "DETECTÓ", font=E.fit("black", 170, "DETECTÓ", 700), fill=E.C["text"], anchor="lm", stroke_width=8, stroke_fill=E.C["dark"])
d.text((60, 450), "UN ACV", font=E.fit("black", 210, "UN ACV", 700), fill=E.C["accent"], anchor="lm", stroke_width=8, stroke_fill=E.C["dark"])
E.rrect(d, (40, 640, 300, 705), 20, E.rgba(E.C["dark"], 220))
d.text((170, 672), "PULSO IA", font=E.font("b", 36), fill=E.C["accent"], anchor="mm")
bg.save("thumb.jpg", quality=90); print(bg.size)
