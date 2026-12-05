# Episodio infantil: "¡Contamos del 10 al 1 con Tula y Pipo!" (largo, 2026-12-05) — contar hacia atrás y "uno menos"
# Cada evento: who (tula/pipo/None), text, pause (silencio después, en s), do (acciones visuales), chap (capítulo opcional)
OBJS = {
    1: ("sol", "sol", "soles", "amarillo", "amarillos"),
    2: ("pez", "pez", "peces", "naranja", "naranjas"),
    3: ("globo", "globo", "globos", "rojo", "rojos"),
    4: ("manzana", "manzana", "manzanas", "verde", "verdes"),
    5: ("estrella", "estrella", "estrellas", "morada", "moradas"),
    6: ("flor", "flor", "flores", "rosada", "rosadas"),
    7: ("burbuja", "burbuja", "burbujas", "celeste", "celestes"),
    8: ("pelota", "pelota", "pelotas", "azul", "azules"),
    9: ("nube", "nube", "nubes", "blanca", "blancas"),
    10: ("corazon", "corazón", "corazones", "de colores", "de colores"),
}
WORDS = ["cero", "uno", "dos", "tres", "cuatro", "cinco", "seis", "siete", "ocho", "nueve", "diez"]
FEM = ["cero", "una", "dos", "tres", "cuatro", "cinco", "seis", "siete", "ocho", "nueve", "diez"]
TITLE = ("¡CONTAMOS", "DEL 10 AL 1!")
THUMB = {"lines": ("¡CONTAMOS", "DEL 10 AL 1!"), "objs": ["globo", "cohete", "estrella"], "x": (820, 1320), "y": 650, "size": 260}

def E(who=None, text=None, pause=0.35, do=None, chap=None):
    e = dict(who=who, text=text, pause=pause, do=do or [])
    if chap: e["chap"] = chap
    return e

def other(w): return "tula" if w == "pipo" else "pipo"
def cap(s): return s[0].upper() + s[1:]

INTRO = [
    E(None, None, pause=4.5, do=[("scene", "title")], chap="Hola, Tula y Pipo"),
    E("tula", "¡Hola, amiguitos! Soy Tula, la tortuga.", do=[("scene", "hello")]),
    E("pipo", "¡Y yo soy Pipo, el pajarito! ¡Pío, pío!"),
    E("pipo", "Tula, ¿qué vamos a aprender hoy?"),
    E("tula", "¡Hoy vamos a contar hacia atrás! Del diez… al uno.", pause=0.6,
      do=[("scene", "card", "¡DEL 10 AL 1!", "cyan", ["cohete", "globo", "estrella"])]),
    E("pipo", "¿Hacia atrás? ¿Cómo es eso?"),
    E("tula", "Contar hacia atrás es empezar por el número grande, y bajar, uno por uno, hasta el más pequeño.", pause=0.5),
    E("pipo", "¡Como una cuenta regresiva! ¡Qué divertido! ¿Empezamos?", pause=0.7),
]

# ---------- el cohete ----------
ROCKET = [E(None, None, pause=0.6, do=[("scene", "rocket")], chap="La cuenta regresiva del cohete"),
          E("tula", "Mira, amiguito: ¡un cohete! El cohete quiere viajar hasta las estrellas.", pause=0.5),
          E("pipo", "Pero para despegar, necesita una cuenta regresiva. ¡Cuenta con nosotros, bien fuerte!", pause=0.8)]
for i in range(10, 0, -1):
    ROCKET.append(E("tula" if i % 2 == 0 else "pipo", "¡" + cap(WORDS[i]) + "!", pause=0.75, do=[("cd", i)]))
ROCKET += [E("pipo", "¡Despegue!", pause=3.0, do=[("launch", 1)]),
           E("pipo", "¡Wiii! ¡El cohete se fue volando hasta el cielo!", pause=0.5),
           E("tula", "Contamos diez, nueve, ocho… ¡hasta llegar al uno! ¡Muy bien!", pause=0.8)]

# ---------- diez globos ----------
GLOBOS = [E(None, None, pause=0.8, do=[("scene", "down", 10, "globo", "¡GLOBOS DE COLORES!", "multi")], chap="Diez globos se van volando"),
          E("pipo", "¡Mira cuántos globos de colores! ¿Cuántos hay? Cuéntalos con tu dedito.", pause=3.2),
          E("tula", "¡Hay diez globos!", pause=0.6, do=[("numeral", 10)]),
          E("pipo", "Pero hace mucho viento… ¡Uy! ¡Un globo se va volando!", pause=1.0, do=[("rpop", 10)]),
          E("tula", "Teníamos diez… se fue uno… ¿Cuántos quedan?", pause=2.8, do=[("qmark", 1)]),
          E("pipo", "¡Nueve! Quedan nueve globos.", pause=0.6, do=[("qmark", 0), ("numeral", 9)])]
LEAVE = ["¡Otro globo se va volando!", "¡Fuuu! ¡Se va otro!", "¡Adiós, globito!", "¡Ahí va otro globo!",
         "¡Fuuu! ¡Otro más!", "¡Chau, globito!", "¡Otro globo sube al cielo!", "¡El último globo se va volando!"]
for k, n in enumerate(range(9, 0, -1)):
    who = "pipo" if k % 2 == 0 else "tula"
    GLOBOS.append(E(who, LEAVE[min(k, len(LEAVE) - 1)] if n > 1 else "¡El último globo se va volando!", pause=0.9, do=[("rpop", n)]))
    if n == 1:
        GLOBOS.append(E(other(who), "¿Cuántos globos quedan ahora?", pause=2.6, do=[("qmark", 1)]))
        GLOBOS.append(E(who, "¡Ninguno! ¡Cero globos!", pause=0.6, do=[("qmark", 0), ("numeral", 0)]))
    elif n in (7, 5, 3):
        GLOBOS.append(E(other(who), "¿Cuántos quedan?", pause=2.6, do=[("qmark", 1)]))
        GLOBOS.append(E(who, "¡" + cap(WORDS[n - 1]) + "! Quedan " + WORDS[n - 1] + ".", pause=0.6, do=[("qmark", 0), ("numeral", n - 1)]))
    else:
        GLOBOS.append(E(other(who), "Quedan " + WORDS[n - 1] + (" globo." if n - 1 == 1 else " globos.") if n - 1 != 1 else "Queda un globo. ¡Solo uno!", pause=0.7, do=[("numeral", n - 1)]))
GLOBOS += [E("tula", "Diez, nueve, ocho, siete, seis, cinco, cuatro, tres, dos, uno… ¡y cero!", pause=0.5, do=[("confetti", 1)]),
           E("pipo", "¡Adiós, globitos! Diles adiós con la mano.", pause=2.4)]

def dance(intro_who, intro, chap):
    return [E(None, None, pause=0.6, do=[("scene", "dance")], chap=chap), E(intro_who, intro, pause=15.0, do=[("dancing", 1)])]

# ---------- las galletas de Pipo ----------
GALLETAS = [E(None, None, pause=0.8, do=[("scene", "down", 5, "galleta", "¡GALLETAS!")], chap="Pipo se come las galletas"),
            E("tula", "Pipo tiene galletas de corazón. ¿Cuántas hay? ¡Cuéntalas!", pause=3.0),
            E("pipo", "¡Una, dos, tres, cuatro, cinco! ¡Cinco galletas!", pause=0.6, do=[("numeral", 5)]),
            E("pipo", "Mmm… ¡me voy a comer una! ¡Ñam, ñam!", pause=0.8, do=[("rpop", 5)]),
            E("tula", "Había cinco galletas, y Pipo se comió una. ¿Cuántas quedan?", pause=2.8, do=[("qmark", 1)]),
            E("pipo", "¡Cuatro! Quedan cuatro galletas.", pause=0.6, do=[("qmark", 0), ("numeral", 4)]),
            E("pipo", "¡Están muy ricas! Otra más… ¡ñam, ñam!", pause=0.8, do=[("rpop", 4)]),
            E("tula", "¿Y ahora? ¿Cuántas quedan?", pause=2.6, do=[("qmark", 1)]),
            E("pipo", "¡Tres! Quedan tres.", pause=0.6, do=[("qmark", 0), ("numeral", 3)]),
            E("pipo", "¡Ñam!", pause=0.8, do=[("rpop", 3)]),
            E("tula", "¡Pipo! ¿Te vas a comer todas? ¿Cuántas quedan ahora?", pause=2.6, do=[("qmark", 1)]),
            E("pipo", "¡Dos! Quedan dos galletas.", pause=0.6, do=[("qmark", 0), ("numeral", 2)]),
            E("pipo", "Solo una más… ¡ñam, ñam!", pause=0.8, do=[("rpop", 2)]),
            E("tula", "Amiguito, ¿cuántas galletas quedan?", pause=2.6, do=[("qmark", 1)]),
            E("pipo", "¡Una! ¡Queda una sola galleta!", pause=0.6, do=[("qmark", 0), ("numeral", 1)]),
            E("pipo", "Y esta última… ¡es para ti, Tula!", pause=0.5),
            E("tula", "¡Gracias, Pipo! ¡Qué rica! ¡Ñam, ñam!", pause=0.8, do=[("rpop", 1)]),
            E("pipo", "¡Ya no queda ninguna! ¡Cero galletas!", pause=0.6, do=[("numeral", 0)]),
            E("tula", "Cinco, cuatro, tres, dos, uno… ¡y cero! ¡Muy bien!", pause=1.0, do=[("confetti", 1)])]

# ---------- los pececitos ----------
PECES = [E(None, None, pause=0.8, do=[("scene", "down", 6, "pez", "¡PECECITOS!", "multi")], chap="Los pececitos vuelven a casa"),
         E("tula", "Ahora hay pececitos de colores en el agua. Glu, glu, glu.", pause=0.5),
         E("pipo", "¿Cuántos pececitos hay? ¡Cuéntalos!", pause=3.0),
         E("tula", "¡Hay seis pececitos!", pause=0.6, do=[("numeral", 6)]),
         E("pipo", "Ya es tarde, y los pececitos vuelven a su casa. ¡Uno por uno!", pause=0.6)]
for k, n in enumerate(range(6, 0, -1)):
    who = "tula" if k % 2 == 0 else "pipo"
    PECES.append(E(who, "¡Chau, pececito! ¿Cuántos quedan?" if n > 1 else "¡Chau, último pececito! ¿Cuántos quedan?", pause=2.6, do=[("rpop", n), ("qmark", 1)]))
    ans = ("¡" + cap(WORDS[n - 1]) + "!") if n - 1 > 1 else ("¡Uno! ¡Queda un pececito!" if n - 1 == 1 else "¡Cero! ¡Todos llegaron a su casa!")
    PECES.append(E(other(who), ans, pause=0.6, do=[("qmark", 0), ("numeral", n - 1)]))
PECES += [E("tula", "¡Buenas noches, pececitos! Seis, cinco, cuatro, tres, dos, uno… ¡cero!", pause=1.0, do=[("confetti", 1)])]

# ---------- burbujas ----------
BURBUJAS = [E(None, None, pause=0.8, do=[("scene", "down", 8, "burbuja", "¡BURBUJAS!")], chap="¡Explota las burbujas!"),
            E("pipo", "¡Burbujas! Hay ocho burbujas.", pause=0.5, do=[("numeral", 8)]),
            E("tula", "Vamos a explotarlas con el dedito, ¡pop! Y contamos hacia atrás. ¿Listo?", pause=1.0)]
for k, n in enumerate(range(8, 0, -1)):
    who = "pipo" if k % 2 == 0 else "tula"
    txt = ("¡Pop! Quedan " + WORDS[n - 1] + ".") if n - 1 > 1 else ("¡Pop! Queda una." if n - 1 == 1 else "¡Pop! ¡Cero burbujas!")
    BURBUJAS.append(E(who, txt, pause=0.9, do=[("rpop", n), ("numeral", n - 1)]))
BURBUJAS += [E("tula", "¡Bravo! ¡Explotaste todas las burbujas!", pause=0.8, do=[("confetti", 1)])]

# ---------- juegos ----------
MISS = [E(None, None, pause=1.0, do=[("scene", "card", "¿QUÉ NÚMERO FALTA?", "purple")], chap="Juego: ¿qué número falta?"),
        E("pipo", "¡A jugar! Contamos hacia atrás, pero se escondió un número. ¡Encuéntralo!", pause=0.5)]
for seq, miss, q, a, who in (([5, 4, 3, 2, 1], 2, "Cinco, cuatro… mmm… dos, uno. ¿Qué número falta?", "¡El tres! Cinco, cuatro, tres, dos, uno.", "tula"),
                             ([10, 9, 8, 7, 6], 1, "Diez… mmm… ocho, siete, seis. ¿Qué número falta?", "¡El nueve! Diez, nueve, ocho, siete, seis.", "pipo"),
                             ([8, 7, 6, 5, 4], 4, "Ocho, siete, seis, cinco… ¿Qué número sigue?", "¡El cuatro! Ocho, siete, seis, cinco, cuatro.", "tula"),
                             ([4, 3, 2, 1, 0], 4, "Cuatro, tres, dos, uno… ¿y qué viene después del uno?", "¡El cero! Cuatro, tres, dos, uno, cero.", "pipo")):
    MISS += [E(None, None, pause=0.5, do=[("scene", "missing", seq, miss)]),
             E(who, q, pause=3.2),
             E(other(who), a, pause=1.0, do=[("fill", 1)])]

LEFT = [E(None, None, pause=1.0, do=[("scene", "card", "¿CUÁNTOS QUEDAN?", "orange")], chap="Juego: ¿cuántos quedan?"),
        E("tula", "¡Otro juego! Mira bien, porque algo se va a ir… y tú nos dices cuántos quedan.", pause=0.5)]
for n, ok, cn, gone, intro, act, q, a, who in (
        (4, "manzana", "red", [4], "Hay cuatro manzanas rojas.", "¡Ñam! Pipo se comió una.", "¿Cuántas manzanas quedan?", "¡Tres! Quedan tres manzanas.", "tula"),
        (5, "estrella", "yellow", [5, 4], "Hay cinco estrellas en el cielo.", "¡Mira! Dos estrellas fugaces se van volando.", "¿Cuántas estrellas quedan?", "¡Tres! Quedan tres estrellas.", "pipo"),
        (3, "globo", "multi", [3], "Hay tres globos.", "¡Fuuu! Un globo se fue volando.", "¿Cuántos globos quedan?", "¡Dos! Quedan dos globos.", "tula")):
    LEFT += [E(None, None, pause=0.5, do=[("scene", "down", n, ok, None, cn)]),
             E(who, intro, pause=1.6, do=[("numeral", n)]),
             E(other(who), act, pause=0.9, do=[("rpop", g) for g in gone]),
             E(who, q, pause=3.2, do=[("qmark", 1)]),
             E(other(who), a, pause=1.0, do=[("qmark", 0), ("numeral", n - len(gone)), ("confetti", 1)])]

# ---------- repaso ----------
REVIEW = [E(None, None, pause=0.6, do=[("scene", "review", "down")], chap="Repaso: del 10 al 1"),
          E("tula", "¡Repasemos! Contamos todos juntos, del diez al uno.", pause=0.6)]
for i in range(10, 0, -1):
    REVIEW.append(E("tula" if i % 2 == 0 else "pipo", "¡" + cap(WORDS[i]) + "!", pause=0.6, do=[("rpop", i)]))
REVIEW += [E("pipo", "¡Muy bien! ¡Lo dijiste perfecto!", pause=1.0, do=[("confetti", 1)])]

FINAL = [E(None, None, pause=0.6, do=[("scene", "rocket")], chap="¡El gran despegue!"),
         E("pipo", "¡El cohete volvió! Y quiere despegar otra vez.", pause=0.4),
         E("tula", "Ahora te toca a ti. ¡Cuenta tú solito! Nosotros te mostramos los números.", pause=1.0)]
for i in range(10, 0, -1):
    FINAL.append(E(None, None, pause=1.25, do=[("cd", i)]))
FINAL += [E("pipo", "¡Despegue!", pause=3.0, do=[("launch", 1)]),
          E("tula", "¡Lo hiciste muy bien! ¡El cohete llegó a las estrellas gracias a ti!", pause=0.8)]

OUTRO = [
    E(None, None, pause=0.6, do=[("scene", "bye")], chap="Despedida"),
    E("pipo", "¡Ya sabes contar hacia atrás, del diez al uno!"),
    E("tula", "Puedes jugar a la cuenta regresiva en casa: antes de saltar, antes de correr… ¡o antes de ir a la cama!", pause=0.6),
    E("pipo", "¡Diez, nueve, ocho… a dormir! ¡Ja, ja!", pause=0.6),
    E("tula", "Nos vemos en el próximo video. ¡Adiós!"),
    E("pipo", "¡Chau, chau! ¡Pío, pío!", pause=1.0),
    E(None, None, pause=8.0, do=[("scene", "end")]),
]

def build():
    ev = list(INTRO) + ROCKET + GLOBOS
    ev += dance("pipo", "¡Qué divertido! ¡Hagamos una pausa para bailar! Mueve los brazos y salta.", "Pausa para bailar")
    ev += GALLETAS + PECES + BURBUJAS + MISS + LEFT
    ev += dance("tula", "¡Muy bien! ¡A bailar otra vez! Da una vuelta y aplaude.", "¡A bailar otra vez!")
    ev += REVIEW + FINAL + OUTRO
    return ev

if __name__ == "__main__":
    ev = build(); words = sum(len(e["text"].split()) for e in ev if e["text"])
    print(len(ev), "eventos,", words, "palabras,", round(sum(e["pause"] for e in ev), 1), "s de pausas")
