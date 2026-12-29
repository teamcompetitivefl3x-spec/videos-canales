# Miniatura 2026-12-29: "73 %" enorme + "¿HUMANO?" + robot con sello
import sys; sys.argv = ["x"]
import engine as E
from PIL import Image, ImageDraw, ImageFilter
W, H = 1280, 720
bg = E.Background(W, H).frame(5.0).convert("RGBA")
glow = Image.new("RGBA", (W, H), (0, 0, 0, 0)); g = ImageDraw.Draw(glow)
g.ellipse([60, 120, 760, 640], fill=(255, 199, 56, 70)); bg.alpha_composite(glow.filter(ImageFilter.GaussianBlur(90)))
d = ImageDraw.Draw(bg, "RGBA")
d.text((400, 330), "73 %", font=E.fit("black", 330, "73 %", 760), fill=E.C["accent"], anchor="mm", stroke_width=14, stroke_fill=E.C["dark"])
d.text((400, 560), "¿HUMANO?", font=E.fit("black", 130, "¿HUMANO?", 720), fill=E.C["text"], anchor="mm", stroke_width=10, stroke_fill=E.C["dark"])
# panel con robot
E.rrect(d, (830, 130, 1210, 560), 40, E.C["card"], outline=E.C["dark"], width=8)
E.icon(d, "robot", 1020, 360, 120, "accent")
st = Image.new("RGBA", (440, 130), (0, 0, 0, 0)); sd = ImageDraw.Draw(st)
E.rrect(sd, (6, 6, 434, 124), 26, E.C["red"], outline=E.C["text"], width=7)
sd.text((220, 66), "HUMANO", font=E.font("black", 86), fill=E.C["text"], anchor="mm")
st = st.rotate(-10, Image.BICUBIC, expand=True); bg.alpha_composite(st, (1020 - st.width // 2, 520 - st.height // 2))
E.rrect(d, (44, 650, 244, 696), 16, E.rgba(E.C["dark"], 220)); d.text((144, 673), "PULSO IA", font=E.font("b", 32), fill=E.C["accent"], anchor="mm")
bg.convert("RGB").save("thumb.jpg", quality=90)
