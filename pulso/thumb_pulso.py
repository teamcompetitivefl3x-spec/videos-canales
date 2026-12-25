# Miniatura 2026-12-25: "¿CUÁNTAS R?" + fichas STRAWBERRY con las R resaltadas + sello "IA: 2"
import sys; sys.argv = ["x"]
import engine as E
from PIL import Image, ImageDraw, ImageFilter
W, H = 1280, 720
bg = E.Background(W, H).frame(3.0).convert("RGBA")
glow = Image.new("RGBA", (W, H), (0, 0, 0, 0)); g = ImageDraw.Draw(glow)
g.ellipse([240, 330, 1040, 720], fill=(255, 199, 56, 70)); bg.alpha_composite(glow.filter(ImageFilter.GaussianBlur(90)))
d = ImageDraw.Draw(bg, "RGBA")
d.text((W / 2, 150), "¿CUÁNTAS R?", font=E.fit("black", 200, "¿CUÁNTAS R?", 1180), fill=E.C["text"], anchor="mm", stroke_width=12, stroke_fill=E.C["dark"])
word = "STRAWBERRY"; cell = 118; x0 = W / 2 - len(word) * cell / 2; cy = 430
for i, ch in enumerate(word):
    on = ch == "R"; x = x0 + i * cell
    E.rrect(d, (x + 5, cy - 78, x + cell - 5, cy + 78), 20, E.C["accent"] if on else E.C["card"], outline=E.C["dark"], width=6)
    d.text((x + cell / 2, cy + 2), ch, font=E.font("black", 104), fill=E.C["dark"] if on else E.C["text"], anchor="mm")
st = Image.new("RGBA", (420, 150), (0, 0, 0, 0)); sd = ImageDraw.Draw(st)
E.rrect(sd, (6, 6, 414, 144), 30, E.C["red"], outline=E.C["dark"], width=8)
sd.text((210, 78), "IA: 2", font=E.font("black", 104), fill=E.C["text"], anchor="mm")
st = st.rotate(-7, Image.BICUBIC, expand=True); bg.alpha_composite(st, (W - st.width - 40, H - st.height - 18))
E.rrect(d, (44, 640, 244, 686), 16, E.rgba(E.C["dark"], 220)); d.text((144, 663), "PULSO IA", font=E.font("b", 32), fill=E.C["accent"], anchor="mm")
bg.convert("RGB").save("thumb.jpg", quality=90)
