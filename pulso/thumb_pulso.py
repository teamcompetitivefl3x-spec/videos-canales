import sys; sys.argv=["x"]
import engine as E
from PIL import Image, ImageDraw, ImageFilter
W,H=1280,720
bg=E.Background(W,H).frame(3.0).convert("RGB")
glow=Image.new("RGBA",(W,H),(0,0,0,0)); g=ImageDraw.Draw(glow)
g.ellipse([0,80,700,680],fill=(255,199,56,80)); glow=glow.filter(ImageFilter.GaussianBlur(85))
bg.paste(glow,(0,0),glow); d=ImageDraw.Draw(bg,"RGBA")
d.text((340,350),"11",font=E.fit("black",470,"11",560),fill=E.C["accent"],anchor="mm",stroke_width=8,stroke_fill=E.C["dark"])
d.text((960,250),"DÍAS",font=E.fit("black",190,"DÍAS",520),fill=E.C["text"],anchor="mm",stroke_width=5,stroke_fill=E.C["dark"])
E.rrect(d,(700,380,1220,520),28,E.rgba(E.C["teal"]))
d.text((960,452),"VOLVIÓ",font=E.fit("black",120,"VOLVIÓ",460),fill=E.C["dark"],anchor="mm")
E.icon(d,"bolt",960,600,48,"accent")
E.rrect(d,(40,620,300,690),20,E.rgba(E.C["dark"],220))
d.text((170,655),"PULSO IA",font=E.font("b",36),fill=E.C["accent"],anchor="mm")
bg.save("thumb.jpg",quality=90); print(bg.size)
