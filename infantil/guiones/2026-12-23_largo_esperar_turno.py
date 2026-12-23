# Episodio infantil: "¡Espero mi turno! con Tula y Pipo" (largo, 2026-12-23) — cuento corto con valores: esperar el turno, la fila (primero, segundo, tercero)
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
TITLE = ("¡ESPERO", "MI TURNO!")
THUMB = {"lines": ("¡ESPERO", "MI TURNO!"), "objs": ["columpiop", "reloj", "tobogan"], "x": (890, 1330), "y": 640, "sizes": [290, 190, 260]}

def E(who=None, text=None, pause=0.35, do=None, chap=None):
    e = dict(who=who, text=text, pause=pause, do=do or [])
    if chap: e["chap"] = chap
    return e

def other(w): return "tula" if w == "pipo" else "pipo"

# ---------- el parque (pantalla horizontal 1920x1080) ----------
PX, PY = 1010, 300            # de donde cuelga la hamaca del columpio
ARBOL = ("arbol", None, 600, 420, 360, 0, None)
def COLUMPIO(show=0): return [("columpio", None, PX, 470, 460, show, None), ("hamaca", None, PX, PY, 640, show, None)]
def EN_COLUMPIO(sk, show=0, hide=None): return (sk + "~232", None, PX, PY, 165, show, hide)
TOB = ("tobogan", None, 1230, 450, 430, 0, None)
LINE_X = (975, 845, 715)      # 1.º (junto a la escalera), 2.º, 3.º
SLIDE_END = (1400, 585)
def in_line(sks, show=(0, 0, 0), hide=(None, None, None)):
    out = []
    for k, sk in enumerate(sks):
        out += [(sk, None, LINE_X[k], 600, 150, show[k], hide[k]), ("ord_%d" % (k + 1), None, LINE_X[k], 468, 100, show[k], hide[k])]
    return out

INTRO = [
    E(None, None, pause=4.5, do=[("scene", "title")], chap="Hola, Tula y Pipo"),
    E("tula", "¡Hola, amiguitos! Soy Tula, la tortuga.", do=[("scene", "hello")]),
    E("pipo", "¡Y yo soy Pipo, el pajarito! ¡Pío, pío!"),
    E("pipo", "Tula, hoy fuimos al parque. ¿Me cuentas un cuento del parque?", pause=0.5),
    E("tula", "¡Claro! El cuento de hoy se llama: el columpio de Coco.", pause=0.6,
      do=[("scene", "card", "¡UN CUENTO!", "pink", ["columpio", "reloj", "pato"])]),
    E("pipo", "¡Qué lindo! ¿Y de qué se trata?"),
    E("tula", "De algo muy importante: ¡aprender a esperar nuestro turno!", pause=0.5),
    E("pipo", "¡Esperar el turno! Siéntate cómodo, amiguito. ¡El cuento va a empezar!", pause=0.8),
]

# ---------- el cuento ----------
S1 = [E(None, None, pause=0.8, do=[("scene", "story", "parque", [ARBOL] + COLUMPIO() + [EN_COLUMPIO("pato"), ("caratriste", None, 1250, 330, 140, 3, None)],
                                    [(0, "HABÍA UNA VEZ…", "yellow"), (1, "¡CUAC, CUAC!", "orange"), (2, "¡BÁJATE!", "red"), (3, "COCO ESTÁ TRISTE", "cyan")])],
        chap="El cuento: el columpio de Coco"),
      E("tula", "Había una vez, en un parque muy bonito, un columpio amarillo.", pause=0.5),
      E("tula", "En el columpio estaba Coco, el patito. ¡Subía alto, muy alto!", pause=0.5),
      E("pipo", "Di como el patito: ¡cuac, cuac!", pause=2.0, do=[("pop", 1)]),
      E("tula", "Entonces llegó Pipo, volando, con muchas ganas de columpiarse.", pause=0.5),
      E("pipo", "¡Yo quiero el columpio! ¡Bájate, Coco! ¡Ahora me toca a mí!", pause=0.7, do=[("pop", 2)]),
      E("tula", "Coco se asustó un poquito… y se puso triste.", pause=0.7, do=[("pop", 3)]),
      E("tula", "Amiguito, ¿está bien gritar para que el otro se baje del columpio?", pause=3.0, do=[("qmark", 1)]),
      E("pipo", "No… no está bien. Coco llegó primero.", pause=0.7, do=[("qmark", 0)]),
      ]

S2 = [E(None, None, pause=0.8, do=[("scene", "story", "parque", COLUMPIO() + [EN_COLUMPIO("pato"), ("reloj", None, 640, 500, 230, 1, None)],
                                    [(0, "¿Y AHORA?", "yellow"), (1, "¡ESPERO MI TURNO!", "pink")])],
        chap="¿Qué es esperar el turno?"),
      E("tula", "Pipo, cuando alguien llegó primero, tenemos que esperar nuestro turno.", pause=0.5),
      E("pipo", "¿Esperar? ¿Y qué es el turno?", pause=0.6),
      E("tula", "El turno es cuando te toca a ti. Primero le toca a Coco… ¡y después te toca a ti!", pause=0.7, do=[("pop", 1)]),
      E("pipo", "¡Pero esperar es difícil! ¿Qué puedo hacer mientras espero?", pause=0.6),
      E("tula", "¡Podemos contar! Cuando esperamos, contamos despacito hasta diez.", pause=0.8),
      ]

COUNT = [E(None, None, pause=0.6, do=[("scene", "count", 10, "flor")], chap="Contamos hasta diez mientras esperamos"),
         E("pipo", "¡Mira cuántas flores hay en el parque! Cuenta conmigo con tu dedito.", pause=0.6)]
for i in range(1, 11):
    COUNT.append(E("tula" if i % 2 else "pipo", "¡" + WORDS[i].capitalize() + "!", pause=0.6, do=[("pop", i)]))
COUNT += [E("tula", "¡Diez! ¡Diez flores! Y mientras contábamos… ¡ya pasó el tiempo de esperar!", pause=0.8, do=[("numeral", 10)])]

S3 = [E(None, None, pause=0.8, do=[("scene", "story", "parque", COLUMPIO() + [EN_COLUMPIO("pato", 0, 1), ("pato", None, 790, 600, 170, 1, None),
                                                                             EN_COLUMPIO("pipo", 2), ("carafeliz", None, 560, 420, 130, 4, None)],
                                    [(0, "¡YA TERMINÉ!", "yellow"), (2, "¡TE TOCA, PIPO!", "green"), (3, "¡GRACIAS, COCO!", "pink"), (4, "¡AMIGOS!", "yellow")])],
        chap="¡Te toca, Pipo!"),
      E("tula", "Coco terminó de columpiarse y se bajó despacito.", pause=0.6, do=[("pop", 1)]),
      E("tula", "Y Coco le dijo: ¡Pipo, ahora te toca a ti! ¡Cuac!", pause=0.6),
      E("pipo", "¡Bien! ¡Me toca a mí! ¡Qué alto! ¡Qué divertido!", pause=0.8, do=[("pop", 2)]),
      E("tula", "Amiguito, ¿qué le dice Pipo a Coco? ¿Qué palabra mágica?", pause=3.0, do=[("qmark", 1)]),
      E("pipo", "¡Gracias! ¡Gracias, Coco!", pause=0.6, do=[("qmark", 0), ("pop", 3)]),
      E("pipo", "Y también… perdón, Coco. No debí gritarte.", pause=0.7),
      E("tula", "Coco sonrió y dijo: ¡no pasa nada, Pipo! ¡Somos amigos!", pause=0.6, do=[("pop", 4)]),
      E("tula", "Cuando esperamos nuestro turno, todos podemos jugar felices.", pause=1.2, do=[("confetti", 1)]),
      ]

def dance(intro_who, intro, chap, p=14.0):
    return [E(None, None, pause=0.6, do=[("scene", "dance")], chap=chap), E(intro_who, intro, pause=p, do=[("dancing", 1)])]

# ---------- la fila del tobogán ----------
S4 = [E(None, None, pause=0.8, do=[("scene", "story", "parque",
                                    [TOB] + in_line(["gato", "pato", "pipo"], show=(1, 2, 3), hide=(5, 6, 7)) +
                                    [("gato", None, SLIDE_END[0], SLIDE_END[1], 150, 5, 6), ("pato", None, SLIDE_END[0], SLIDE_END[1], 150, 6, 7),
                                     ("pipo", None, SLIDE_END[0], SLIDE_END[1], 150, 7, None)],
                                    [(0, "¡EL TOBOGÁN!", "orange"), (1, "¡UNA FILA!", "cyan"), (5, "¡PRIMERO, MIMÍ!", "red"),
                                     (6, "¡SEGUNDO, COCO!", "orange"), (7, "¡TERCERO, PIPO!", "green")])],
        chap="La fila del tobogán: primero, segundo, tercero"),
      E("tula", "Al otro día, los amigos fueron a jugar al tobogán.", pause=0.5),
      E("tula", "Para subir, hicieron una fila. En una fila nos ponemos uno detrás del otro.", pause=0.5),
      E("tula", "Primero llegó Mimí, la gatita. ¡Miau! Mimí es la número uno.", pause=0.6, do=[("pop", 1)]),
      E("tula", "Después llegó Coco, el patito. Coco es el número dos.", pause=0.6, do=[("pop", 2)]),
      E("tula", "Y al final llegó Pipo. Pipo es el número tres.", pause=0.6, do=[("pop", 3)]),
      E("pipo", "¡Esta vez no grito! Espero mi turno en la fila, tranquilito.", pause=0.7),
      E("tula", "Amiguito, ¿quién va primero en la fila?", pause=3.2, do=[("qmark", 1)]),
      E("pipo", "¡Mimí! ¡Mimí va primero! ¡Allá va por el tobogán!", pause=0.8, do=[("qmark", 0), ("pop", 5)]),
      E("tula", "¿Y quién sigue ahora? ¿Quién es el segundo?", pause=3.0, do=[("qmark", 1)]),
      E("pipo", "¡Coco! ¡Coco es el segundo! ¡Cuac!", pause=0.8, do=[("qmark", 0), ("pop", 6)]),
      E("tula", "¿Y ahora, a quién le toca?", pause=2.8, do=[("qmark", 1)]),
      E("pipo", "¡A mí! ¡Soy el tercero! ¡Allá voy!", pause=0.8, do=[("qmark", 0), ("pop", 7)]),
      E("tula", "Primero, segundo y tercero. ¡En fila, todos pueden jugar!", pause=1.2, do=[("confetti", 1)]),
      ]

WORDS_T = [E(None, None, pause=0.6, do=[("scene", "cmd", [("¿PUEDO JUGAR?", "cyan", None), ("¡TE TOCA!", "green", None),
                                                            ("¡GRACIAS!", "pink", None), ("¡PERDÓN!", "orange", None)], "PALABRAS MÁGICAS")],
             chap="Las palabras de los turnos"),
           E("tula", "Para jugar por turnos, hay unas palabras mágicas. ¡Repítelas con nosotros!", pause=0.6),
           E("pipo", "Cuando quieres jugar con otros, preguntas: ¿puedo jugar? Dilo tú: ¿puedo jugar?", pause=2.4, do=[("rpop", 1)]),
           E("tula", "Cuando terminas, le dices a tu amigo: ¡te toca! Dilo conmigo: ¡te toca!", pause=2.4, do=[("rpop", 2)]),
           E("pipo", "Cuando alguien te da el turno, dices: ¡gracias! Dilo fuerte: ¡gracias!", pause=2.4, do=[("rpop", 3)]),
           E("tula", "Y si te equivocas, como Pipo, dices: ¡perdón! Dilo tú: ¡perdón!", pause=2.4, do=[("rpop", 4)]),
           E("pipo", "¡Muy bien! ¡Ya sabes las palabras de los turnos!", pause=1.0, do=[("confetti", 1)])]

# ---------- juegos ----------
FILA = [E(None, None, pause=1.0, do=[("scene", "card", "¿QUIÉN VA PRIMERO?", "yellow", ["ord_1", "ord_2", "ord_3"])], chap="Juego: ¿quién va primero?"),
        E("pipo", "¡A jugar! Mira la fila del tobogán y dinos quién es quién.", pause=0.6)]
for sks, ans, q, a, who in ((["perro", "conejo", "rana"], 0, "¿Quién va primero en la fila? ¿Quién es el número uno?", "¡El perrito! ¡Guau, guau! El perrito va primero.", "tula"),
                            (["oveja", "cerdo", "gallina"], 1, "¿Quién es el número dos? ¿Quién va en el medio?", "¡El cerdito! ¡Oinc, oinc! Es el número dos.", "pipo"),
                            (["vaca", "caballo", "rana"], 2, "¿Quién va al final de la fila? ¿Quién es el tercero?", "¡La ranita! ¡Croac, croac! Es la número tres.", "tula")):
    FILA += [E(None, None, pause=0.6, do=[("scene", "story", "parque", [TOB] + in_line(sks) + [("estrella", None, LINE_X[ans], 370, 110, 1, None)],
                                           [(0, "¿QUIÉN ES?", "yellow"), (1, "¡NÚMERO %d!" % (ans + 1), ["red", "orange", "green"][ans])])]),
             E(who, q, pause=3.4, do=[("qmark", 1)]),
             E(other(who), a, pause=1.0, do=[("qmark", 0), ("pop", 1)])]

SEQ = [E(None, None, pause=1.0, do=[("scene", "card", "¿A QUIÉN LE TOCA?", "cyan")], chap="Juego: ¿a quién le toca?"),
       E("tula", "Los amigos juegan a la pelota por turnos: una vez uno, una vez el otro. ¿A quién le toca ahora?", pause=0.6)]
for items, lab, cn, look, a, who in (
        ([("pato", None), ("gato", None), ("pato", None), ("gato", None), ("pato", None), ("gato", None)], "¡A MIMÍ!", "orange",
         "Coco, Mimí, Coco, Mimí, Coco…", "¡A Mimí! ¡Le toca a Mimí, la gatita!", "pipo"),
        ([("perro", None), ("conejo", None), ("rana", None), ("perro", None), ("conejo", None), ("rana", None)], "¡A LA RANITA!", "green",
         "Perrito, conejito, ranita, perrito, conejito…", "¡A la ranita! ¡Croac, croac!", "tula")):
    SEQ += [E(None, None, pause=0.6, do=[("scene", "seq", items, len(items) - 1, lab, cn)]),
            E(who, look, pause=0.5, do=[("qmark", 1)]),
            E(who, "¿A quién le toca ahora?", pause=3.0),
            E(other(who), a, pause=1.0, do=[("qmark", 0), ("reveal", 1)])]

WAIT = [E(None, None, pause=0.6, do=[("scene", "cmd", [("¡ESPERA…!", "cyan", None), ("¡YA! ¡SALTA!", "green", "up"), ("¡ESPERA…!", "blue", None),
                                                         ("¡YA! ¡APLAUDE!", "orange", None), ("¡ESPERA…!", "purple", None), ("¡YA! ¡ARRIBA!", "pink", "up")], "¡ESPERA… YA!")],
          chap="Juego: ¡espera… ya!"),
        E("pipo", "¡Un juego para practicar! Cuando decimos espera, te quedas quieto como una estatua. ¡Y cuando decimos ya, te mueves!", pause=0.8),
        E("tula", "¡Espera! Quieto, quietito, como una estatua…", pause=2.6, do=[("rpop", 1)]),
        E("pipo", "¡Ya! ¡Salta, salta, salta!", pause=2.6, do=[("rpop", 2)]),
        E("tula", "¡Espera! Shhh… quietito…", pause=3.0, do=[("rpop", 3)]),
        E("pipo", "¡Ya! ¡Aplaude fuerte!", pause=2.6, do=[("rpop", 4)]),
        E("tula", "¡Espera! Un poquito más… un poquito más…", pause=3.4, do=[("rpop", 5)]),
        E("pipo", "¡Ya! ¡Brazos arriba y salta!", pause=2.6, do=[("rpop", 6)]),
        E("tula", "¡Bravo! ¡Sabes esperar muy bien!", pause=1.0, do=[("confetti", 1)])]

QUIZ = [E(None, None, pause=1.0, do=[("scene", "card", "¿CUÁNTOS HAY?", "orange")], chap="Juego: ¿cuántos esperan en la fila?"),
        E("tula", "¡Ahora a contar! ¿Cuántos amigos esperan su turno? Cuenta con tu dedito.", pause=0.5)]
for n, ok, q, a, who in ((4, "pato", "Los patitos hicieron una fila para el columpio. ¿Cuántos patitos hay?", "¡Cuatro! ¡Cuatro patitos! ¡Cuac, cuac!", "pipo"),
                         (3, "conejo", "Los conejitos esperan para el tobogán. ¿Cuántos conejitos hay?", "¡Tres! ¡Tres conejitos!", "tula"),
                         (5, "pelota", "Y cada amigo trajo su pelota. ¿Cuántas pelotas hay?", "¡Cinco! ¡Cinco pelotas para jugar por turnos!", "pipo")):
    QUIZ += [E(None, None, pause=0.6, do=[("scene", "quiz", n, ok)]),
             E(who, q, pause=3.6, do=[("qmark", 1), ("popall", 1)]),
             E(other(who), a, pause=0.9, do=[("qmark", 0), ("numeral", n)])]

GONE = [E(None, None, pause=1.0, do=[("scene", "card", "¿QUÉ FALTA?", "purple")], chap="Juego: ¿qué falta en el parque?"),
        E("pipo", "¡Un juego de memoria! Mira bien el parque… cierra los ojitos… ¿y qué falta?", pause=0.6)]
for objs, mi, lab, cn, look, a, who in (([("columpiop", None), ("tobogan", None), ("pelota", None), ("arbol", None)], 1, "¡EL TOBOGÁN!", "yellow",
                                         "Mira bien: el columpio, el tobogán, la pelota y el árbol.", "¡El tobogán! ¡Falta el tobogán!", "pipo"),
                                        ([("flor", None), ("reloj", None), ("columpiop", None), ("pelota", None)], 3, "¡LA PELOTA!", "blue",
                                         "Otra vez: la flor, el reloj de arena, el columpio y la pelota.", "¡La pelota! ¡Falta la pelota!", "tula")):
    GONE += [E(None, None, pause=0.5, do=[("scene", "gone", objs, mi, lab, cn)]),
             E(who, look, pause=1.2),
             E(other(who), "¡Cierra los ojitos!", pause=1.6, do=[("sa", 1)]),
             E(who, "¿Qué falta?", pause=3.0, do=[("sb", 1), ("qmark", 1)]),
             E(other(who), a, pause=1.0, do=[("qmark", 0), ("reveal", 1)])]

OKG = [E(None, None, pause=1.0, do=[("scene", "card", "¿ESTÁ BIEN?", "green")], chap="Juego: ¿está bien o no está bien?"),
       E("tula", "¡Último juego! Te contamos algo y tú nos dices: ¿está bien o no está bien?", pause=0.5)]
for side, lab, cn, q, a, extra, who in (
        ("B", "¡ASÍ NO!", "blue", "Toto, el perrito, empuja a todos para pasar primero en la fila. ¿Está bien?", "¡No! Así no, Toto.", "Hay que esperar en la fila, sin empujar.", "tula"),
        ("A", "¡MUY BIEN!", "yellow", "Mimí espera su turno en la fila, tranquilita, contando hasta diez. ¿Está bien?", "¡Sí! ¡Muy bien, Mimí!", "¡Contar ayuda a esperar!", "pipo"),
        ("A", "¡MUY BIEN!", "yellow", "Coco terminó en el columpio y le dice a su amigo: ¡te toca! ¿Está bien?", "¡Sí! ¡Qué buen amigo es Coco!", "¡Así todos juegan!", "tula")):
    OKG += [E(None, None, pause=0.6, do=[("scene", "opp1", "cara", side, lab, cn, "¿ESTÁ BIEN?")]),
            E(who, q, pause=3.2, do=[("qmark", 1)]),
            E(other(who), a, pause=0.5, do=[("qmark", 0), ("reveal", 1)]),
            E(who, extra, pause=1.0)]

# ---------- repaso del cuento ----------
REVIEW = [E(None, None, pause=0.8, do=[("scene", "story", "parque",
                                        COLUMPIO() + [EN_COLUMPIO("pato"), ("caratriste", None, 1250, 330, 140, 2, 4), ("reloj", None, 640, 500, 210, 3, None),
                                                      ("carafeliz", None, 1250, 330, 140, 4, None)],
                                        [(0, "¿TE ACUERDAS?", "yellow"), (1, "PIPO GRITÓ", "red"), (2, "COCO, TRISTE", "cyan"),
                                         (3, "¡ESPERAR EL TURNO!", "pink"), (4, "¡TODOS FELICES!", "yellow")])],
            chap="Repaso del cuento"),
          E("tula", "¡Repasemos el cuento! ¿Quién estaba en el columpio al principio?", pause=3.0, do=[("qmark", 1)]),
          E("pipo", "¡Coco, el patito! ¡Cuac, cuac!", pause=0.6, do=[("qmark", 0)]),
          E("tula", "Pipo llegó y gritó: ¡bájate! ¿Y cómo se sintió Coco?", pause=2.8, do=[("pop", 1), ("qmark", 1)]),
          E("pipo", "Triste. Coco se puso triste.", pause=0.6, do=[("qmark", 0), ("pop", 2)]),
          E("tula", "¿Y qué aprendió Pipo?", pause=2.8, do=[("qmark", 1)]),
          E("pipo", "¡A esperar mi turno! Primero Coco y después yo. ¡Y mientras espero, cuento hasta diez!", pause=0.6, do=[("qmark", 0), ("pop", 3)]),
          E("tula", "Y en el tobogán, ¿qué hicieron los amigos?", pause=2.8, do=[("qmark", 1)]),
          E("pipo", "¡Una fila! Primero, segundo y tercero. ¡Y todos jugaron!", pause=0.6, do=[("qmark", 0), ("pop", 4)]),
          E("tula", "¡Bravo! Recuerda: esperar tu turno es ser un buen amigo.", pause=2.4, do=[("confetti", 1)])]

OUTRO = [
    E(None, None, pause=0.6, do=[("scene", "bye")], chap="Despedida"),
    E("pipo", "¡Lo hiciste muy, muy bien, amiguito!"),
    E("tula", "Hoy aprendimos a esperar nuestro turno: en el columpio, en el tobogán y en la fila.", pause=0.6),
    E("pipo", "Y cuando esperar es difícil, ¿qué podemos hacer? ¡Contar hasta diez!", pause=2.0),
    E("tula", "La próxima vez que vayas al parque, espera tu turno como Pipo. ¿Lo vas a hacer?", pause=2.4),
    E("tula", "Nos vemos en el próximo cuento. ¡Adiós!"),
    E("pipo", "¡Chau, chau! ¡Pío, pío!", pause=1.0),
    E(None, None, pause=8.0, do=[("scene", "end")]),
]

def build():
    ev = list(INTRO) + S1 + S2 + COUNT + S3
    ev += dance("pipo", "¡Qué lindo cuento! ¡Pausa para bailar! Muévete como en el columpio: para adelante… para atrás… ¡y otra vez!", "Pausa para bailar")
    ev += S4 + WORDS_T + FILA + SEQ
    ev += dance("tula", "¡Muy bien! ¡A bailar otra vez! Ahora le toca a Pipo… ¡y ahora te toca a ti! ¡Baila, baila!", "¡A bailar por turnos!")
    ev += WAIT + QUIZ + GONE + OKG + REVIEW + OUTRO
    return ev

if __name__ == "__main__":
    ev = build(); words = sum(len(e["text"].split()) for e in ev if e["text"])
    print(len(ev), "eventos,", words, "palabras,", round(sum(e["pause"] for e in ev), 1), "s de pausas")
