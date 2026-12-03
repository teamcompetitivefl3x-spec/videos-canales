# Episodio infantil: "¡Las emociones con Tula y Pipo!" (largo, 2026-12-03) — feliz, triste, enojado, tranquilo, asustado y sorprendido + respirar para calmarse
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
TITLE = ("¡LAS", "EMOCIONES!")
THUMB = {"lines": ("¿CÓMO TE", "SIENTES?"), "objs": ["emo_feliz", "emo_triste", "emo_enojado", "emo_sorprendido"], "x": (800, 1350), "y": 615, "size": 235}

def E(who=None, text=None, pause=0.35, do=None, chap=None):
    e = dict(who=who, text=text, pause=pause, do=do or [])
    if chap: e["chap"] = chap
    return e

def other(w): return "tula" if w == "pipo" else "pipo"

INTRO = [
    E(None, None, pause=4.5, do=[("scene", "title")], chap="Hola, Tula y Pipo"),
    E("tula", "¡Hola, amiguitos! Soy Tula, la tortuga.", do=[("scene", "hello")]),
    E("pipo", "¡Y yo soy Pipo, el pajarito! ¡Pío, pío!"),
    E("pipo", "Tula, ¿qué vamos a aprender hoy?"),
    E("tula", "Hoy vamos a hablar de cómo nos sentimos. ¡Vamos a conocer las emociones!", pause=0.6,
      do=[("scene", "card", "¡LAS EMOCIONES!", "pink", ["emo_feliz", "emo_triste", "emo_sorprendido"])]),
    E("pipo", "¿Emociones? ¿Qué son las emociones?"),
    E("tula", "Son lo que sentimos por dentro. A veces estamos felices, a veces tristes… ¡y todo eso está bien!", pause=0.5),
    E("pipo", "¡Y la cara nos ayuda a mostrar lo que sentimos! ¿Me ayudas a descubrir cada emoción?", pause=0.6),
    E("tula", "¡Mira bien cada carita! ¡Vamos!", pause=0.8),
]

# Cada emoción: (sprite, BANNER, color, situaciones, pregunta, respuesta, descripción, [frases de situación (una por pop)], [cierre...])
EM = {
    "feliz": ("emo_feliz", "¡FELIZ!", "yellow", ["pastel", "pelota"],
              "Mira a este amiguito. ¿Cómo se siente?", "¡Feliz! ¡Está muy feliz!",
              "Cuando estamos felices, sonreímos bien grande… ¡y a veces hasta saltamos de alegría!",
              ["Yo me siento feliz en los cumpleaños, con pastel y velitas.", "Y yo, cuando juego a la pelota con mis amigos."],
              [("¿Y tú? ¿Qué te hace sentir feliz?", 3.2), ("¡Muéstrame tu cara feliz! ¡Una sonrisa bien grande!", 2.6), ("¡Qué linda sonrisa!", 0.6)]),
    "triste": ("emo_triste", "¡TRISTE!", "blue", ["helado_caido", "globo", "abrazo"],
               "Ahora mira a este amiguito. ¿Cómo se siente?", "Está triste. Mira, tiene una lagrimita.",
               "Cuando estamos tristes, la boquita va para abajo, y a veces lloramos. ¡Y está bien llorar!",
               ["Una vez se me cayó el helado al piso… y me sentí muy triste.", "Y yo me puse triste cuando se me voló mi globo rojo.",
                "Cuando estoy triste, me ayuda mucho un abrazo."],
               [("Pon cara triste, así… con la boquita para abajo.", 2.4), ("Y ahora, dale un abrazo a alguien que quieres. ¡Un abrazo apretadito!", 3.0)]),
    "enojado": ("emo_enojado", "¡ENOJADO!", "red", ["bloques_caidos"],
                "¿Y este amiguito? ¿Cómo se siente?", "¡Enojado! ¡Está muy enojado!",
                "Cuando nos enojamos, fruncimos las cejas, apretamos los dientes… ¡y sentimos calor por dentro!",
                ["Yo me enojé cuando alguien tiró mi torre de bloques. ¡Grrr!"],
                [("Pon cara de enojado. ¡Frunce las cejas! ¡Grrr!", 2.4),
                 ("Enojarse está bien. Pero no pegamos, ni gritamos, ni rompemos cosas. ¿Sabes qué podemos hacer?", 1.2),
                 ("¡Respirar despacito! Vamos a practicar juntos.", 0.6)]),
    "tranquilo": ("emo_tranquilo", "¡TRANQUILO!", "green", ["luna", "flor"],
                  "Mira a este amiguito, con los ojitos cerrados. ¿Cómo se siente?", "¡Tranquilo! Está calmado y en paz.",
                  "Cuando estamos tranquilos, el cuerpo está suavecito, y respiramos despacio.",
                  ["Yo me siento tranquila de noche, cuando me acuestan y me leen un cuento.", "Y yo, cuando miro las flores del jardín."],
                  [("Cierra los ojitos… respira despacito… y sonríe suave.", 3.2), ("Mmm… ¡qué tranquilos estamos!", 0.6)]),
    "asustado": ("emo_asustado", "¡ASUSTADO!", "purple", ["tormenta", "abrazo"],
                 "¿Y este amiguito? Tiene los ojos bien abiertos… ¿Cómo se siente?", "¡Asustado! ¡Tiene miedo!",
                 "Cuando tenemos miedo, el corazón late rápido: pum, pum, pum. ¡Y nos dan ganas de escondernos!",
                 ["A mí me asustan los truenos de las tormentas. ¡Bum!",
                  "Cuando tengo miedo, busco a alguien grande que me cuide, y le digo: tengo miedo. Y me abraza."],
                 [("Pon cara de susto. ¡Ojos bien grandes!", 2.4), ("Pedir ayuda es muy valiente. ¡Siempre puedes contar lo que sientes!", 0.6)]),
    "sorprendido": ("emo_sorprendido", "¡SORPRENDIDO!", "orange", ["regalo", "varita"],
                    "¡Y ahora, este amiguito! Tiene la boca abierta, así: ¡oh! ¿Cómo se siente?", "¡Sorprendido! ¡Algo lo sorprendió!",
                    "La sorpresa llega de repente. Abrimos bien los ojos y la boca… ¡oh!",
                    ["Como cuando te dan un regalo que no esperabas.", "¡O cuando ves un truco de magia! ¡Tachán!"],
                    [("Pon cara de sorpresa. ¡Oh!", 2.4), ("¡Uy, qué sorpresa tan linda!", 0.6)]),
}

def emo_segment(ek, who, chap=None):
    spr, lab, cn, sits, q, a, desc, sit_lines, close = EM[ek]; o = other(who)
    seg = [E(None, None, pause=0.6, do=[("scene", "emo", spr, lab, cn, sits)], chap=chap),
           E(who, q, pause=3.0, do=[("qmark", 1)]),
           E(o, a, pause=0.8, do=[("qmark", 0), ("reveal", 1)]),
           E(who, desc, pause=0.7)]
    sp = o
    for k, ln in enumerate(sit_lines, 1):
        seg.append(E(sp, ln, pause=1.0, do=[("pop", k)])); sp = other(sp)
    for ln, pz in close:
        seg.append(E(sp, ln, pause=pz)); sp = other(sp)
    return seg

def dance(intro_who, intro, chap):
    return [E(None, None, pause=0.6, do=[("scene", "dance")], chap=chap), E(intro_who, intro, pause=12.5, do=[("dancing", 1)])]

BREATHE = [E(None, None, pause=0.6, do=[("scene", "breathe", 6)], chap="Respira conmigo"),
           E("tula", "Imagina que en una mano tienes una flor… y en la otra, una velita.", pause=1.2)]
for i in range(1, 7):
    who = "pipo" if i % 2 else "tula"
    if i % 2: txt = ["Primero, huele la flor… por la nariz, despacito.", "Otra vez. Huele la flor… despacito.", "Una vez más. Huele la flor…"][i // 2]
    else: txt = ["Ahora, sopla la vela… fuuuu, despacito.", "Y sopla la vela… fuuuu.", "Y sopla la vela… fuuuu."][i // 2 - 1]
    BREATHE.append(E(who, txt, pause=3.2, do=[("rpop", i)]))
BREATHE += [E("pipo", "¡Muy bien! ¿Ves? Ahora el cuerpo está más tranquilo.", pause=0.6, do=[("confetti", 1)]),
            E("tula", "Cuando te enojes, acuérdate: huele la flor, y sopla la vela.", pause=0.8)]

# Juego: ¿Cómo se siente? (situaciones)
FIND = [E(None, None, pause=1.0, do=[("scene", "card", "¿CÓMO SE SIENTE?", "cyan")], chap="Juego: ¿cómo se siente?"),
        E("pipo", "¡Hora de jugar! Te cuento algo que pasó, y tú me dices cómo se siente.", pause=0.5),
        E("tula", "¡Elige la carita correcta!", pause=0.6)]
for sk, faces, idx, lab, cn, who, q, a in (
        ("pastel", ["emo_triste", "emo_feliz", "emo_enojado"], 1, "¡FELIZ!", "yellow", "tula",
         "Hoy es el cumpleaños de Pipo. ¡Hay pastel y globos! ¿Cómo se siente Pipo?", "¡Feliz! ¡Muy, muy feliz!"),
        ("helado_caido", ["emo_feliz", "emo_sorprendido", "emo_triste"], 2, "¡TRISTE!", "blue", "pipo",
         "Ay… a un amiguito se le cayó el helado al piso. ¿Cómo se siente?", "¡Triste! Pobrecito. ¡Le damos un abrazo!"),
        ("regalo", ["emo_sorprendido", "emo_tranquilo", "emo_triste"], 0, "¡SORPRENDIDO!", "orange", "tula",
         "Abres la puerta… ¡y hay un regalo para ti! ¿Cómo te sientes?", "¡Sorprendido! ¡Oh, un regalo!"),
        ("tormenta", ["emo_feliz", "emo_asustado", "emo_tranquilo"], 1, "¡ASUSTADO!", "purple", "pipo",
         "Hay una tormenta, y suena un trueno muy fuerte. ¡Bum! ¿Cómo se siente Pipo?", "¡Asustado! Pero Tula lo abraza, y se le pasa."),
        ("luna", ["emo_asustado", "emo_enojado", "emo_tranquilo"], 2, "¡TRANQUILO!", "green", "pipo",
         "Es de noche. Te dan un beso, y te tapan con tu mantita. ¿Cómo te sientes?", "¡Tranquilo! Calmadito, para dormir.")):
    FIND += [E(None, None, pause=0.6, do=[("scene", "efind", sk, faces, idx, lab, cn)]),
             E(who, q, pause=3.6, do=[("qmark", 1)]),
             E(other(who), a, pause=1.0, do=[("qmark", 0), ("reveal", 1)])]
FIND.append(E("tula", "¡Muy bien! ¡Sabes reconocer las emociones!", pause=0.6))

# ¿Cuántas caritas hay?
QUIZ = [E(None, None, pause=1.0, do=[("scene", "card", "¿CUÁNTAS HAY?", "yellow")], chap="Juego: ¿cuántas caritas hay?"),
        E("pipo", "¡A contar caritas! Cuenta con tu dedito, una por una.", pause=0.6)]
for n, fk, pl, who in ((3, "emo_feliz", "caritas felices", "tula"), (4, "emo_sorprendido", "caritas sorprendidas", "pipo"),
                       (5, "emo_tranquilo", "caritas tranquilas", "tula")):
    QUIZ += [E(None, None, pause=0.6, do=[("scene", "quiz", n, fk)]),
             E(who, f"¿Cuántas {pl} hay?", pause=3.6, do=[("qmark", 1), ("popall", 1)]),
             E(other(who), f"¡{WORDS[n].capitalize()}! ¡Hay {WORDS[n]} {pl}!", pause=0.9, do=[("qmark", 0), ("numeral", n)])]
QUIZ.append(E("tula", "¡Excelente! ¡Cuentas muy bien!", pause=0.6))

# ¿Cuál es diferente?
ODD = [E(None, None, pause=1.0, do=[("scene", "card", "¿CUÁL ES DIFERENTE?", "purple")], chap="Juego: ¿cuál es diferente?"),
       E("tula", "¡Otro juego! Hay una carita que se siente diferente. ¡Búscala!", pause=0.6)]
for items, oi, lab, cn, who, q, a in (
        ([("emo_feliz", None, 1.0), ("emo_feliz", None, 1.0), ("emo_triste", None, 1.0), ("emo_feliz", None, 1.0)], 2, "¡LA TRISTE!", "blue", "pipo",
         "Feliz, feliz… ¿Cuál es diferente?", "¡La triste! Las demás están felices."),
        ([("emo_tranquilo", None, 1.0), ("emo_enojado", None, 1.0), ("emo_enojado", None, 1.0), ("emo_enojado", None, 1.0)], 0, "¡LA TRANQUILA!", "green", "tula",
         "Mira bien. ¿Cuál es diferente?", "¡La tranquila! Las demás están enojadas."),
        ([("emo_sorprendido", None, 1.0), ("emo_sorprendido", None, 1.0), ("emo_sorprendido", None, 1.0), ("emo_asustado", None, 1.0)], 3, "¡LA ASUSTADA!", "purple", "pipo",
         "¡Esta es difícil! Se parecen mucho. ¿Cuál es diferente?", "¡La asustada! Tiene la boca temblorosa. Las demás están sorprendidas.")):
    ODD += [E(None, None, pause=0.6, do=[("scene", "odd", items, oi, lab, cn)]),
            E(who, q, pause=3.4, do=[("qmark", 1)]),
            E(other(who), a, pause=1.0, do=[("qmark", 0), ("reveal", 1)])]

# ¿Qué carita se escondió? (memoria)
GONE = [E(None, None, pause=1.0, do=[("scene", "card", "¿QUÉ CARITA FALTA?", "orange")], chap="Juego: ¿qué carita falta?"),
        E("pipo", "¡Las caritas juegan a las escondidas! Mira bien y recuerda.", pause=0.6)]
for objs, mi, lab, cn, who, look, q, a in (
        ([("emo_feliz", None), ("emo_triste", None), ("emo_enojado", None)], 1, "¡LA TRISTE!", "blue", "tula",
         "Mira: feliz, triste y enojado.", "¡Ábrelos! ¿Qué carita falta?", "¡La triste!"),
        ([("emo_tranquilo", None), ("emo_sorprendido", None), ("emo_asustado", None), ("emo_feliz", None)], 2, "¡LA ASUSTADA!", "purple", "pipo",
         "Ahora son cuatro: tranquilo, sorprendido, asustado y feliz.", "¡Ábrelos! ¿Cuál se escondió?", "¡La asustada! ¡Se escondió del miedo!")):
    o = other(who)
    GONE += [E(None, None, pause=0.5, do=[("scene", "gone", objs, mi, lab, cn)]),
             E(who, look, pause=1.6),
             E(o, "¡Cierra los ojitos!", pause=1.6, do=[("sa", 1)]),
             E(who, q, pause=3.2, do=[("sb", 1), ("qmark", 1)]),
             E(o, a, pause=1.0, do=[("qmark", 0), ("reveal", 1)])]
GONE.append(E("tula", "¡Qué buena memoria tienes!", pause=0.6))

# Repaso: ¡pon la cara!
RITEMS = [("emo_feliz", "FELIZ"), ("emo_triste", "TRISTE"), ("emo_enojado", "ENOJADO"),
          ("emo_tranquilo", "TRANQUILO"), ("emo_asustado", "ASUSTADO"), ("emo_sorprendido", "SORPRESA")]
RSAY = [("¡Cara feliz!", "¡Una sonrisa grandota!"), ("¡Cara triste!", "Boquita para abajo…"), ("¡Cara de enojado!", "¡Grrr! Cejas juntitas."),
        ("¡Cara tranquila!", "Ojitos cerrados… mmm."), ("¡Cara de susto!", "¡Ojos bien grandes!"), ("¡Cara de sorpresa!", "¡Oh!")]
REVIEW = [E(None, None, pause=1.0, do=[("scene", "freview", RITEMS)], chap="Repaso: ¡pon la cara!"),
          E("tula", "¡Repaso! Yo digo una emoción, y tú pones la cara. ¿Listo?", pause=0.8)]
for i, (say, react) in enumerate(RSAY, 1):
    who = "tula" if i % 2 else "pipo"
    REVIEW += [E(who, say, pause=2.0, do=[("rpop", i)]), E(other(who), react, pause=0.6)]
REVIEW += [E("pipo", "¡Bravo! ¡Qué caras tan expresivas!", pause=0.6, do=[("confetti", 1)]),
           E("tula", "¡Ya conoces seis emociones!", pause=2.0)]

OUTRO = [
    E(None, None, pause=0.6, do=[("scene", "bye")], chap="Despedida"),
    E("tula", "¡Lo hiciste muy, muy bien! Hoy aprendimos que todas las emociones son importantes."),
    E("pipo", "Y cuando sientas algo muy grande, cuéntaselo a alguien que te quiere. ¡Hablar ayuda!"),
    E("tula", "¿Cómo te sientes hoy? ¡Cuéntaselo a tu familia!", pause=2.5),
    E("pipo", "¡Adiós, amiguitos! ¡Un abrazo grande! ¡Pío, pío!", pause=1.0),
    E(None, None, pause=7.0, do=[("scene", "end")]),
]

def build():
    ev = list(INTRO)
    ev += emo_segment("feliz", "tula", "Feliz y triste") + emo_segment("triste", "pipo")
    ev += emo_segment("enojado", "tula", "Enojado") + BREATHE + emo_segment("tranquilo", "pipo", "Tranquilo")
    ev += dance("tula", "¡Ahora, a mover el cuerpo! ¡Bailemos felices!", "Pausa para bailar")
    ev += emo_segment("asustado", "tula", "Asustado y sorprendido") + emo_segment("sorprendido", "pipo")
    ev += FIND + QUIZ + dance("pipo", "¡Muy bien! ¡A bailar otra vez!", "¡A bailar otra vez!") + ODD + GONE + REVIEW + OUTRO
    return ev

if __name__ == "__main__":
    ev = build(); words = sum(len(e["text"].split()) for e in ev if e["text"])
    print(len(ev), "eventos,", words, "palabras,", round(sum(e["pause"] for e in ev), 1), "s de pausas")
