# Episodio infantil: "¡Más formas con Tula y Pipo!" (largo, 2026-12-27): rectángulo, óvalo, rombo y hexágono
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
TITLE = ("¡MÁS", "FORMAS!")
THUMB = {"lines": ("¡MÁS", "FORMAS!"), "objs": ["rectangulo", "ovalo", "rombo", "hexagono"], "y": 600, "x": (700, 1340)}

def E(who=None, text=None, pause=0.35, do=None, chap=None):
    e = dict(who=who, text=text, pause=pause, do=do or [])
    if chap: e["chap"] = chap
    return e

def other(w): return "tula" if w == "pipo" else "pipo"

OLD5 = ["circulo", "cuadrado", "triangulo", "estrellaf", "corazonf"]
NEW4 = ["rectangulo", "ovalo", "rombo", "hexagono"]

INTRO = [
    E(None, None, pause=4.5, do=[("scene", "title")], chap="Hola, Tula y Pipo"),
    E("tula", "¡Hola, amiguitos! Soy Tula, la tortuga.", do=[("scene", "hello")]),
    E("pipo", "¡Y yo soy Pipo, el pajarito! ¡Pío, pío!"),
    E("pipo", "Tula, ¿te acuerdas de las formas que ya conocemos?", pause=0.5, do=[("scene", "sreview", OLD5)]),
    E("tula", "¡Claro! ¡Dilas conmigo, amiguito!", pause=0.5),
    E("tula", "¡Círculo!", pause=0.8, do=[("rpop", 1)]),
    E("pipo", "¡Cuadrado!", pause=0.8, do=[("rpop", 2)]),
    E("tula", "¡Triángulo!", pause=0.8, do=[("rpop", 3)]),
    E("pipo", "¡Estrella!", pause=0.8, do=[("rpop", 4)]),
    E("tula", "¡Y corazón!", pause=1.0, do=[("rpop", 5), ("confetti", 1)]),
    E("pipo", "¡Muy bien! Pero… ¿hay más formas?", pause=0.6),
    E("tula", "¡Sí! Hoy vamos a conocer cuatro formas nuevas.",
      do=[("scene", "card", "¡MÁS FORMAS!", "orange", NEW4)]),
    E("pipo", "¡Formas nuevas! ¡Qué emoción! ¿Nos ayudas a encontrarlas, amiguito?", pause=0.6),
    E("tula", "Prepara tu dedito, porque vamos a dibujar. ¿Listo? ¡Vamos!", pause=0.8),
]

# (forma, artículo, nombre, quién presenta, frase de entrada, lados (0 = ninguno), frase de lados, objetos del mundo, frases de objetos, cierre)
SH = [
    ("rectangulo", "el", "rectángulo", "pipo", "¡Mira, Tula! Aquí hay puntitos. ¿Qué forma será?", 4,
     "¡El rectángulo tiene cuatro lados! Dos lados largos y dos lados cortos.",
     ["puerta_c", "libro", "autobus"],
     ["¡La puerta es un rectángulo!", "¡El libro de cuentos es un rectángulo!", "¡Y el autobús también parece un rectángulo!"],
     ("tula", "El cuadrado tiene todos sus lados iguales. El rectángulo es más largo, ¡como un cuadrado estirado!")),
    ("ovalo", "el", "óvalo", "tula", "Ahora, otros puntitos. Esta forma es redondita… pero un poco alargada.", 0,
     "El óvalo no tiene lados ni puntas. ¡Es suavecito y redondito, como un círculo estirado!",
     ["huevo", "limon", "espejo"],
     ["¡El huevo tiene forma de óvalo!", "¡El limón es un óvalo amarillo!", "¡Y el espejo también es un óvalo! ¿Te ves en el espejo?"],
     ("pipo", "¡Yo salí de un huevito! ¡Así que yo empecé en un óvalo! ¡Pío!")),
    ("rombo", "el", "rombo", "pipo", "¡Otra forma nueva! Esta tiene una punta arriba y una punta abajo.", 4,
     "¡El rombo tiene cuatro lados! Parece un cuadrado parado en una puntita.",
     ["cometa", "senal", "galletar"],
     ["¡La cometa que vuela en el cielo es un rombo!", "¡Este cartel del camino es un rombo!", "¡Y esta galleta rica también es un rombo! ¡Ñam!"],
     ("tula", "¡El rombo parece un diamante brillante!")),
    ("hexagono", "el", "hexágono", "tula", "Y la última forma nueva. Esta tiene muchos lados. ¡Mira bien!", 6,
     "¡El hexágono tiene seis lados! ¡Seis!",
     ["panal", "tuerca", "copo"],
     ["¡Las abejas hacen su casita, el panal, con hexágonos!", "¡Esta tuerca tiene forma de hexágono!", "¡Y el copo de nieve tiene seis puntas, como el hexágono!"],
     ("pipo", "¡Bzzz, bzzz! Las abejitas son muy buenas haciendo hexágonos.")),
]

def shape_segment(f, idx):
    sk, art, name, who, intro, sides, sides_line, objs, obj_lines, after = f
    oth = other(who)
    ev = [E(None, None, pause=0.8, do=[("scene", "shape", sk)], chap=f"Forma {idx}: {art} {name}"),
          E(who, intro, pause=0.6),
          E(oth, "Vamos a dibujarla en el aire con el dedito. ¡Sigue la estrellita!", pause=2.6, do=[("trace", 1)]),
          E(who, "¡Tachán! ¡Mira, tiene carita!", pause=0.6, do=[("fill", 1)]),
          E(oth, "¿Sabes cómo se llama esta forma?", pause=3.0, do=[("qmark", 1)]),
          E(who, f"¡Se llama {name}!", pause=0.8, do=[("qmark", 0), ("reveal", 1)]),
          E(oth, f"Repite conmigo: ¡{name}!", pause=2.2),
          E(who, f"¡Otra vez, más fuerte! ¡{name.capitalize()}!", pause=2.0)]
    if sides:
        ev.append(E(oth, "Ahora, contemos sus lados. ¡Cuenta conmigo!", pause=0.4))
        for i in range(1, sides + 1):
            ev.append(E(oth, WORDS[i].capitalize() + ".", pause=0.6, do=[("side", i)]))
        ev.append(E(who, sides_line, pause=1.0))
    else:
        ev.append(E(oth, "¿Cuántos lados tiene? Mmm… ¡Pásale el dedito por el borde!", pause=2.4))
        ev.append(E(who, sides_line, pause=1.0))
    ev.append(E(*after, pause=0.8))
    ev.append(E(None, None, pause=0.6, do=[("scene", "world", sk, objs)]))
    ev.append(E(oth, f"¿Dónde hay {name}s? ¡Vamos a buscarlos!" if sk != "ovalo" else "¿Dónde hay óvalos? ¡Vamos a buscarlos!", pause=0.6))
    for i, txt in enumerate(obj_lines, 1):
        ev.append(E(who if i % 2 else oth, txt, pause=0.9, do=[("pop", i)]))
    ev.append(E(oth, f"¿Hay algún {name} en tu casa? ¡Búscalo!", pause=2.8))
    return ev

def dance(intro_who, intro, chap, p=12.5):
    return [E(None, None, pause=0.6, do=[("scene", "dance")], chap=chap), E(intro_who, intro, pause=p, do=[("dancing", 1)])]

# ---------- juego: ¿qué forma es? ----------
QUE = [E(None, None, pause=1.0, do=[("scene", "card", "¿QUÉ FORMA ES?", "purple")], chap="Juego: ¿qué forma es?"),
       E("pipo", "¡Juguemos! Yo te muestro una forma y tú me dices su nombre.", pause=0.6)]
for sk, cn, q, ans, who in (("rombo", "pink", "¿Qué forma es esta?", "¡Es un rombo! Un rombo rosado.", "pipo"),
                            ("hexagono", "green", "¿Y esta, con muchos lados?", "¡Es un hexágono! Un hexágono verde.", "tula"),
                            ("ovalo", "orange", "¿Qué forma es esta redondita y alargada?", "¡Es un óvalo! Un óvalo naranja.", "pipo"),
                            ("rectangulo", "blue", "¿Y esta forma larga?", "¡Es un rectángulo! Un rectángulo azul.", "tula")):
    QUE += [E(None, None, pause=0.6, do=[("scene", "sshow", sk, cn)]),
            E(who, q, pause=3.4, do=[("qmark", 1)]),
            E(other(who), ans, pause=1.0, do=[("qmark", 0), ("reveal", 1)])]

# ---------- juego: ¿cuántos hay? ----------
PLN = {"hexagono": "hexágonos", "rombo": "rombos", "ovalo": "óvalos", "rectangulo": "rectángulos"}
QUIZ = [E(None, None, pause=1.2, do=[("scene", "quiz_intro")], chap="Juego: ¿cuántos hay?"),
        E("tula", "¡Otro juego! Cuenta con tu dedito y dime cuántas formas hay.", pause=0.8)]
for n, sk, who in ((3, "hexagono", "pipo"), (5, "rombo", "tula"), (4, "ovalo", "pipo"), (2, "rectangulo", "tula")):
    pl = PLN[sk]
    QUIZ += [E(None, None, pause=0.8, do=[("scene", "quiz", n, sk)]),
             E(who, f"¿Cuántos {pl} hay?", pause=3.8, do=[("qmark", 1), ("popall", 1)]),
             E(other(who), f"¡{WORDS[n].capitalize()}! ¡Hay {WORDS[n]} {pl}!", pause=0.9, do=[("qmark", 0), ("numeral", n)])]

# ---------- juego: ¿cuál es diferente? ----------
ODD = [E(None, None, pause=1.0, do=[("scene", "card", "¿CUÁL ES DIFERENTE?", "pink")], chap="Juego: ¿cuál es diferente?"),
       E("pipo", "¡Mira bien las formas! Una de ellas es diferente.", pause=0.5)]
for items, oi, lab, cn, who, ans in (
        ([("rombo", None, 1), ("rombo", None, 1), ("ovalo", None, 1), ("rombo", None, 1)], 2, "¡ÓVALO!", "purple", "tula", "¡El óvalo! Los otros son rombos."),
        ([("hexagono", None, 1), ("rectangulo", None, 1), ("rectangulo", None, 1), ("rectangulo", None, 1)], 0, "¡HEXÁGONO!", "yellow", "pipo", "¡El hexágono! Los otros son rectángulos."),
        ([("circulo", None, 1), ("circulo", None, 1), ("circulo", None, 1), ("ovalo", None, 1)], 3, "¡ÓVALO!", "purple", "tula", "¡El óvalo! Es más alargado que los círculos.")):
    ODD += [E(None, None, pause=0.6, do=[("scene", "odd", items, oi, lab, cn, "¿CUÁL ES DIFERENTE?")]),
            E(who, "¿Cuál es diferente?", pause=3.6, do=[("qmark", 1)]),
            E(other(who), ans, pause=1.0, do=[("qmark", 0), ("reveal", 1)])]

# ---------- juego: ¿qué forma falta? ----------
FALTA = [E(None, None, pause=1.0, do=[("scene", "card", "¿QUÉ FORMA FALTA?", "green")], chap="Juego: ¿qué forma falta?"),
         E("tula", "¡Mira la fila de formas! Una se escondió."),
         E("pipo", "¿Cuál falta? ¡Mira bien! ¡Pío!", pause=0.6)]
for seq, miss, who, ans in ((["rombo", "ovalo", "rombo", "ovalo"], 3, "pipo", "¡El óvalo! Rombo, óvalo, rombo, óvalo."),
                            (["hexagono", "rectangulo", "hexagono", "rectangulo"], 2, "tula", "¡El hexágono! Hexágono, rectángulo, hexágono, rectángulo."),
                            (["ovalo", "ovalo", "rombo", "ovalo", "ovalo", "rombo"], 5, "pipo", "¡El rombo! Óvalo, óvalo, rombo. Óvalo, óvalo, rombo.")):
    FALTA += [E(None, None, pause=0.6, do=[("scene", "spattern", seq, miss)]),
              E(who, "¿Qué forma falta?", pause=3.6, do=[("qmark", 1)]),
              E(other(who), ans, pause=1.0, do=[("qmark", 0), ("fill", 1)])]

# ---------- construimos un robot con formas ----------
ROBOT_ITEMS = [  # (sprite, color, x, y, tamaño, aparece en pop k, desaparece)
    ("rectangulo", "green", 748, 548, 150, 2, None), ("rectangulo", "green", 1172, 548, 150, 2, None),   # brazos
    ("rectangulo", "orange", 960, 560, 420, 1, None),                                                   # cuerpo
    ("circulo", "dark", 875, 704, 130, 3, None), ("circulo", "dark", 1045, 704, 130, 3, None),         # ruedas
    ("cuadrado", "blue", 960, 372, 250, 4, None),                                                       # cabeza
    ("ovalo", "white", 922, 360, 78, 5, None), ("ovalo", "white", 998, 360, 78, 5, None),               # ojos
    ("circulo", "dark", 926, 370, 30, 5, None), ("circulo", "dark", 1002, 370, 30, 5, None),          # pupilas
    ("rombo", "cyan", 960, 560, 130, 6, None),                                                          # rombo del pecho
    ("hexagono", "yellow", 860, 560, 74, 7, None), ("hexagono", "yellow", 1060, 560, 74, 7, None),      # botones
    ("triangulo", "red", 960, 245, 112, 8, None),                                                       # sombrerito
]
ROBOT = [E(None, None, pause=0.8, do=[("scene", "story", "robot", ROBOT_ITEMS,
                                       [(0, "¡UN ROBOT!", "orange"), (1, "RECTÁNGULO", "orange"), (3, "CÍRCULOS", "red"), (4, "CUADRADO", "blue"),
                                        (5, "ÓVALOS", "purple"), (6, "ROMBO", "cyan"), (7, "HEXÁGONOS", "yellow"), (8, "TRIÁNGULO", "red")])],
           chap="Construimos un robot con formas"),
         E("pipo", "¡Tula, tengo una idea! ¡Construyamos un robot con formas!", pause=0.5),
         E("tula", "¡Sí! ¿Nos ayudas, amiguito? Dime el nombre de cada forma.", pause=0.6),
         E("tula", "Primero, la pancita del robot: un rectángulo grande.", pause=0.9, do=[("pop", 1)]),
         E("pipo", "Los brazos también son rectángulos, más pequeñitos.", pause=0.9, do=[("pop", 2)]),
         E("tula", "Para las ruedas, ¿qué forma usamos? Es redonda, redonda…", pause=2.6, do=[("qmark", 1)]),
         E("pipo", "¡Círculos! ¡Dos círculos para rodar!", pause=0.9, do=[("qmark", 0), ("pop", 3)]),
         E("tula", "La cabeza es un cuadrado azul.", pause=0.9, do=[("pop", 4)]),
         E("pipo", "Y los ojos… ¡son dos óvalos! ¡Mira cómo te mira el robot!", pause=0.9, do=[("pop", 5)]),
         E("tula", "En el pecho ponemos un rombo brillante.", pause=0.9, do=[("pop", 6)]),
         E("pipo", "¡Y dos botones de hexágono! ¡Bip, bop!", pause=0.9, do=[("pop", 7)]),
         E("tula", "Por último, un sombrerito. Tiene tres lados… ¿Qué forma es?", pause=2.8, do=[("qmark", 1)]),
         E("pipo", "¡Un triángulo!", pause=0.8, do=[("qmark", 0), ("pop", 8)]),
         E("tula", "¡Listo! ¡Un robot hecho de formas! Saluda al robot, amiguito.", pause=1.2, do=[("confetti", 1)]),
         E("pipo", "¡Bip, bop! ¡Hola, robot! Muévete como un robot conmigo: ¡bip, bop, bip, bop!", pause=3.0)]

REVIEW = [E(None, None, pause=1.0, do=[("scene", "sreview", NEW4)], chap="Repaso de las formas nuevas"),
          E("tula", "¡Repasemos las formas nuevas! Di el nombre conmigo.", pause=0.6)]
for i, (sk, nm, who) in enumerate((("rectangulo", "¡Rectángulo!", "tula"), ("ovalo", "¡Óvalo!", "pipo"),
                                   ("rombo", "¡Rombo!", "tula"), ("hexagono", "¡Hexágono!", "pipo")), 1):
    REVIEW.append(E(who, nm, pause=1.1, do=[("rpop", i)]))
REVIEW += [E("pipo", "El rectángulo tiene cuatro lados, el rombo también, y el hexágono tiene seis.", pause=0.6),
           E("tula", "¡Y el óvalo no tiene lados! ¡Es redondito!", pause=0.6),
           E("pipo", "¡Bravo! ¡Ya conoces nueve formas!", pause=2.5, do=[("confetti", 1)])]

OUTRO = [
    E(None, None, pause=0.6, do=[("scene", "bye")], chap="Despedida"),
    E("tula", "¡Lo hiciste muy, muy bien, amiguito!"),
    E("pipo", "¿Cuál es tu forma favorita? ¡La mía es el óvalo, como un huevito!", pause=2.5),
    E("tula", "Hoy, busca formas en tu casa: una puerta, un libro, un huevo… Nos vemos en el próximo video. ¡Adiós!"),
    E("pipo", "¡Chau, chau! ¡Pío, pío!", pause=1.0),
    E(None, None, pause=6.5, do=[("scene", "end")]),
]

def build():
    ev = list(INTRO)
    for k, f in enumerate(SH[:2], 1):
        ev += shape_segment(f, k)
    ev += dance("pipo", "¡Ya conocemos dos formas nuevas! ¡Hagamos una pausa para bailar!", "Pausa para bailar")
    for k, f in enumerate(SH[2:], 3):
        ev += shape_segment(f, k)
    ev += QUE + QUIZ + dance("tula", "¡Muy bien! ¡A bailar otra vez!", "¡A bailar otra vez!") + ODD + FALTA + ROBOT + REVIEW + OUTRO
    return ev

if __name__ == "__main__":
    ev = build(); words = sum(len(e["text"].split()) for e in ev if e["text"])
    print(len(ev), "eventos,", words, "palabras,", round(sum(e["pause"] for e in ev), 1), "s de pausas")
    for e in ev:
        if e["text"]: print(e["who"], "|", e["text"])
