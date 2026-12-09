import sys; sys.argv=["x"]
import engine as E, random, math
from PIL import Image, ImageDraw, ImageFilter
W,H=1280,720
bg=E.Background(W,H).frame(3.0).convert("RGB")
glow=Image.new("RGBA",(W,H),(0,0,0,0)); g=ImageDraw.Draw(glow)
g.ellipse([700,60,1280,640],fill=(255,199,56,70)); glow=glow.filter(ImageFilter.GaussianBlur(90))
bg.paste(glow,(0,0),glow); d=ImageDraw.Draw(bg,"RGBA")
# red neuronal a la derecha con un grupo encendido
rnd=random.Random(5); pts=[]
while len(pts)<34:
    x,y=rnd.uniform(-1,1),rnd.uniform(-1,1)
    if x*x+y*y<=1 and all((x-a)**2+(y-b)**2>0.06 for a,b in pts): pts.append((x,y))
cx,cy,rw,rh=990,330,250,250
P=[(cx+x*rw,cy+y*rh) for x,y in pts]
grp=sorted(range(len(pts)),key=lambda j:(pts[j][0]-0.1)**2+(pts[j][1]+0.1)**2)[:6]
for i,a in enumerate(pts):
    for j in sorted(range(len(pts)),key=lambda j:(pts[j][0]-a[0])**2+(pts[j][1]-a[1])**2)[1:4]:
        on=i in grp and j in grp
        d.line([P[i],P[j]],fill=(255,199,56,255) if on else (90,100,150,200),width=6 if on else 3)
for k,(x,y) in enumerate(P):
    on=k in grp; r=20 if on else 12
    if on: d.ellipse([x-r*2,y-r*2,x+r*2,y+r*2],fill=(255,199,56,70))
    d.ellipse([x-r,y-r,x+r,y+r],fill=E.C["accent"] if on else E.C["blue"])
# texto
d.text((50,250),"PLANEA",font=E.fit("black",230,"PLANEA",700),fill=E.C["accent"],anchor="lm",stroke_width=8,stroke_fill=E.C["dark"])
E.rrect(d,(60,400,680,520),26,E.rgba(E.C["red"]))
d.text((370,460),"ANTES DE HABLAR",font=E.fit("black",84,"ANTES DE HABLAR",580),fill=E.C["text"],anchor="mm")
E.rrect(d,(40,630,300,700),20,E.rgba(E.C["dark"],220))
d.text((170,665),"PULSO IA",font=E.font("b",36),fill=E.C["accent"],anchor="mm")
bg.save("thumb.jpg",quality=90); print(bg.size)
