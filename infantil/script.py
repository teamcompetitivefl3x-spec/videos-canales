# Episodio infantil: "¡Animales salvajes y sus sonidos con Tula y Pipo!" (largo, 2026-12-01) — safari: león, mono, elefante, serpiente, loro, jirafa y cocodrilo
# Cada evento: who (tula/pipo/None), text, pause (silencio después, en s), do (acciones visuales), chap (capítulo opcional)
# Acción extra de audio: ("hiss", 1) = siseo de serpiente al terminar la frase (kids_audio.py)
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
TITLE = ("¡ANIMALES", "SALVAJES!")
THUMB = {"lines": ("¡ANIMALES", "SALVAJES!"), "objs": ["leon", "elefantito", "mono"], "x": (800, 1330), "y": 640, "size": 260}

def E(who=None, text=None, pause=0.35, do=None, chap=None):
    e = dict(who=who, text=text, pause=pause, do=do or [])
    if chap: e["chap"] = chap
    return e

def other(w): return "tula" if w == "pipo" else "pipo"

INTRO = [
    E(None, None, pause=4.5, do=[("scene", "title")], chap="Hola, Tula y Pipo"),
    E("tula", "¡Hola, amiguitos! Soy Tula, la tortuga.", do=[("scene", "hello")]),
    E("pipo", "¡Y yo soy Pipo, el pajarito! ¡Pío, pío!"),
    E("pipo", "Tula, ¿adónde vamos hoy?"),
    E("tula", "¡Hoy nos vamos de safari! Vamos a conocer animales salvajes.", pause=0.6,
      do=[("scene", "card", "¡DE SAFARI!", "orange", ["palmera", "leon", "palmera"])]),
    E("pipo", "¿Animales salvajes? ¿Y dónde viven?"),
    E("tula", "Algunos viven en la selva, llena de árboles. Y otros, en la sabana, un campo grande y calentito.", pause=0.5),
    E("pipo", "¡Cada animal hace un sonido diferente! ¿Nos ayudas a adivinar quién es?", pause=0.5),
    E("tula", "¡Ponte tu sombrero de explorador y abre bien los oídos! ¡Vamos!", pause=0.8),
]

# Cada animal: (sonido en pantalla, NOMBRE, pregunta, respuesta, dato, invitación, extra|None, acciones de la pregunta)
A = {
    "leon": ("¡GRAU!", "¡EL LEÓN!", "Escucha… ¡Grau, grau! ¿Quién hace grau?", "¡El león! ¡El león ruge: grau, grau!",
             "El león tiene una melena grande y peluda. ¡Y le encanta dormir la siesta!",
             "¡Ahora tú! Pon tus manos como garras y ruge fuerte: ¡grau!", "¡Más fuerte, más fuerte! ¡Grau, grau!", []),
    "mono": ("¡U, U, A, A!", "¡EL MONO!", "Escucha… ¡U, u, a, a! ¿Quién hace así?", "¡El mono! ¡El mono hace: u, u, a, a!",
             "El mono salta de rama en rama, ¡y le encanta comer frutas!",
             "¡Ráscate la cabeza como un monito y di: u, u, a, a!", None, []),
    "elefantito": ("¡PRUUU!", "¡EL ELEFANTE!", "Escucha… ¡Pruuu, pruuu! ¿Quién hace pruuu?", "¡El elefante! ¡Hace pruuu con su trompa!",
                   "El elefante es enorme y tiene una trompa larguísima. ¡Con la trompa toma agua y se da una ducha!",
                   "Haz una trompa con tu brazo y di: ¡pruuu, pruuu!", "¡Otra vez! ¡Pruuu!", []),
    "serpiente": ("¡SSSS!", "¡LA SERPIENTE!", "Escucha bien… ¿quién hace así?", "¡La serpiente! ¡La serpiente hace ese ruidito con su lengua!",
                  "La serpiente no tiene patas. ¡Se mueve arrastrándose en zigzag!",
                  "Mueve tu mano como una serpiente, zigzag, zigzag… ¡y haz como ella!", None, [("hiss", 1)]),
    "loro": ("¡CRA, CRA!", "¡EL LORO!", "Escucha… ¡Cra, cra! ¡Hola, hola! ¿Quién habla así?", "¡El loro! ¡El loro dice cra, cra!",
             "El loro tiene plumas de muchos colores. ¡Y algunos loros aprenden a decir palabras!",
             "¡Habla como un lorito! Di: ¡hola, hola!", None, []),
    "jirafa": ("¡CHIST!", "¡LA JIRAFA!", "Este animal es muy calladito, casi no hace ruido. ¡Pero tiene un cuello larguísimo! ¿Quién es?",
               "¡La jirafa! ¡Es la más alta de todos!",
               "La jirafa es el animal más alto del mundo. Con su cuello largo come las hojitas de los árboles altos.",
               "Estírate muy alto, alto, como la jirafa. ¡Y ahora, silencio! ¡Chist!", None, []),
    "cocodrilo": ("¡ÑAC, ÑAC!", "¡EL COCODRILO!", "Escucha… ¡Ñac, ñac! ¿Quién cierra la boca así?", "¡El cocodrilo! ¡Ñac, ñac!",
                  "El cocodrilo vive en el río y tiene muchos dientes. ¡Nada despacito, con los ojitos afuera del agua!",
                  "Abre y cierra los brazos como una boca grande: ¡ñac, ñac!", "¡Otra vez! ¡Ñac, ñac, ñac!", []),
}
ORDER1 = [("leon", "tula"), ("mono", "pipo"), ("elefantito", "tula"), ("serpiente", "pipo")]
ORDER2 = [("loro", "tula"), ("jirafa", "pipo"), ("cocodrilo", "tula")]

def animal_segment(ak, who, chap=None):
    snd, name, q, a, fact, imit, extra, qdo = A[ak]; o = other(who)
    seg = [E(None, None, pause=0.6, do=[("scene", "animal", ak, snd, name)], chap=chap),
           E(who, q, pause=3.0 if not qdo else 3.6, do=[("qmark", 1)] + qdo),
           E(o, a, pause=0.8, do=[("qmark", 0), ("reveal", 1)]),
           E(who, fact, pause=0.6),
           E(o, imit, pause=2.6 if ak != "serpiente" else 1.0, do=[("hiss", 1)] if ak == "serpiente" else [])]
    if ak == "serpiente": seg.append(E(None, None, pause=1.4))
    if extra: seg.append(E(who, extra, pause=2.2))
    return seg

def dance(intro_who, intro, chap):
    return [E(None, None, pause=0.6, do=[("scene", "dance")], chap=chap), E(intro_who, intro, pause=15.0, do=[("dancing", 1)])]

MID = [E("pipo", "¡Uf, cuántos animales salvajes! Pero el safari sigue…", pause=0.5),
       E("tula", "Antes, ¡movamos el cuerpo!", pause=0.4)]

# ¡Muévete como los animales! (juego con el cuerpo)
MOVE = [E(None, None, pause=0.6, do=[("scene", "cmd", [("¡SALTA!", "brown", "up"), ("¡ESTÍRATE!", "yellow", "up"), ("¡PISA FUERTE!", "blue", "down"),
                                                     ("¡ZIGZAG!", "green", None), ("¡RUGE!", "orange", None)], "¡MUÉVETE!")],
           chap="Juego: muévete como los animales"),
        E("tula", "¡Juego de exploradores! Párate, porque vamos a movernos como los animales.", pause=1.0),
        E("pipo", "¡Salta como el mono! ¡Salta, salta, salta! ¡U, u, a, a!", pause=3.0, do=[("rpop", 1)]),
        E("tula", "¡Estírate como la jirafa! Brazos arriba, bien alto… ¡más alto!", pause=3.0, do=[("rpop", 2)]),
        E("pipo", "¡Pisa fuerte como el elefante! ¡Pum, pum, pum!", pause=3.0, do=[("rpop", 3)]),
        E("tula", "¡Muévete como la serpiente! Zigzag, zigzag…", pause=2.6, do=[("rpop", 4)]),
        E("pipo", "¡Y ahora ruge como el león! Uno, dos, tres… ¡grau!", pause=2.6, do=[("rpop", 5)]),
        E("tula", "¡Bravo! ¡Eres un gran explorador!", pause=1.0, do=[("confetti", 1)])]

# ¿Cuántos hay?
QUIZ = [E(None, None, pause=1.0, do=[("scene", "card", "¿CUÁNTOS HAY?", "cyan")], chap="Juego: ¿cuántos hay?"),
        E("pipo", "¡A contar! Te muestro animales y tú me dices cuántos hay.", pause=0.5),
        E("tula", "¡Cuenta con tu dedito, uno por uno!", pause=0.6)]
for n, ak, pl, fem, who in ((3, "mono", "monos", False, "tula"), (5, "loro", "loros", False, "pipo"),
                            (2, "elefantito", "elefantes", False, "tula"), (4, "jirafa", "jirafas", True, "pipo"),
                            (3, "cocodrilo", "cocodrilos", False, "tula")):
    QUIZ += [E(None, None, pause=0.6, do=[("scene", "quiz", n, ak)]),
             E(who, f"¿{'Cuántas' if fem else 'Cuántos'} {pl} hay?", pause=3.6, do=[("qmark", 1), ("popall", 1)]),
             E(other(who), f"¡{WORDS[n].capitalize()}! ¡Hay {WORDS[n]} {pl}!", pause=0.9, do=[("qmark", 0), ("numeral", n)])]
QUIZ.append(E("tula", "¡Muy bien! ¡Cuentas como un explorador de verdad!", pause=0.6))

# ¿Quién se escondió? (memoria)
GONE = [E(None, None, pause=1.0, do=[("scene", "card", "¿QUIÉN SE ESCONDIÓ?", "purple")], chap="Juego: ¿quién se escondió?"),
        E("pipo", "¡Los animales quieren jugar a las escondidas! Mira bien y recuerda quién está.", pause=0.6)]
for objs, mi, lab, cn, who, look, q, a in (
        ([("leon", None), ("mono", None), ("elefantito", None)], 1, "¡EL MONO!", "brown", "tula",
         "Mira: león, mono y elefante.", "¡Ábrelos! ¿Quién se escondió?", "¡El mono! ¡U, u, a, a!"),
        ([("jirafa", None), ("loro", None), ("serpiente", None), ("cocodrilo", None)], 3, "¡EL COCODRILO!", "green", "pipo",
         "Ahora son cuatro: jirafa, loro, serpiente y cocodrilo.", "¡Ábrelos! ¿Quién falta?", "¡El cocodrilo! ¡Ñac, ñac!"),
        ([("elefantito", None), ("leon", None), ("loro", None), ("jirafa", None)], 0, "¡EL ELEFANTE!", "blue", "tula",
         "¡El más difícil! Elefante, león, loro y jirafa.", "¡Ábrelos! ¿Quién se escondió esta vez?", "¡El elefante! ¡Pruuu!")):
    o = other(who)
    GONE += [E(None, None, pause=0.5, do=[("scene", "gone", objs, mi, lab, cn)]),
             E(who, look, pause=1.6),
             E(o, "¡Cierra los ojitos!", pause=1.6, do=[("sa", 1)]),
             E(who, q, pause=3.2, do=[("sb", 1), ("qmark", 1)]),
             E(o, a, pause=1.0, do=[("qmark", 0), ("reveal", 1)])]
GONE.append(E("pipo", "¡Qué buena memoria tienes!", pause=0.6))

# ¿Cuál es diferente?
ODD = [E(None, None, pause=1.0, do=[("scene", "card", "¿CUÁL ES DIFERENTE?", "yellow")], chap="Juego: ¿cuál es diferente?"),
       E("tula", "¡Último juego! Hay un animal que es diferente a los demás. ¡Búscalo!", pause=0.6)]
for items, oi, lab, cn, who, q, a in (
        ([("loro", None, 1.0), ("loro", None, 1.0), ("loro", None, 1.0), ("serpiente", None, 1.0)], 3, "¡LA SERPIENTE!", "green", "pipo",
         "Loro, loro, loro… ¿Cuál es diferente?", "¡La serpiente! Los demás son loros."),
        ([("mono", None, 1.0), ("mono", None, 1.0), ("leon", None, 1.0), ("mono", None, 1.0)], 2, "¡EL LEÓN!", "orange", "tula",
         "Mira bien. ¿Cuál es diferente?", "¡El león! Los demás son monitos."),
        ([("elefantito", None, 1.0), ("elefantito", None, 1.0), ("elefantito", None, 1.0), ("elefantito", None, 0.55)], 3, "¡EL PEQUEÑO!", "pink", "pipo",
         "Todos son elefantes… pero uno es diferente. ¿Cuál?", "¡El pequeñito! Es el bebé elefante.")):
    ODD += [E(None, None, pause=0.6, do=[("scene", "odd", items, oi, lab, cn)]),
            E(who, q, pause=3.4, do=[("qmark", 1)]),
            E(other(who), a, pause=1.0, do=[("qmark", 0), ("reveal", 1)])]

# Adivinanzas
ADIV = [E(None, None, pause=1.0, do=[("scene", "card", "¡ADIVINANZAS!", "pink")], chap="Adivinanzas del safari"),
        E("pipo", "¡Adivinanzas! Escucha las pistas y adivina quién es.", pause=0.6)]
for ak, name, q, a, who in (
        ("elefantito", "¡EL ELEFANTE!", "Tengo orejas enormes y una nariz muy, muy larga que se llama trompa. ¿Quién soy?", "¡El elefante!", "tula"),
        ("loro", "¡EL LORO!", "Tengo plumas de colores, vivo en los árboles y repito lo que dices. ¿Quién soy?", "¡El loro! ¡Cra, cra!", "pipo"),
        ("serpiente", "¡LA SERPIENTE!", "No tengo patas, soy muy larga y me muevo en zigzag. ¿Quién soy?", "¡La serpiente!", "tula"),
        ("mono", "¡EL MONO!", "Salto de rama en rama y me encantan los plátanos. ¿Quién soy?", "¡El mono! ¡U, u, a, a!", "pipo")):
    ADIV += [E(None, None, pause=0.6, do=[("scene", "animal", ak, "¿QUIÉN SOY?", name)]),
             E(who, q, pause=3.4, do=[("qmark", 1)]),
             E(other(who), a, pause=1.0, do=[("qmark", 0), ("reveal", 1)])]

# Repaso: el gran coro del safari
RITEMS = [("leon", "LEÓN"), ("mono", "MONO"), ("elefantito", "ELEFANTE"), ("serpiente", "SERPIENTE"),
          ("loro", "LORO"), ("jirafa", "JIRAFA"), ("cocodrilo", "COCODRILO")]
RSAID = {"leon": "¡Grau, grau!", "mono": "¡U, u, a, a!", "elefantito": "¡Pruuu, pruuu!", "serpiente": None,
         "loro": "¡Cra, cra!", "jirafa": "¡Chist! Calladita.", "cocodrilo": "¡Ñac, ñac!"}
RNAME = {"leon": "el león", "mono": "el mono", "elefantito": "el elefante", "serpiente": "la serpiente",
         "loro": "el loro", "jirafa": "la jirafa", "cocodrilo": "el cocodrilo"}
REVIEW = [E(None, None, pause=1.0, do=[("scene", "freview", RITEMS)], chap="Repaso: el coro del safari"),
          E("tula", "¡Ahora el gran coro del safari! Yo digo el animal y tú haces su sonido.", pause=0.8)]
for i, (ak, _) in enumerate(RITEMS, 1):
    who = "tula" if i % 2 else "pipo"; nm = RNAME[ak]
    REVIEW.append(E(who, "¡" + nm[0].upper() + nm[1:] + "!", pause=1.7, do=[("rpop", i)]))
    if RSAID[ak]: REVIEW.append(E(other(who), RSAID[ak], pause=0.5))
    else: REVIEW.append(E(None, None, pause=1.6, do=[("hiss", 1)]))
REVIEW += [E("pipo", "¡Qué concierto tan salvaje!", pause=0.6, do=[("confetti", 1)]),
           E("tula", "¡Bravo! ¡Ya conoces a los animales salvajes y sus sonidos!", pause=2.5)]

OUTRO = [
    E(None, None, pause=0.6, do=[("scene", "bye")], chap="Despedida"),
    E("tula", "¡Lo hiciste muy, muy bien, explorador!"),
    E("pipo", "¿Cuál es tu animal salvaje favorito? ¡El mío es el loro, porque también tiene plumas, como yo!", pause=2.5),
    E("tula", "Hoy, juega al safari con tu familia: uno imita un animal y los demás adivinan. ¡Adiós!"),
    E("pipo", "¡Chau, chau! ¡Pío, pío!", pause=1.0),
    E(None, None, pause=8.0, do=[("scene", "end")]),
]

def build():
    ev = list(INTRO)
    for i, (ak, who) in enumerate(ORDER1):
        ev += animal_segment(ak, who, "León, mono, elefante y serpiente" if i == 0 else None)
    ev += MID + dance("pipo", "¡Bailemos como los animales de la selva!", "Pausa para bailar")
    for i, (ak, who) in enumerate(ORDER2):
        ev += animal_segment(ak, who, "Loro, jirafa y cocodrilo" if i == 0 else None)
    ev += MOVE + QUIZ + GONE + dance("tula", "¡Muy bien! ¡A bailar otra vez, exploradores!", "¡A bailar otra vez!") + ODD + ADIV + REVIEW + OUTRO
    return ev

if __name__ == "__main__":
    ev = build(); words = sum(len(e["text"].split()) for e in ev if e["text"])
    print(len(ev), "eventos,", words, "palabras,", round(sum(e["pause"] for e in ev), 1), "s de pausas")
