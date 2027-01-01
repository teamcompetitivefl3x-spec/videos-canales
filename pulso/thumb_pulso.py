# Miniatura 2027-01-01: "−$881 M" enorme + "COMPRÓ DE MÁS" + casa con sello y flecha roja
import sys; sys.argv = ["x"]
import engine as E
from PIL import Image, ImageDraw, ImageFilter
from scenes import house
W, H = 1280, 720
bg = E.Background(W, H).frame(5.0).convert("RGBA")
glow = Image.new("RGBA", (W, H), (0, 0, 0, 0)); g = ImageDraw.Draw(glow)
g.ellipse([20, 120, 760, 640], fill=(255, 92, 96, 70)); bg.alpha_composite(glow.filter(ImageFilter.GaussianBlur(90)))
d = ImageDraw.Draw(bg, "RGBA")
d.text((400, 300), "−$881 M", font=E.fit("black", 250, "−$881 M", 760), fill=E.C["red"], anchor="mm", stroke_width=14, stroke_fill=E.C["dark"])
d.text((400, 530), "COMPRÓ DE MÁS", font=E.fit("black", 120, "COMPRÓ DE MÁS", 740), fill=E.C["accent"], anchor="mm", stroke_width=10, stroke_fill=E.C["dark"])
# casa a la derecha
E.rrect(d, (820, 110, 1230, 590), 40, E.C["card"], outline=E.C["dark"], width=8)
house(d, 1025, 470, 250, "blue", 255)
d.rectangle([880, 470, 1170, 478], fill=E.C["line"])
E.icon(d, "code", 1025, 190, 46, "accent")
# flecha roja hacia abajo
d.polygon([(1130, 300), (1195, 300), (1195, 430), (1225, 430), (1162, 520), (1100, 430), (1130, 430)], fill=E.C["red"], outline=E.C["dark"])
E.rrect(d, (44, 650, 244, 696), 16, E.rgba(E.C["dark"], 220)); d.text((144, 673), "PULSO IA", font=E.font("b", 32), fill=E.C["accent"], anchor="mm")
bg.convert("RGB").save("thumb.jpg", quality=90)
print("ok")
