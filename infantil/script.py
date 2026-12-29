# Episodio infantil: "¡Las partes del cuerpo con Tula y Pipo!" (largo, 2026-12-29): ojos, nariz, boca, orejas, manos y pies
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
TITLE = ("¡LAS PARTES", "DEL CUERPO!")
THUMB = {"lines": ("¡MI", "CUERPO!"), "objs": ["cu_ojo", "cu_nene", "cu_boca"], "sizes": [260, 370, 260], "y": 680, "x": (870, 1250)}

def E(who=None, text=None, pause=0.35, do=None, chap=None):
    e = dict(who=who, text=text, pause=pause, do=do or [])
    if chap: e["chap"] = chap
    return e

def other(w): return "tula" if w == "pipo" else "pipo"

FACE = (960, 500, 560)   # cara armada por capas: x, y, tamaño
def face_items(parts, missing=None, order=False):
    x, y, s = FACE; its = []
    for k, p in enumerate(parts):
        sk = "cu_cabeza" if p == "cabeza" else "cu_p_" + p
        shw = (k + 1) if order else (1 if p == missing else 0)
        its.append((sk, None, x, y, s, shw, None))
    return its
LAYERS = ["orejas", "cabeza", "ojos", "nariz", "boca", "pelo"]   # orden de dibujo (las orejas van detrás)

INTRO = [
    E(None, None, pause=4.5, do=[("scene", "title")], chap="Hola, Tula y Pipo"),
    E("tula", "¡Hola, amiguitos! Soy Tula, la tortuga.", do=[("scene", "hello")]),
    E("pipo", "¡Y yo soy Pipo, el pajarito! ¡Pío, pío!"),
    E("pipo", "Tula, ¿sabes qué tenemos todos? ¡Un cuerpo! Un cuerpo para jugar, saltar y abrazar.", pause=0.5),
    E("tula", "¡Sí! Hoy vamos a conocer las partes del cuerpo.", do=[("scene", "card", "¡MI CUERPO!", "pink", ["cu_ojo", "cu_nariz", "cu_boca", "cu_oreja"])]),
    E("pipo", "¡Los ojos, la nariz, la boca, las orejas… y mucho más!", pause=0.5),
    E("tula", "Tú también tienes un cuerpo, amiguito. ¡Vamos a descubrirlo juntos!", pause=0.8),
]

# ---------- el cuerpo entero ----------
NX, NY, NS = 960, 505, 640; NR = 0.36 * NS
MARKS = [  # (pop, [(x, y)])
    (1, [(NX, NY - 0.82 * NR)]), (2, [(NX - 0.55 * NR, NY - 0.03 * NR), (NX + 0.55 * NR, NY - 0.03 * NR)]),
    (3, [(NX - 0.84 * NR, NY + 0.24 * NR), (NX + 0.84 * NR, NY + 0.24 * NR)]), (4, [(NX, NY + 0.02 * NR)]),
    (5, [(NX - 0.18 * NR, NY + 0.75 * NR), (NX + 0.18 * NR, NY + 0.75 * NR)]), (6, [(NX - 0.28 * NR, NY + 1.1 * NR), (NX + 0.28 * NR, NY + 1.1 * NR)])]
BODY_ITEMS = [("cu_nene", None, NX, NY, NS, 0, None)]
for k, pts in MARKS:
    for (x, y) in pts:
        BODY_ITEMS.append(("estrella", "yellow", x, y, 78, k, k + 1 if k < 6 else None))
CUERPO = [E(None, None, pause=0.6, do=[("scene", "story", "cuerpo", BODY_ITEMS,
                                        [(0, "¡MI CUERPO!", "orange"), (1, "¡LA CABEZA!", "red"), (2, "¡LOS BRAZOS!", "orange"), (3, "¡LAS MANOS!", "yellow"),
                                         (4, "¡LA PANCITA!", "green"), (5, "¡LAS PIERNAS!", "cyan"), (6, "¡LOS PIES!", "purple")])], chap="Las partes del cuerpo"),
          E("pipo", "¡Mira, Tula! Un niño nos viene a saludar. ¡Hola!", pause=0.5),
          E("tula", "Arriba de todo está la cabeza. ¡Toca tu cabeza, amiguito!", pause=2.2, do=[("pop", 1)]),
          E("pipo", "Estos son los brazos. ¡Estira tus brazos, bien grandes!", pause=2.2, do=[("pop", 2)]),
          E("tula", "Al final de los brazos están las manos. ¡Muestra tus manitos!", pause=2.2, do=[("pop", 3)]),
          E("pipo", "En el medio está la pancita. ¡Toca tu pancita! ¡Ji, ji, cosquillas!", pause=2.0, do=[("pop", 4)]),
          E("tula", "Para estar de pie tenemos piernas. ¡Mueve tus piernas!", pause=2.2, do=[("pop", 5)]),
          E("pipo", "Y abajo de todo están los pies. ¡Golpea el piso con tus pies: pum, pum!", pause=2.2, do=[("pop", 6)]),
          E("tula", "¡Muy bien! Ahora vamos a conocer cada parte de cerca.", pause=0.6)]

# (sprite, color, quién presenta, pista, nombre, cartel, n, sprite para contar, pregunta de contar, respuesta,
#  pregunta de uso, cartel de uso, [(objeto, color, x, y, tam)], [frases de uso], [(frase de acción, pausa)])
PARTS = [
    ("cu_ojo", "green", "pipo", "¿Qué es esto? Es redondito, tiene pestañas… ¡y parpadea!", "ojo", "¡EL OJO!", 2, "cu_ojo",
     "¿Cuántos ojos tienes tú? Tócalos con cuidado.", "¡Dos! ¡Tenemos dos ojos!",
     "¿Para qué sirven los ojos?", "¡PARA VER!",
     [("arcoiris", None, 1150, 330, 240), ("mariposa", None, 1300, 580, 210), ("estrella", "yellow", 1010, 610, 190)],
     ["¡Para ver! Con los ojos vemos los colores del arcoíris.", "Vemos una mariposa que vuela…", "¡Y las estrellas que brillan en el cielo!"],
     [("Juguemos. Cierra los ojitos…", 2.2), ("¡Ahora ábrelos! ¡Cucú, te veo!", 1.0)]),
    ("cu_nariz", "orange", "tula", "Ahora mira esto. Está en el medio de la cara y tiene dos agujeritos.", "nariz", "¡LA NARIZ!", 1, "cu_nariz",
     "¿Cuántas narices tienes?", "¡Una! ¡Tenemos una sola nariz!",
     "¿Y para qué sirve la nariz?", "¡PARA OLER!",
     [("flor", None, 1150, 330, 230), ("pastel", None, 1300, 590, 220), ("fresa", None, 1010, 610, 180)],
     ["¡Para oler! Con la nariz olemos las flores.", "El pastel de cumpleaños…", "¡Y las fresas dulces! ¡Mmm!"],
     [("Huele una flor de mentiritas. Aspira por la nariz…", 2.4), ("¡Mmm, qué rico! La nariz también nos ayuda a respirar.", 1.0)]),
    ("cu_boca", "red", "pipo", "Esta parte se abre y se cierra. ¡Tiene dientes y una lengua!", "boca", "¡LA BOCA!", 1, "cu_boca",
     "¿Cuántas bocas tienes?", "¡Una! ¡Tenemos una boca!",
     "¿Para qué sirve la boca?", "¡PARA COMER!",
     [("manzanar", None, 1150, 330, 220), ("nota", None, 1300, 590, 200), ("carafeliz", None, 1010, 610, 190)],
     ["¡Para comer! ¡Ñam, ñam, una manzana!", "Con la boca también hablamos y cantamos: la, la, la.", "¡Y sonreímos! ¡Muéstrame tu sonrisa!"],
     [("Abre la boca bien grande y di: ¡Aaaa!", 2.2), ("¡Qué boca tan grande! Ahora ciérrala. ¡Muy bien!", 1.0)]),
    ("cu_oreja", "purple", "tula", "Esta parte está a los lados de la cabeza. ¡Parece un caracolito!", "oreja", "¡LA OREJA!", 2, "cu_oreja",
     "¿Cuántas orejas tienes? ¡Tócalas!", "¡Dos! Una de cada lado.",
     "¿Para qué sirven las orejas?", "¡PARA OÍR!",
     [("tambor", None, 1150, 330, 230), ("campana", None, 1300, 590, 200), ("perro", None, 1010, 610, 200)],
     ["¡Para oír! Con las orejas oímos el tambor: ¡pum, pum!", "La campana: ¡din, don!", "¡Y al perrito que dice guau, guau!"],
     [("Shhh… Escucha con tus orejitas. ¿Qué escuchas?", 3.0), ("¡Qué bien escuchas, amiguito!", 1.0)]),
    ("cu_mano", "yellow", "pipo", "Esta parte tiene muchos deditos. ¡Mira cómo saluda!", "mano", "¡LA MANO!", 2, "cu_mano",
     "¿Cuántas manos tienes? ¡Muéstralas!", "¡Dos! ¡Tenemos dos manos!",
     "¿Para qué sirven las manos?", "¡PARA AGARRAR!",
     [("globo", None, 1150, 330, 210), ("libro", None, 1300, 590, 210), ("taza", None, 1010, 610, 190)],
     ["¡Para agarrar! Con las manos agarramos un globo.", "Pasamos las páginas de un libro…", "¡Y sostenemos la taza de leche!"],
     [("¡Aplaude conmigo! Uno, dos, tres.", 2.0), ("¡Ahora saluda con la mano! ¡Hola!", 1.2)]),
    ("cu_pie", "blue", "tula", "Y la última parte. Está abajo de todo… ¡y también tiene deditos!", "pie", "¡EL PIE!", 2, "cu_pie",
     "¿Cuántos pies tienes?", "¡Dos! ¡Tenemos dos pies!",
     "¿Para qué sirven los pies?", "¡PARA CAMINAR!",
     [("zapato", None, 1150, 340, 230), ("calcetin", None, 1300, 590, 200), ("pelota", None, 1010, 610, 190)],
     ["¡Para caminar! Con los pies caminamos con zapatos.", "Nos ponemos calcetines calentitos…", "¡Y pateamos la pelota! ¡Gol!"],
     [("¡Ponte de pie y salta tres veces! Uno, dos, tres.", 2.4), ("¡Bravo! ¡Saltas como un conejito!", 1.0)]),
]
ART = {"ojo": "el", "nariz": "la", "boca": "la", "oreja": "la", "mano": "la", "pie": "el"}

def part_segment(p, idx):
    sk, cn, who, hint, name, lab, n, csk, cq, ca, uq, ulab, objs, ulines, acts = p
    oth = other(who)
    ev = [E(None, None, pause=0.6, do=[("scene", "sshow", sk, cn, lab)], chap=f"Parte {idx}: {ART[name]} {name}"),
          E(who, hint, pause=0.5),
          E(oth, "¿Sabes cómo se llama?", pause=3.0, do=[("qmark", 1)]),
          E(who, f"¡Es {'un' if ART[name] == 'el' else 'una'} {name}!", pause=0.8, do=[("qmark", 0), ("reveal", 1)]),
          E(oth, f"Repite conmigo: ¡{name}!", pause=2.0),
          E(None, None, pause=0.5, do=[("scene", "quiz", n, csk)]),
          E(who, cq, pause=3.4, do=[("qmark", 1), ("popall", 1)]),
          E(oth, ca, pause=0.9, do=[("qmark", 0), ("numeral", n)])]
    if sk == "cu_mano":   # contamos los deditos
        MX, MY, MS = 960, 540, 600; MR = 0.36 * MS
        tips = [(-0.98, -0.05)] + [(-0.52, -0.95), (-0.18, -1.15), (0.16, -1.1), (0.48, -0.88)]
        its = [("cu_mano", None, MX, MY, MS, 0, None)] + [(f"ord_{k}", None, MX + MR * x, MY + MR * y - 62, 92, k, None) for k, (x, y) in enumerate(tips, 1)]
        caps = [(0, "¿CUÁNTOS DEDOS?", "yellow")] + [(k, w, c) for k, w, c in ((1, "¡UNO!", "red"), (2, "¡DOS!", "orange"), (3, "¡TRES!", "green"), (4, "¡CUATRO!", "blue"), (5, "¡CINCO DEDOS!", "purple"))]
        ev += [E(None, None, pause=0.5, do=[("scene", "story", "cuerpo", its, caps)]),
               E(oth, "Y cada mano tiene muchos deditos. ¡Cuéntalos conmigo!", pause=0.5)]
        for k in range(1, 6):
            ev.append(E(oth if k % 2 else who, WORDS[k].capitalize() + ".", pause=0.6, do=[("pop", k)]))
        ev.append(E(who, "¡Cinco! ¡Cada mano tiene cinco dedos!", pause=0.8, do=[("confetti", 1)]))
    its = [(sk, None, 700, 470, 340, 0, None)] + [(o, c, x, y, s, k, None) for k, (o, c, x, y, s) in enumerate(objs, 1)]
    ev += [E(None, None, pause=0.5, do=[("scene", "story", "uso", its, [(0, lab.replace("¡EL ", "").replace("¡LA ", "").replace("!", ""), cn), (1, ulab, cn)])]),
           E(oth, uq, pause=2.4, do=[("qmark", 1)]),
           E(who, ulines[0], pause=0.8, do=[("qmark", 0), ("pop", 1)]),
           E(oth, ulines[1], pause=0.8, do=[("pop", 2)]),
           E(who, ulines[2], pause=1.2, do=[("pop", 3)])]
    for k, (txt, pz) in enumerate(acts):
        ev.append(E(oth if k == 0 else who, txt, pause=pz))
    return ev

def dance(intro_who, intro, chap, p=11.0):
    return [E(None, None, pause=0.6, do=[("scene", "dance")], chap=chap), E(intro_who, intro, pause=p, do=[("dancing", 1)])]

# ---------- juego: ¿qué le falta? ----------
FALTA = [E(None, None, pause=1.0, do=[("scene", "card", "¿QUÉ LE FALTA?", "green")], chap="Juego: ¿qué le falta?"),
         E("tula", "¡A jugar! Estas caritas se olvidaron de algo."),
         E("pipo", "Mira bien y dime qué le falta. ¡Pío!", pause=0.6)]
for miss, lab, cn, who, ans in (("nariz", "¡LA NARIZ!", "orange", "pipo", "¡La nariz! Ahora sí puede oler las flores."),
                                ("boca", "¡LA BOCA!", "red", "tula", "¡La boca! Ahora sí puede sonreír."),
                                ("orejas", "¡LAS OREJAS!", "purple", "pipo", "¡Las orejas! Ahora sí puede escuchar la música.")):
    FALTA += [E(None, None, pause=0.6, do=[("scene", "story", "cuerpo", face_items(LAYERS, miss), [(0, "¿QUÉ LE FALTA?", "green"), (1, lab, cn)])]),
              E(who, "¿Qué le falta a esta carita?", pause=3.6, do=[("qmark", 1)]),
              E(other(who), ans, pause=1.0, do=[("qmark", 0), ("pop", 1)])]

# ---------- juego: Tula dice ----------
DICE = [E(None, None, pause=1.0, do=[("scene", "card", "¡TULA DICE!", "yellow")], chap="Juego: Tula dice"),
        E("tula", "¡Juguemos a Tula dice! Yo digo una parte del cuerpo y tú la tocas."),
        E("pipo", "¡Hay que estar muy atento! ¿Listo? ¡Vamos!", pause=0.6)]
for sk, lab, cn, cmd, cheer in (("cu_nariz", "¡TOCA TU NARIZ!", "orange", "Tula dice… ¡toca tu nariz!", "¡Muy bien! ¡Pip, pip, como un botón!"),
                                ("cu_cara", "¡TOCA TU CABEZA!", "red", "Tula dice… ¡toca tu cabeza!", "¡Arriba de todo! ¡Muy bien!"),
                                ("cu_nene", "¡TOCA TU PANCITA!", "green", "Tula dice… ¡toca tu pancita!", "¡Ji, ji! ¡Qué cosquillas!"),
                                ("cu_ojo", "¡GUIÑA UN OJO!", "green", "Y ahora, Tula dice… ¡guiña un ojo!", "¡Ja, ja! ¡Qué divertido!")):
    DICE += [E(None, None, pause=0.3, do=[("scene", "story", "cuerpo", [(sk, None, 960, 500, 430, 0, None)], [(0, lab, cn)])]),
             E("tula", cmd, pause=2.6),
             E("pipo", cheer, pause=0.6)]

# ---------- juego: ¿con qué? ----------
CONQ = [E(None, None, pause=1.0, do=[("scene", "card", "¿CON QUÉ?", "cyan")], chap="Juego: ¿con qué lo hacemos?"),
        E("pipo", "¡Otro juego! Yo te muestro algo y tú me dices qué parte del cuerpo usamos.", pause=0.6)]
for obj, oc, part, q, lab, cn, who, ans in (
        ("flor", None, "cu_nariz", "¿Con qué hueles una flor?", "¡CON LA NARIZ!", "orange", "pipo", "¡Con la nariz! ¡Mmm, qué rico!"),
        ("nota", None, "cu_oreja", "¿Con qué escuchas la música?", "¡CON LAS OREJAS!", "purple", "tula", "¡Con las orejas! ¡La, la, la!"),
        ("pelota", None, "cu_pie", "¿Con qué pateas la pelota?", "¡CON LOS PIES!", "blue", "pipo", "¡Con los pies! ¡Gol!")):

    CONQ += [E(None, None, pause=0.5, do=[("scene", "story", "uso", [(obj, oc, 730, 480, 330, 0, None), (part, None, 1190, 480, 330, 1, None)],
                                          [(0, "¿CON QUÉ?", "cyan"), (1, lab, cn)])]),
             E(who, q, pause=3.4, do=[("qmark", 1)]),
             E(other(who), ans, pause=1.0, do=[("qmark", 0), ("pop", 1)])]

# ---------- dibujamos una carita ----------
CARA = [E(None, None, pause=0.8, do=[("scene", "story", "cuerpo", face_items(["orejas", "cabeza", "ojos", "nariz", "boca", "pelo"], order=True),
                                      [(0, "¡UNA CARITA!", "pink"), (2, "CABEZA", "orange"), (3, "OJOS", "green"), (4, "NARIZ", "orange"),
                                       (5, "BOCA", "red"), (1, "OREJAS", "purple"), (6, "¡Y PELO!", "yellow")])], chap="Dibujamos una carita"),
        E("pipo", "¡Tula, dibujemos una carita! ¿Nos ayudas, amiguito?", pause=0.5),
        E("tula", "Primero, una cabeza redonda.", pause=0.9, do=[("pop", 2)]),
        E("pipo", "¿Qué le ponemos para que pueda ver?", pause=2.6, do=[("qmark", 1)]),
        E("tula", "¡Dos ojos!", pause=0.8, do=[("qmark", 0), ("pop", 3)]),
        E("tula", "¿Y para que pueda oler?", pause=2.6, do=[("qmark", 1)]),
        E("pipo", "¡Una nariz!", pause=0.8, do=[("qmark", 0), ("pop", 4)]),
        E("pipo", "¿Y para comer y sonreír?", pause=2.6, do=[("qmark", 1)]),
        E("tula", "¡Una boca!", pause=0.8, do=[("qmark", 0), ("pop", 5)]),
        E("tula", "¿Y para escuchar?", pause=2.6, do=[("qmark", 1)]),
        E("pipo", "¡Dos orejas!", pause=0.8, do=[("qmark", 0), ("pop", 1)]),
        E("pipo", "¡Y un poco de pelo, para que no tenga frío!", pause=0.8, do=[("pop", 6)]),
        E("tula", "¡Listo! ¡Una carita feliz! Salúdala, amiguito: ¡hola!", pause=2.0, do=[("confetti", 1)])]

# ---------- repaso ----------
RV = [("cu_ojo", 700, 350, "¡Ojos!", "tula", "OJOS", "green"), ("cu_nariz", 960, 350, "¡Nariz!", "pipo", "NARIZ", "orange"),
      ("cu_boca", 1220, 350, "¡Boca!", "tula", "BOCA", "red"), ("cu_oreja", 700, 620, "¡Orejas!", "pipo", "OREJAS", "purple"),
      ("cu_mano", 960, 620, "¡Manos!", "tula", "MANOS", "yellow"), ("cu_pie", 1220, 620, "¡Pies!", "pipo", "PIES", "blue")]
REVIEW = [E(None, None, pause=1.0, do=[("scene", "story", "repaso", [(sk, None, x, y, 230, k, None) for k, (sk, x, y, *_r) in enumerate(RV, 1)],
                                        [(0, "¡REPASO!", "pink")] + [(k, lab, cn) for k, (*_a, lab, cn) in enumerate(RV, 1)])], chap="Repaso de las partes del cuerpo"),
          E("tula", "¡Repasemos todo! Di el nombre conmigo y tócate.", pause=0.6)]
for k, (sk, x, y, nm, who, lab, cn) in enumerate(RV, 1):
    REVIEW.append(E(who, nm, pause=1.2, do=[("pop", k)]))
REVIEW += [E("pipo", "¡Bravo! ¡Ya conoces las partes de tu cuerpo!", pause=2.5, do=[("confetti", 1)])]

OUTRO = [
    E(None, None, pause=0.6, do=[("scene", "bye")], chap="Despedida"),
    E("tula", "¡Lo hiciste muy, muy bien, amiguito!"),
    E("pipo", "¿Cuál es tu parte del cuerpo favorita? ¡Las mías son mis alitas! ¡Pío!", pause=2.5),
    E("tula", "Cuida tu cuerpo: lávate las manos, come rico y duerme bien. Nos vemos en el próximo video. ¡Adiós!"),
    E("pipo", "¡Chau, chau! ¡Pío, pío!", pause=1.0),
    E(None, None, pause=6.5, do=[("scene", "end")]),
]

def build():
    ev = list(INTRO) + CUERPO
    for k, p in enumerate(PARTS[:3], 1):
        ev += part_segment(p, k)
    ev += dance("pipo", "¡Ya conocemos los ojos, la nariz y la boca! ¡Hagamos una pausa para bailar! Mueve la cabeza… ¡así!", "Pausa para bailar")
    for k, p in enumerate(PARTS[3:], 4):
        ev += part_segment(p, k)
    ev += FALTA + DICE + dance("tula", "¡Muy bien! ¡A bailar otra vez! Aplaude con las manos y salta con los pies.", "¡A bailar otra vez!") + CONQ + CARA + REVIEW + OUTRO
    return ev

if __name__ == "__main__":
    ev = build(); words = sum(len(e["text"].split()) for e in ev if e["text"])
    print(len(ev), "eventos,", words, "palabras,", round(sum(e["pause"] for e in ev), 1), "s de pausas")
    for e in ev:
        if e["text"]: print(e["who"], "|", e["text"])
