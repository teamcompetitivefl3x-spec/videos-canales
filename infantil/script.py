# Episodio infantil: "Decoramos el árbol de Navidad con Tula y Pipo" (largo, 2026-12-15) — cuento con valores (equivocarse está bien, ayudarnos) + colores, contar, patrones y sonidos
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
TITLE = ("EL ÁRBOL", "DE NAVIDAD")
THUMB = {"lines": ("EL ÁRBOL", "DE NAVIDAD"), "objs": ["arbolnav", "regalo@red"], "x": (960, 1335), "y": 740, "sizes": [520, 270], "noche": True}
BG = {"*": "sala", "title": "noche", "dance": "noche", "end": "noche"}   # fondo por tipo de escena
MUSIC = "navidad"

def E(who=None, text=None, pause=0.35, do=None, chap=None):
    e = dict(who=who, text=text, pause=pause, do=do or [])
    if chap: e["chap"] = chap
    return e

def other(w): return "tula" if w == "pipo" else "pipo"

def dance(intro_who, intro, chap):
    return [E(None, None, pause=0.6, do=[("scene", "dance")], chap=chap), E(intro_who, intro, pause=13.0, do=[("dancing", 1)])]

INTRO = [
    E(None, None, pause=4.5, do=[("scene", "title")], chap="Hola, Tula y Pipo"),
    E("tula", "¡Hola, amiguitos! Soy Tula, la tortuga.", do=[("scene", "hello")]),
    E("pipo", "¡Y yo soy Pipo, el pajarito! ¡Pío, pío!"),
    E("pipo", "Tula, ¿sabes qué? ¡Ya casi es Navidad!", pause=0.5),
    E("tula", "¡Sí! Y mira, aquí está nuestro árbol. Pero… algo le falta.", pause=0.6, do=[("scene", "tree", [], None, [], [(0, "NUESTRO ÁRBOL", "green")])]),
    E("pipo", "Mmm… Está todo verde. ¿Qué le falta al árbol?", pause=2.8, do=[("qmark", 1)]),
    E("tula", "¡Los adornos! Hoy vamos a decorar el árbol de Navidad todos juntos.", pause=0.5, do=[("qmark", 0)]),
    E("tula", "Tenemos bolitas, campanas, bastones de caramelo… ¡y muchas luces!", pause=0.5,
      do=[("scene", "card", "¡A DECORAR!", "yellow", ["bolita", "campana", "baston", "luces"])]),
    E("pipo", "¿Nos ayudas, amiguito? Di fuerte: ¡sí!", pause=2.2),
]

# ---------- bolitas de colores ----------
BALLS = [E(None, None, pause=0.8, do=[("scene", "tree", [], "bolitas", [], [(0, "¡LAS BOLITAS!", "red"), (21, "¡ROJA!", "red"), (22, "¡AMARILLA!", "yellow"), (23, "¡CELESTE!", "cyan"),
                                                                         (24, "¡ROSADA!", "pink"), (25, "¡MORADA!", "purple")])], chap="Las bolitas de colores"),
         E("tula", "Primero, las bolitas de colores. Pipo las cuelga, ¡y tú nos dices el color!", pause=0.5)]
for i, (q, a, who) in enumerate((("¿De qué color es esta bolita?", "¡Roja! Roja como una fresa.", "tula"),
                                 ("¿Y esta? ¿De qué color es?", "¡Amarilla! Amarilla como el sol.", "pipo"),
                                 ("¡Mira esta! ¿Qué color es?", "¡Celeste! Como el cielo.", "tula"),
                                 ("¿Y de qué color es esta otra?", "¡Rosada! Como una flor.", "pipo"),
                                 ("La última bolita… ¿de qué color es?", "¡Morada! Como las uvas.", "tula")), 1):
    BALLS += [E(who, q, pause=2.7, do=[("pop", i), ("qmark", 1)]),
              E(other(who), a, pause=0.6, do=[("qmark", 0), ("pop", 20 + i)])]
BALLS += [E(None, None, pause=0.5, do=[("scene", "count", 5, "bolita")], chap="¡Contamos las bolitas!"),
          E("pipo", "¿Cuántas bolitas colgamos? ¡Cuéntalas con tu dedito!", pause=0.5)]
for i in range(1, 6):
    BALLS.append(E("tula" if i % 2 else "pipo", "¡" + WORDS[i].capitalize() + "!", pause=0.6, do=[("pop", i)]))
BALLS += [E("pipo", "¡Cinco! ¡Cinco bolitas de colores!", pause=0.9, do=[("numeral", 5)])]

# ---------- cuento: Coco quiere ayudar ----------
COCO = [E(None, None, pause=0.8, do=[("scene", "tree", ["bolitas"], None,
                                      [("pato", None, 640, 440, 240, 11, None), ("bolita", "blue", 810, 400, 110, 12, 13), ("bolita", "blue", 800, 770, 110, 13, 15),
                                       ("caratriste", None, 790, 300, 120, 14, 15), ("bolita", "blue", 1016, 602, 88, 16, None), ("carafeliz", None, 790, 300, 120, 16, None)],
                                      [(0, "¿QUIÉN LLEGÓ?", "yellow"), (11, "¡ES COCO!", "yellow"), (13, "¡AY, SE CAYÓ!", "cyan"), (15, "¡TÚ PUEDES!", "pink"), (16, "¡LO LOGRÓ!", "green")])],
          chap="El cuento: Coco quiere ayudar"),
        E("tula", "¡Toc, toc, toc! Alguien llegó a casa. ¿Quién será?", pause=1.2),
        E("pipo", "¡Es Coco, el patito! ¡Cuac, cuac!", pause=0.6, do=[("pop", 11)]),
        E("tula", "Coco también quiere ayudar. Toma una bolita azul, con mucho cuidado…", pause=0.9, do=[("pop", 12)]),
        E("pipo", "¡Ay! ¡Se le cayó la bolita!", pause=0.8, do=[("pop", 13)]),
        E("tula", "Coco se quedó calladito. Amiguito, ¿cómo se siente Coco?", pause=2.8, do=[("pop", 14), ("qmark", 1)]),
        E("pipo", "Está triste. Pero no pasa nada, Coco. ¡A mí también se me caen las cosas!", pause=0.6, do=[("qmark", 0)]),
        E("tula", "Claro que sí. Todos nos equivocamos a veces. ¿Y qué hacemos? ¡Lo intentamos otra vez!", pause=0.7),
        E("pipo", "¡Vamos a darle ánimo! Di bien fuerte: ¡tú puedes, Coco!", pause=2.6, do=[("pop", 15)]),
        E("tula", "Despacito… despacito… ¡Lo logró! ¡Bravo, Coco!", pause=1.0, do=[("pop", 16)]),
        E("pipo", "¡Un aplauso para Coco! ¡Clap, clap, clap!", pause=2.4, do=[("confetti", 1)])]

# ---------- campanas ----------
BELLS = [E(None, None, pause=0.6, do=[("scene", "fruit", "campana", "guess", "¡LA CAMPANA!", "yellow", "¿QUÉ ES?")], chap="Las campanas: ¡din, don!"),
         E("pipo", "¡Shhh! Escucha este sonido…", pause=2.6, do=[("dindon", 3)]),
         E("pipo", "¿Qué es? ¿Qué suena así?", pause=2.8, do=[("qmark", 1)]),
         E("tula", "¡Es una campana!", pause=0.6, do=[("qmark", 0), ("reveal", 1)]),
         E("tula", "La campana hace: din, don, din. ¡Hazlo conmigo! Mueve tu brazo: ¡din, don, din!", pause=2.8, do=[("dindon", 3)]),
         E(None, None, pause=0.6, do=[("scene", "tree", ["bolitas", "coco"], "campanas", [], [(0, "¡LAS CAMPANAS!", "yellow"), (1, "1", "yellow"), (2, "2", "yellow"), (3, "3", "yellow")])]),
         E("tula", "Colguemos las campanas. Cuenta conmigo.", pause=0.4),
         E("pipo", "¡Una!", pause=1.0, do=[("pop", 1)]), E("tula", "¡Dos!", pause=1.0, do=[("pop", 2)]), E("pipo", "¡Y tres! ¡Tres campanas!", pause=1.2, do=[("pop", 3)])]

# ---------- bastones de caramelo y patrones ----------
CANES = [E(None, None, pause=1.0, do=[("scene", "card", "¿QUÉ SIGUE?", "green", ["baston", "bolita", "campana"])], chap="Los bastones: ¿qué sigue?"),
         E("tula", "¡Ahora, los bastones de caramelo! Vamos a ponerlos en fila. Mira bien los colores.", pause=0.5)]
R, G = ("baston", "red"), ("baston", "green")
for items, mi, lab, cn, read, q, a, who in (
        ([R, G, R, G, R, G], 5, "¡VERDE!", "green", "Rojo, verde… rojo, verde… rojo…", "¿Qué color sigue?", "¡Verde! Rojo, verde, rojo, verde.", "pipo"),
        ([("bolita", "blue"), ("campana", None), ("bolita", "blue"), ("campana", None), ("bolita", "blue"), ("campana", None)], 5, "¡CAMPANA!", "yellow",
         "Bolita, campana… bolita, campana… bolita…", "¿Qué sigue?", "¡Una campana! ¡Din, don!", "tula"),
        ([("estrella", "yellow"), ("estrella", "yellow"), ("corazon", "red"), ("estrella", "yellow"), ("estrella", "yellow"), ("corazon", "red")], 5, "¡CORAZÓN!", "red",
         "Esta es más difícil. Estrella, estrella, corazón… estrella, estrella…", "¿Qué sigue?", "¡Un corazón! ¡Qué bien lo haces!", "pipo")):
    CANES += [E(None, None, pause=1.6, do=[("scene", "seq", items, mi, lab, cn)]),
              E(who, read, pause=0.5), E(who, q, pause=3.2, do=[("qmark", 1)]),
              E(other(who), a, pause=1.0, do=[("qmark", 0), ("reveal", 1)])]
CANES += [E(None, None, pause=0.5, do=[("scene", "tree", ["bolitas", "coco", "campanas"], "bastones", [], [(0, "¡LOS BASTONES!", "red")])]),
          E("pipo", "Un bastón por aquí…", pause=0.7, do=[("pop", 1)]), E("pipo", "¡y otro bastón por allá!", pause=0.8, do=[("pop", 2)]),
          E("tula", "¡Qué lindo está quedando nuestro árbol!", pause=0.8)]

# ---------- luces ----------
ALL = ["bolitas", "coco", "campanas", "bastones"]
LIGHTS = [E(None, None, pause=0.8, do=[("scene", "tree", ALL, "luces", [], [(0, "¡LAS LUCES!", "orange"), ("fill", "¡CUÁNTAS LUCES!", "yellow")])], chap="¡Encendemos las luces!"),
          E("pipo", "¡Las luces ya están puestas! Pero… ¿están encendidas o apagadas?", pause=2.8, do=[("qmark", 1)]),
          E("tula", "¡Apagadas! Para encenderlas, contemos hacia atrás. ¿Listos?", pause=0.6, do=[("qmark", 0)])]
for i in (5, 4, 3, 2, 1):
    LIGHTS.append(E("tula" if i % 2 else "pipo", "¡" + WORDS[i].capitalize() + "!", pause=0.7, do=[("cd", i)]))
LIGHTS += [E("pipo", "¡Luces!", pause=1.8, do=[("fill", 1), ("chispas", 1)]),
           E("tula", "¡Guau! ¡Mira cómo brillan!", pause=0.8),
           E("pipo", "Haz lucecitas con tus manos: ábrelas y ciérralas. ¡Tin, tin, tin!", pause=3.0)]

# ---------- estrella ----------
STAR = [E(None, None, pause=0.6, do=[("scene", "tree", ALL + ["luces"], None, [], [(0, "¿QUÉ FALTA ARRIBA?", "cyan"), ("reveal", "¡LA ESTRELLA!", "yellow")])], chap="La estrella, ¡arriba de todo!"),
        E("tula", "Nuestro árbol está casi listo. ¿Qué falta arriba, arriba de todo?", pause=2.8, do=[("qmark", 1)]),
        E("pipo", "¡La estrella!", pause=0.5, do=[("qmark", 0)]),
        E("tula", "Pero está muy alto, y yo soy una tortuga. ¡No llego! ¿Quién me puede ayudar?", pause=2.6),
        E("pipo", "¡Yo, Tula! ¡Yo sé volar! Ayúdame, amiguito: levanta los brazos y di: ¡arriba, Pipo!", pause=2.4),
        E("pipo", "Arriba… arriba… ¡y arriba!", pause=2.0, do=[("reveal", 1), ("chispas", 1)]),
        E("tula", "¡Gracias, Pipo! ¡Qué hermoso árbol!", pause=0.5, do=[("confetti", 1)]),
        E("tula", "Coco ayudó, Pipo ayudó, y tú también ayudaste. ¡Juntos es mucho más lindo!", pause=1.2)]

# ---------- regalos ----------
GIFTS = [E(None, None, pause=1.0, do=[("scene", "card", "¡LOS REGALOS!", "pink", ["regalo@red", "regalo@green", "regalo@purple"])], chap="¿Qué hay en el regalo?"),
         E("pipo", "¡Mira! ¡Hay regalos debajo del árbol! ¿Jugamos a adivinar qué hay adentro?", pause=0.6)]
for bc, sk, lab, cn, clue, snd, a, who in (
        ("red", "pelota", "¡UNA PELOTA!", "blue", "Es redonda, rueda, y salta así.", 1.4, "¡Una pelota! ¡Boing, boing!", "tula"),
        ("green", "tambor", "¡UN TAMBOR!", "red", "Este regalo hace música. Lo tocas con dos palitos.", 1.7, "¡Un tambor! ¡Pum, pum, pum!", "pipo"),
        ("blue", "tren", "¡UN TREN!", "green", "Va por las vías, tiene vagones, y suena así.", 2.4, "¡Un tren! ¡Chucu, chucu, chuu!", "tula"),
        ("purple", "cometa", "¡UNA COMETA!", "orange", "Este no hace ruido. Tiene una cola larga, y vuela con el viento.", 0.6, "¡Una cometa! ¡A volar muy alto!", "pipo")):
    GIFTS += [E(None, None, pause=0.7, do=[("scene", "gift", bc, sk, lab, cn)]),
              E(who, clue, pause=0.2), E(None, None, pause=snd, do=[("sa", 1)]),
              E(who, "¿Qué hay adentro?", pause=3.0, do=[("qmark", 1)]),
              E(other(who), a, pause=1.3, do=[("qmark", 0), ("reveal", 1)])]
GIFTS += [E(None, None, pause=0.6, do=[("scene", "card", "¡UN ABRAZO!", "pink", ["abrazo"])], chap="El regalo más lindo"),
          E("tula", "¿Y sabes cuál es el regalo más lindo de todos? No viene en una caja. ¡Es un abrazo!", pause=0.6),
          E("pipo", "Dale un abrazo fuerte, fuerte, a quien está contigo. ¡Mmm!", pause=3.4)]

# ---------- juegos ----------
QUIZ = [E(None, None, pause=1.0, do=[("scene", "card", "¿CUÁNTOS HAY?", "orange", ["regalo", "galletita", "campana"])], chap="Juego: ¿cuántos hay?"),
        E("tula", "¡Ahora a contar! Mira bien y dime cuántos hay.", pause=0.6)]
for n, ok, q, a, who in ((4, "regalo", "¿Cuántos regalos hay?", "¡Cuatro! ¡Cuatro regalos!", "pipo"),
                         (6, "galletita", "¡Mmm, galletitas de estrella! ¿Cuántas hay?", "¡Seis! ¡Seis galletitas ricas!", "tula"),
                         (3, "baston", "¿Cuántos bastones hay?", "¡Tres! ¡Tres bastones de caramelo!", "pipo")):
    QUIZ += [E(None, None, pause=0.7, do=[("scene", "quiz", n, ok)]),
             E(who, q, pause=3.6, do=[("qmark", 1), ("popall", 1)]),
             E(other(who), a, pause=0.9, do=[("qmark", 0), ("numeral", n)])]

SIZE = [E(None, None, pause=0.6, do=[("scene", "card", "¿GRANDE O PEQUEÑO?", "green", ["arbolnav", "regalo"])], chap="Juego: ¿grande o pequeño?"),
        E("pipo", "¡Otro juego! Señala con tu dedito el que te pido.", pause=0.5)]
for sk, side, goal, lb, ls, q, ans, who in (
        ("arbolnav", "R", "big", "GRANDE", "PEQUEÑO", "¿Cuál es el árbol grande?", "¡Este! ¡El árbol grande, grandote!", "tula"),
        ("regalo", "L", "small", "GRANDE", "PEQUEÑO", "¿Y cuál es el regalo pequeño?", "¡Este! ¡El regalo pequeñito!", "pipo")):
    SIZE += [E(None, None, pause=0.6, do=[("scene", "size", sk, side, goal, lb, ls)]),
             E(who, q, pause=3.0, do=[("qmark", 1)]),
             E(other(who), ans, pause=1.0, do=[("qmark", 0), ("reveal", 1)])]

ODD = [E(None, None, pause=1.0, do=[("scene", "card", "¿CUÁL NO VA?", "pink")], chap="Juego: ¿cuál no va en el árbol?"),
       E("tula", "¡Uy! Algo se metió en la caja de los adornos… ¡y no va en el árbol! ¿Qué es?", pause=0.6)]
for items, oi, lab, cn, a, who in (([("bolita", None, 1), ("campana", None, 1), ("zapato", None, 1), ("baston", None, 1)], 2, "¡EL ZAPATO!", "green",
                                    "¡El zapato! El zapato va en el pie. ¡Qué gracioso!", "pipo"),
                                   ([("banana", None, 1), ("estrella", (255, 211, 51), 1), ("lazo", None, 1), ("luces", None, 1)], 0, "¡EL PLÁTANO!", "yellow",
                                    "¡El plátano! El plátano es para comer. ¡Ñam, ñam!", "tula")):
    ODD += [E(None, None, pause=0.6, do=[("scene", "odd", items, oi, lab, cn, "¿CUÁL NO VA EN EL ÁRBOL?")]),
            E(who, "¿Cuál no va en el árbol?", pause=3.2, do=[("qmark", 1)]),
            E(other(who), a, pause=1.0, do=[("qmark", 0), ("reveal", 1)])]

GONE = [E(None, None, pause=1.0, do=[("scene", "card", "¿QUÉ FALTA?", "purple")], chap="Juego: ¿qué falta?"),
        E("pipo", "¡Un juego de memoria! Mira bien… cierra los ojitos… ¿y qué falta?", pause=0.6)]
for objs, mi, lab, cn, look, q, a, who in (([("campana", None), ("regalo", None), ("galletita", None)], 2, "¡LA GALLETITA!", "orange",
                                            "Mira bien: la campana, el regalo y la galletita.", "¿Qué falta?", "¡La galletita! ¿Quién se la comió? ¡Ñam!", "tula"),
                                           ([("baston", None), ("bolita", "blue"), ("estrella", "yellow"), ("lazo", None)], 1, "¡LA BOLITA!", "cyan",
                                            "Ahora son cuatro: el bastón, la bolita, la estrella y el moño.", "¿Qué falta ahora?", "¡La bolita azul, la de Coco!", "pipo")):
    GONE += [E(None, None, pause=0.5, do=[("scene", "gone", objs, mi, lab, cn)]),
             E(who, look, pause=1.2),
             E(other(who), "¡Cierra los ojitos!", pause=1.6, do=[("sa", 1)]),
             E(who, q, pause=3.0, do=[("sb", 1), ("qmark", 1)]),
             E(other(who), a, pause=1.0, do=[("qmark", 0), ("reveal", 1)])]

# ---------- repaso ----------
REV_IT = [("bolita", "BOLITAS", "¡Las bolitas de colores!"), ("campana", "CAMPANAS", "¡Las campanas: din, don!"), ("baston", "BASTONES", "¡Los bastones de caramelo!"),
          ("luces", "LUCES", "¡Las luces que brillan!"), ("estrella@yellow", "ESTRELLA", "¡La estrella, arriba de todo!"), ("regalo", "REGALOS", "¡Los regalos!"), ("abrazo", "ABRAZO", "¡Y un abrazo grande!")]
REVIEW = [E(None, None, pause=1.0, do=[("scene", "freview", [(s, n) for s, n, _ in REV_IT])], chap="Repaso: ¿qué pusimos en el árbol?"),
          E("tula", "¡Repasemos! ¿Te acuerdas de todo? Dilo conmigo.", pause=0.6)]
for i, (_, _, line) in enumerate(REV_IT, 1):
    REVIEW.append(E("tula" if i % 2 else "pipo", line, pause=1.3, do=[("rpop", i)]))
REVIEW.append(E("pipo", "¡Bravo! ¡Qué buena memoria tienes!", pause=1.6, do=[("confetti", 1)]))

OUTRO = [
    E(None, None, pause=0.6, do=[("scene", "tree", ALL + ["luces", "estrella"], None,
                                  [("regalo", "red", 800, 775, 130, 0, None), ("regalo", "purple", 1225, 775, 130, 0, None), ("regalo", "blue", 1345, 785, 100, 0, None), ("pato", None, 640, 440, 220, 0, None)],
                                  [(0, "¡QUÉ LINDO QUEDÓ!", "yellow")])], chap="Nuestro árbol y despedida"),
    E("pipo", "¡Mira nuestro árbol! ¡Lo decoramos entre todos!", pause=0.8),
    E("tula", "Y recuerda lo que aprendió Coco: si te equivocas, no pasa nada. ¡Lo intentas otra vez!", pause=0.8, do=[("confetti", 1)]),
    E("pipo", "Amiguito, ¿qué adorno te gustó más a ti?", pause=3.0, do=[("scene", "bye")]),
    E("tula", "¡A mí me gustó la estrella! Nos vemos en el próximo video. ¡Adiós!"),
    E("pipo", "¡Chau, chau, amiguitos! ¡Felices fiestas!", pause=0.8),
    E(None, None, pause=8.0, do=[("scene", "end")]),
]

def build():
    ev = list(INTRO) + BALLS + COCO + BELLS + CANES
    ev += dance("pipo", "¡Hagamos una pausa para bailar! Mueve los brazos como una campana… gira como una bolita… ¡y salta, salta, salta!", "Pausa para bailar")
    ev += LIGHTS + STAR + GIFTS
    ev += dance("tula", "¡A bailar otra vez! Brilla con tus manos como las luces… ¡y estírate alto, alto, como el árbol!", "¡A bailar otra vez!")
    ev += QUIZ + SIZE + ODD + GONE + REVIEW + OUTRO
    return ev

if __name__ == "__main__":
    ev = build(); words = sum(len(e["text"].split()) for e in ev if e["text"])
    print(len(ev), "eventos,", words, "palabras,", round(sum(e["pause"] for e in ev), 1), "s de pausas")
