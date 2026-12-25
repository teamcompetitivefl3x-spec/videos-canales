# Episodio infantil: "¡Aprendemos las verduras con Tula y Pipo!" (largo, 2026-12-25)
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
TITLE = ("¡A CONOCER", "LAS VERDURAS!")
THUMB = {"lines": ("¡LAS", "VERDURAS!"), "objs": ["zanahoria", "brocoli", "tomate", "maiz"]}

def E(who=None, text=None, pause=0.35, do=None, chap=None):
    e = dict(who=who, text=text, pause=pause, do=do or [])
    if chap: e["chap"] = chap
    return e

def other(w): return "tula" if w == "pipo" else "pipo"

INTRO = [
    E(None, None, pause=4.5, do=[("scene", "title")], chap="Hola, Tula y Pipo"),
    E("tula", "¡Hola, amiguitos! Soy Tula, la tortuga.", do=[("scene", "hello")]),
    E("pipo", "¡Y yo soy Pipo, el pajarito! ¡Pío, pío!"),
    E("pipo", "Tula, ¿qué tienes en esa canasta tan grande?", pause=0.5),
    E("tula", "¡Son cosas ricas de la huerta! Hoy vamos a conocer las verduras.",
      do=[("scene", "card", "¡LAS VERDURAS!", "green", ["zanahoria", "brocoli", "tomate"])]),
    E("pipo", "¡Verduras! ¿Me ayudas a adivinar cuál es cada una, amiguito?"),
    E("tula", "Mira la sombra, escucha las pistas y dilo en voz alta. ¿Listo? ¡Vamos!", pause=0.8),
]

# (sprite, artículo + nombre, NOMBRE en pantalla, color, pistas[(quién, texto)], respuesta, frase de color, cuenta n, plural, frase final)
VEG = [
    ("zanahoria", "la zanahoria", "¡ZANAHORIA!", "orange",
     [("pipo", "Primera pista: es larga y puntiaguda, y tiene hojitas verdes arriba."), ("pipo", "¡Y a los conejitos les encanta!")],
     "¡Es la zanahoria!", "La zanahoria es naranja, y crece escondida debajo de la tierra.", 3, "zanahorias", "naranjas", ("pipo", "¡Crunch, crunch! ¡Qué rica!")),
    ("tomate", "el tomate", "¡TOMATE!", "red",
     [("tula", "Esta verdura es redonda, roja y brillante."), ("tula", "Tiene una estrellita verde arriba, y con ella hacemos salsa.")],
     "¡Es el tomate!", "El tomate es rojo. ¡Y por dentro tiene muchas semillitas!", 4, "tomates", "rojos", ("tula", "¡Cuatro tomates para una salsa muy rica!")),
    ("brocoli", "el brócoli", "¡BRÓCOLI!", "green",
     [("pipo", "Es verde y parece un arbolito pequeñito."), ("pipo", "¡Como un bosque en miniatura!")],
     "¡Es el brócoli!", "El brócoli es verde, verde, verde.", 0, None, None, ("tula", "Cuando comemos brócoli, somos gigantes que comen arbolitos. ¡Ñam!")),
    ("maiz", "el maíz", "¡MAÍZ!", "yellow",
     [("tula", "Es amarillo, y tiene muchos granitos en fila."), ("tula", "Con sus granitos hacemos palomitas. ¡Pop, pop!")],
     "¡Es el maíz! Algunos le dicen choclo o elote.", "El maíz es amarillo, y sus hojas son verdes.", 0, None, None, ("pipo", "¡A mí me encantan los granitos de maíz! ¡Pío!")),
]
VEG2 = [
    ("papa", "la papa", "¡PAPA!", "orange",
     [("pipo", "Es marrón y tiene puntitos, como ojitos pequeños."), ("pipo", "Y también crece debajo de la tierra.")],
     "¡Es la papa! En algunos lugares le dicen patata.", "La papa es marrón por fuera y amarilla por dentro.", 5, "papas", None, ("tula", "¡Con papas hacemos un puré muy suave!")),
    ("lechuga", "la lechuga", "¡LECHUGA!", "green",
     [("tula", "Tiene muchas hojas verdes, una encima de la otra."), ("tula", "Y hace crunch en la ensalada.")],
     "¡Es la lechuga!", "La lechuga es verde y fresquita.", 0, None, None, ("pipo", "¡Las hojas de lechuga parecen una flor gigante!")),
    ("calabaza", "la calabaza", "¡CALABAZA!", "orange",
     [("pipo", "Es grande y redonda, y tiene rayitas."), ("pipo", "Es de color naranja y tiene un palito arriba.")],
     "¡Es la calabaza!", "La calabaza es naranja. ¡Es una verdura muy grande!", 0, None, None, ("tula", "¡Con calabaza hacemos una sopa calentita!")),
    ("arvejas", "las arvejas", "¡ARVEJAS!", "green",
     [("tula", "Última verdura. Son bolitas verdes y pequeñas…"), ("tula", "Y viven juntitas dentro de una vainita.")],
     "¡Son las arvejas! Algunos les dicen guisantes.", "Las arvejas son verdes y redonditas.", 6, "arvejas", "verdes", ("pipo", "¡Seis arvejas! ¡Ruedan como pelotitas!")),
]
NAME_SAY = {"maiz": "maíz", "brocoli": "brócoli"}

def veg_segment(f, idx):
    fk, art, NAME, cn, clues, ans, colorline, n, plural, cpl, after = f
    ev = [E(None, None, pause=1.0, do=[("scene", "fruit", fk, "guess", NAME, cn, "¿QUÉ VERDURA ES?")], chap=f"Verdura {idx}: {art}")]
    for who, txt in clues:
        ev.append(E(who, txt, pause=0.5))
    asker = clues[-1][0]; oth = other(asker)
    ev.append(E(asker, "¿Qué verdura es?", pause=3.4, do=[("qmark", 1)]))
    ev.append(E(oth, ans, pause=0.9, do=[("qmark", 0), ("reveal", 1)]))
    word = art.split(" ", 1)[1]
    ev.append(E(asker, f"Repite conmigo: ¡{word}!", pause=2.2))
    ev.append(E(oth, colorline, pause=0.8))
    if n:
        counter = "tula" if idx % 2 else "pipo"
        ev.append(E(None, None, pause=0.8, do=[("scene", "count", n, fk)]))
        ev.append(E(counter, f"Ahora, contemos {plural}. ¡Cuenta conmigo con tu dedito!", pause=0.5))
        for i in range(1, n + 1):
            ev.append(E(counter, WORDS[i].capitalize() + ".", pause=0.6, do=[("pop", i)]))
        fem = plural.split()[0] in ("zanahorias", "papas", "arvejas", "mazorcas")
        num = {1: "una"}.get(n, WORDS[n]) if fem else WORDS[n]
        ev.append(E("tula", f"¡{num.capitalize()} {plural}" + (f" {cpl}!" if cpl else "!"), pause=0.6, do=[("numeral", n)]))
    ev.append(E(after[0], after[1], pause=0.8))
    return ev

def dance(intro_who, intro, chap, p=12.5):
    return [E(None, None, pause=0.6, do=[("scene", "dance")], chap=chap), E(intro_who, intro, pause=p, do=[("dancing", 1)])]

# ---------- la huerta ----------
HUERTA = [E(None, None, pause=0.8, do=[("scene", "story", "huerta",
                                        [("pasto", None, 640, 640, 230, 0, None), ("pasto", None, 960, 650, 230, 0, None), ("pasto", None, 1280, 640, 230, 0, None),
                                         ("regadera", None, 1300, 330, 200, 1, 3), ("sol", None, 1520, 230, 200, 2, None),
                                         ("zanahoria", None, 640, 470, 210, 3, None), ("lechuga", None, 960, 490, 210, 4, None), ("tomate", None, 1280, 480, 200, 5, None)],
                                        [(0, "¡LA HUERTA!", "green"), (1, "¡AGUA!", "cyan"), (2, "¡SOL!", "yellow"), (3, "¡CRECEN!", "orange"), (5, "¡QUÉ RICO!", "pink")])],
            chap="¿Dónde crecen las verduras?"),
          E("pipo", "Tula, ¿de dónde vienen las verduras?", pause=0.5),
          E("tula", "¡Crecen en la huerta! Primero ponemos semillitas en la tierra.", pause=0.6),
          E("tula", "Después, las regamos con agua. ¡Fshhh, fshhh!", pause=0.8, do=[("pop", 1)]),
          E("pipo", "¡Y el sol las calienta! ¿Qué más necesitan las plantas, amiguito?", pause=3.0, do=[("pop", 2), ("qmark", 1)]),
          E("tula", "¡Agua, sol y mucha paciencia! Y poquito a poquito…", pause=0.6, do=[("qmark", 0)]),
          E("pipo", "¡Crece una zanahoria!", pause=0.6, do=[("pop", 3)]),
          E("tula", "¡Crece una lechuga!", pause=0.6, do=[("pop", 4)]),
          E("pipo", "¡Y crece un tomate! ¡Qué bonita es la huerta!", pause=1.0, do=[("pop", 5), ("confetti", 1)])]

PL = {"zanahoria": "zanahorias", "tomate": "tomates", "papa": "papas", "arvejas": "arvejas", "calabaza": "calabazas"}
MASC = {"tomate"}
QUIZ = [E(None, None, pause=1.2, do=[("scene", "quiz_intro")], chap="Juego: ¿cuántas hay?"),
        E("tula", "¡Juguemos! Yo te muestro verduras y tú me dices cuántas hay.", pause=0.8)]
for n, fk, who in ((3, "tomate", "pipo"), (5, "zanahoria", "tula"), (2, "calabaza", "pipo"), (7, "arvejas", "tula")):
    pl = PL[fk]; oth = other(who)
    QUIZ += [E(None, None, pause=0.8, do=[("scene", "quiz", n, fk)]),
             E(who, f"¿Cuántos {pl} hay?" if fk in MASC else f"¿Cuántas {pl} hay?", pause=3.6, do=[("qmark", 1), ("popall", 1)]),
             E(oth, f"¡{WORDS[n].capitalize()}! ¡Hay {WORDS[n]} {pl}!", pause=0.9, do=[("qmark", 0), ("numeral", n)])]

COLORS = [E(None, None, pause=1.0, do=[("scene", "card", "¿DE QUÉ COLOR ES?", "purple")], chap="Juego: ¿de qué color es?"),
          E("pipo", "¡Oh, no! ¡Las verduras perdieron su color!"),
          E("tula", "Ayúdanos a recordar. ¿De qué color es cada una?", pause=0.6)]
for fk, q, word, ans, cn, who in (("zanahoria", "¿De qué color es la zanahoria?", "¡NARANJA!", "¡Naranja! La zanahoria es naranja.", "orange", "pipo"),
                                  ("tomate", "¿De qué color es el tomate?", "¡ROJO!", "¡Rojo! El tomate es rojo.", "red", "tula"),
                                  ("brocoli", "¿De qué color es el brócoli?", "¡VERDE!", "¡Verde! El brócoli es verde.", "green", "pipo"),
                                  ("maiz", "¿Y de qué color es el maíz?", "¡AMARILLO!", "¡Amarillo! El maíz es amarillo.", "yellow", "tula")):
    oth = other(who)
    COLORS += [E(None, None, pause=0.6, do=[("scene", "fruit", fk, "color", word, cn)]),
               E(who, q, pause=3.4, do=[("qmark", 1)]),
               E(oth, ans, pause=0.9, do=[("qmark", 0), ("reveal", 1)])]

SIZE = [E(None, None, pause=1.0, do=[("scene", "card", "¡GRANDE Y PEQUEÑO!", "pink", ["calabaza", "arvejas"])], chap="Juego: grande y pequeño"),
        E("tula", "Algunas verduras son grandes y otras son pequeñas."),
        E("pipo", "¡Encuentra la que te pido! Señálala con tu dedito.", pause=0.6)]
for fk, side, goal, q, ans, who in (
        ("calabaza", "L", "big", "¿Cuál calabaza es la grande?", "¡Esta! ¡La calabaza grande!", "pipo"),
        ("tomate", "R", "small", "¿Y cuál tomate es el pequeño?", "¡Este! ¡El tomate pequeñito!", "tula")):
    lb, ls = ("GRANDE", "PEQUEÑO") if fk == "tomate" else ("GRANDE", "PEQUEÑA")
    SIZE += [E(None, None, pause=0.6, do=[("scene", "size", fk, side, goal, lb, ls)]),
             E(who, q, pause=3.2, do=[("qmark", 1)]),
             E(other(who), ans, pause=1.0, do=[("qmark", 0), ("reveal", 1)])]

FALTA = [E(None, None, pause=1.0, do=[("scene", "card", "¿QUÉ VERDURA FALTA?", "green")], chap="Juego: ¿qué verdura falta?"),
         E("tula", "¡Otro juego! Mira la fila de verduras. Una se escondió."),
         E("pipo", "¿Cuál falta? ¡Mira bien! ¡Pío!", pause=0.6)]
for seq, miss, who, ans in ((["zanahoria", "tomate", "zanahoria", "tomate"], 3, "pipo", "¡El tomate! Zanahoria, tomate, zanahoria, tomate."),
                            (["brocoli", "maiz", "brocoli", "maiz"], 2, "tula", "¡El brócoli! Brócoli, maíz, brócoli, maíz."),
                            (["papa", "lechuga", "papa", "lechuga"], 1, "pipo", "¡La lechuga! Papa, lechuga, papa, lechuga.")):
    FALTA += [E(None, None, pause=0.6, do=[("scene", "spattern", seq, miss, "¿QUÉ VERDURA FALTA?")]),
              E(who, "¿Qué verdura falta?", pause=3.6, do=[("qmark", 1)]),
              E(other(who), ans, pause=1.0, do=[("qmark", 0), ("fill", 1)])]

SOPA_V = ["zanahoria", "papa", "calabaza", "brocoli", "maiz", "arvejas"]
SOPA = [E(None, None, pause=0.8, do=[("scene", "bowl", SOPA_V, "¡SOPA DE VERDURAS!")], chap="Hacemos una sopa de verduras"),
        E("pipo", "¡Tula, tengo una idea! ¡Hagamos una sopa de verduras!"),
        E("tula", "¡Sí! Echamos las verduras en el plato. ¿Nos ayudas?", pause=0.6)]
for i, (who, txt) in enumerate((("tula", "Una zanahoria."), ("pipo", "Una papa."), ("tula", "Un poco de calabaza."),
                                ("pipo", "Un brócoli."), ("tula", "Granitos de maíz."), ("pipo", "¡Y unas arvejas!")), 1):
    SOPA.append(E(who, txt, pause=0.8, do=[("pop", i)]))
SOPA += [E("tula", "¡Ahora, a revolver! Mueve la mano así: ¡da vueltas, da vueltas!", pause=1.5),
         E("pipo", "¡Uy, está calentita! Vamos a soplar. ¡Sopla conmigo! ¡Fuuu, fuuu!", pause=2.0),
         E("tula", "¡Mmm! ¡Una sopa de todos los colores!", pause=0.5, do=[("confetti", 1)]),
         E("tula", "Las verduras nos ayudan a crecer fuertes y sanos.", pause=1.0)]

REVIEW_V = [("zanahoria", "ZANAHORIA"), ("tomate", "TOMATE"), ("brocoli", "BRÓCOLI"), ("maiz", "MAÍZ"),
            ("papa", "PAPA"), ("lechuga", "LECHUGA"), ("calabaza", "CALABAZA"), ("arvejas", "ARVEJAS")]
REVIEW = [E(None, None, pause=1.0, do=[("scene", "freview", REVIEW_V)], chap="Repaso de las verduras"),
          E("tula", "¡Repasemos! Di el nombre de cada verdura conmigo.", pause=0.6)]
for i, (fk, nm) in enumerate(REVIEW_V, 1):
    REVIEW.append(E("tula" if i % 2 else "pipo", "¡" + nm.capitalize() + "!", pause=0.9, do=[("rpop", i)]))
REVIEW.append(E("pipo", "¡Bravo! ¡Te sabes todas las verduras!", pause=2.5, do=[("confetti", 1)]))

OUTRO = [
    E(None, None, pause=0.6, do=[("scene", "bye")], chap="Despedida"),
    E("tula", "¡Lo hiciste muy, muy bien, amiguito!"),
    E("pipo", "¿Cuál es tu verdura favorita? ¡La mía es el maíz!", pause=2.5),
    E("tula", "Hoy, en la comida, busca una verdura en tu plato y di su nombre. Nos vemos en el próximo video. ¡Adiós!"),
    E("pipo", "¡Chau, chau! ¡Pío, pío!", pause=1.0),
    E(None, None, pause=6.5, do=[("scene", "end")]),
]

def build():
    ev = list(INTRO)
    for k, f in enumerate(VEG, 1):
        ev += veg_segment(f, k)
    ev += dance("pipo", "¡Ya conocemos cuatro verduras! ¡Hagamos una pausa para bailar!", "Pausa para bailar")
    for k, f in enumerate(VEG2, 5):
        ev += veg_segment(f, k)
    ev += HUERTA + QUIZ + COLORS + dance("tula", "¡Muy bien! ¡A bailar otra vez!", "¡A bailar otra vez!") + FALTA + SIZE + SOPA + REVIEW + OUTRO
    return ev

if __name__ == "__main__":
    ev = build(); words = sum(len(e["text"].split()) for e in ev if e["text"])
    print(len(ev), "eventos,", words, "palabras,", round(sum(e["pause"] for e in ev), 1), "s de pausas")
    for e in ev:
        if e["text"]: print(e["who"], "|", e["text"])
