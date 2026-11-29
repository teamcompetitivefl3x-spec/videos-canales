# Episodio infantil: "¡Aprendemos a compartir con Tula y Pipo!" (largo, 2026-11-29) — cuento corto con valores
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
TITLE = ("¡APRENDEMOS", "A COMPARTIR!")
THUMB = {"lines": ("¡APRENDEMOS", "A COMPARTIR!"), "objs": ["fresa", "canasta", "pato"], "x": (800, 1340), "y": 640, "size": 250}

def E(who=None, text=None, pause=0.35, do=None, chap=None):
    e = dict(who=who, text=text, pause=pause, do=do or [])
    if chap: e["chap"] = chap
    return e

def other(w): return "tula" if w == "pipo" else "pipo"

# posiciones fijas del picnic (pantalla horizontal 1920x1080)
ARBOL = ("arbol", None, 650, 400, 440, 0, None)
def CANASTA(show=0): return ("canasta", None, 1320, 600, 210, show, None)
MANTEL_POS = [(930, 655), (1020, 655), (1110, 655), (975, 722), (1065, 722), (1155, 722)]
def on_mantel(sk, color, show, hide=None, n=6):
    return [(sk, color, x, y, 105, show, hide) for (x, y) in MANTEL_POS[:n]]

INTRO = [
    E(None, None, pause=4.5, do=[("scene", "title")], chap="Hola, Tula y Pipo"),
    E("tula", "¡Hola, amiguitos! Soy Tula, la tortuga.", do=[("scene", "hello")]),
    E("pipo", "¡Y yo soy Pipo, el pajarito! ¡Pío, pío!"),
    E("pipo", "Tula, ¿qué vamos a hacer hoy?"),
    E("tula", "¡Hoy vamos a escuchar un cuento! Se llama: el picnic de las fresas.", pause=0.6,
      do=[("scene", "card", "¡UN CUENTO!", "pink", ["fresa", "canasta", "galleta"])]),
    E("pipo", "¡Me encantan los cuentos! ¿Y de qué se trata?"),
    E("tula", "Se trata de algo muy importante: ¡aprender a compartir!", pause=0.5),
    E("pipo", "¡A compartir! Pónganse cómodos, amiguitos. ¡El cuento va a empezar!", pause=0.8),
]

# ---------- el cuento ----------
S1 = [E(None, None, pause=0.8, do=[("scene", "story", "picnic", [ARBOL, CANASTA(1)] + on_mantel("fresa", None, 2),
                                    [(0, "HABÍA UNA VEZ…", "yellow"), (2, "¡FRESAS!", "red"), (3, "¡SON MÍAS!", "orange")])],
        chap="El cuento: las fresas de Pipo"),
      E("tula", "Había una vez, en un parque muy verde, un pajarito llamado Pipo.", pause=0.5),
      E("pipo", "¡Ese soy yo! ¡Pío, pío!", pause=0.4),
      E("tula", "Una mañana de sol, Pipo encontró una canasta debajo de un árbol.", pause=0.6, do=[("pop", 1)]),
      E("pipo", "¡Oh! ¿Qué habrá adentro? Voy a mirar…", pause=1.0),
      E("pipo", "¡Fresas! ¡Muchas fresas rojas y dulces!", pause=0.6, do=[("pop", 2)]),
      E("tula", "Amiguito, ¿de qué color son las fresas?", pause=2.8, do=[("qmark", 1)]),
      E("pipo", "¡Rojas! ¡Son rojas como un corazón!", pause=0.6, do=[("qmark", 0)]),
      ]
COUNT = [E(None, None, pause=0.5, do=[("scene", "count", 6, "fresa")], chap="¿Cuántas fresas encontró Pipo?"),
         E("tula", "¿Cuántas fresas encontró Pipo? ¡Contemos juntos con el dedito!", pause=0.6)]
for i in range(1, 7):
    COUNT.append(E("tula" if i % 2 else "pipo", "¡" + WORDS[i].capitalize() + "!", pause=0.55, do=[("pop", i)]))
COUNT += [E("pipo", "¡Seis! ¡Seis fresas!", pause=0.5, do=[("numeral", 6)]),
          E("pipo", "Y son todas, todas mías. ¡No le doy a nadie!", pause=0.8),
          E("tula", "Mmm… Pipo no quería compartir sus fresas con nadie.", pause=1.0)]

S2 = [E(None, None, pause=0.8, do=[("scene", "story", "picnic",
                                    [ARBOL, CANASTA()] + on_mantel("fresa", None, 0) +
                                    [("pato", None, 1000, 430, 250, 1, None), ("caratriste", None, 1175, 300, 150, 2, 4)],
                                    [(0, "¿QUIÉN LLEGA?", "yellow"), (1, "¡CUAC, CUAC!", "yellow"), (2, "COCO ESTÁ TRISTE", "cyan"), (4, "¡COMPARTIR!", "pink")])],
        chap="Llega Coco, el patito"),
      E("tula", "En eso, se escucharon unos pasitos… ¿Quién será?", pause=1.0),
      E("tula", "¡Era Coco, el patito! Coco dijo: ¡cuac, cuac!", pause=0.6, do=[("pop", 1)]),
      E("pipo", "Di como el patito: ¡cuac, cuac!", pause=2.0),
      E("tula", "Coco tenía mucha hambre. Su pancita hacía: grrr, grrr.", pause=0.6),
      E("tula", "Coco miró las fresas… pero Pipo no le dio ninguna. Y Coco se puso triste.", pause=0.6, do=[("pop", 2)]),
      E("tula", "Amiguito, ¿cómo crees que se siente Coco? ¿Feliz o triste?", pause=3.0, do=[("qmark", 1)]),
      E("pipo", "Triste… Coco está triste.", pause=0.6, do=[("qmark", 0)]),
      E("pipo", "Y yo… yo también me siento raro, aquí, en mi corazón.", pause=0.8, do=[("pop", 3)]),
      E("tula", "Pipo, ¿qué puedes hacer para que Coco se sienta mejor?", pause=2.8, do=[("qmark", 1)]),
      E("pipo", "¡Ya sé! ¡Puedo compartir mis fresas con Coco!", pause=0.6, do=[("qmark", 0), ("pop", 4)]),
      E("tula", "Compartir es dar una parte de lo que tienes a otra persona. ¡Qué buena idea, Pipo!", pause=0.8),
      ]

SH1 = [E(None, None, pause=0.6, do=[("scene", "share", "fresa", 6, ["pipo", "pato"], "¡A REPARTIR!")], chap="Pipo comparte sus fresas"),
       E("pipo", "¡Vamos a repartir las fresas! Una para cada uno.", pause=0.5)]
for i in range(1, 7):
    SH1.append(E("pipo", "Una para mí…" if i % 2 else "…y una para Coco.", pause=0.45, do=[("rpop", i)]))
SH1 += [E("tula", "Amiguito, ¿cuántas fresas tiene ahora Coco? Cuéntalas.", pause=3.4, do=[("qmark", 1)]),
        E("pipo", "¡Tres! ¡Tres fresas para Coco y tres fresas para mí!", pause=0.8, do=[("qmark", 0), ("numeral", 3)]),
        E("tula", "¡Muy bien! Tres y tres. Así los dos tienen igual.", pause=0.8, do=[("confetti", 1)])]

S3 = [E(None, None, pause=0.8, do=[("scene", "story", "picnic",
                                    [ARBOL, CANASTA(), ("pato", None, 1000, 430, 250, 0, None), ("carafeliz", None, 1175, 300, 150, 0, None),
                                     ("corazon", None, 830, 560, 150, 1, None)],
                                    [(0, "¡COCO ESTÁ FELIZ!", "yellow"), (2, "¡QUÉ LINDO ES COMPARTIR!", "pink")])],
        chap="¡Todos felices!"),
      E("tula", "Coco comió sus fresas y se puso muy, muy feliz.", pause=0.5),
      E("tula", "Coco dijo: ¡gracias, Pipo! ¡Cuac, cuac!", pause=0.5),
      E("pipo", "¡De nada, Coco! ¿Y saben qué? ¡Ahora yo también me siento feliz!", pause=0.6, do=[("pop", 1)]),
      E("pipo", "Ya no siento nada raro en mi corazón. ¡Siento calorcito!", pause=0.6),
      E("tula", "Cuando compartimos, todos nos sentimos felices.", pause=0.6, do=[("pop", 2)]),
      E("pipo", "¡Pon una sonrisa grande, grande, como Coco!", pause=2.4, do=[("confetti", 1)]),
      ]

S4 = [E(None, None, pause=0.8, do=[("scene", "story", "picnic",
                                    [ARBOL, CANASTA(), ("pato", None, 920, 430, 220, 0, None), ("gato", None, 1170, 430, 220, 1, None)] +
                                    on_mantel("galleta", None, 2),
                                    [(0, "Y DESPUÉS…", "yellow"), (1, "¡MIAU, MIAU!", "orange"), (2, "¡GALLETAS!", "orange")])],
        chap="Llega Mimí, la gatita"),
      E("tula", "Un ratito después, llegó otra amiga. ¿Quién será esta vez?", pause=1.0),
      E("tula", "¡Era Mimí, la gatita! Mimí dijo: ¡miau, miau!", pause=0.5, do=[("pop", 1)]),
      E("pipo", "Di como la gatita: ¡miau, miau!", pause=2.0),
      E("tula", "Y yo, Tula, también llegué al picnic. ¡Y traje galletas de corazón!", pause=0.6, do=[("pop", 2)]),
      E("pipo", "¡Mmm, qué ricas! ¿Cuántas galletas trajiste, Tula?", pause=0.4),
      E("tula", "¡Seis galletas! Y ahora somos tres amigos para comer: Mimí, Pipo… y yo.", pause=0.6),
      E("pipo", "¿Y cómo hacemos para que a todos nos toque igual?", pause=2.4, do=[("qmark", 1)]),
      E("tula", "¡Las repartimos! Una para cada uno, una y otra vez.", pause=0.6, do=[("qmark", 0)]),
      ]

SH2 = [E(None, None, pause=0.6, do=[("scene", "share", "galleta", 6, ["tula", "gato", "pipo"], "¡ENTRE TRES!")], chap="Repartimos las galletas entre tres"),
       E("tula", "¡Ayúdanos a repartir! Di con nosotros: una para Tula, una para Mimí, una para Pipo.", pause=0.5)]
for i, w in zip(range(1, 7), ("Una para Tula…", "una para Mimí…", "y una para Pipo.", "Otra para Tula…", "otra para Mimí…", "y otra para Pipo.")):
    SH2.append(E("tula" if i % 3 != 0 else "pipo", w, pause=0.45, do=[("rpop", i)]))
SH2 += [E("pipo", "¿Cuántas galletas tiene cada uno? Cuenta las galletas de Mimí.", pause=3.4, do=[("qmark", 1)]),
        E("tula", "¡Dos! ¡Dos galletas para cada uno!", pause=0.8, do=[("qmark", 0), ("numeral", 2)]),
        E("pipo", "¡Qué rico picnic! ¡Compartir es más divertido con amigos!", pause=0.8, do=[("confetti", 1)])]

def dance(intro_who, intro, chap):
    return [E(None, None, pause=0.6, do=[("scene", "dance")], chap=chap), E(intro_who, intro, pause=15.0, do=[("dancing", 1)])]

# ---------- palabras mágicas ----------
MAGIC = [E(None, None, pause=0.6, do=[("scene", "cmd", [("¿QUIERES?", "cyan", None), ("¡POR FAVOR!", "pink", None),
                                                          ("¡GRACIAS!", "green", None), ("¡DE NADA!", "orange", None)], "PALABRAS MÁGICAS")],
           chap="Las palabras mágicas"),
         E("tula", "Para compartir hay unas palabras mágicas. ¡Repítelas con nosotros!", pause=0.6),
         E("pipo", "Cuando quieres ofrecer algo, preguntas: ¿quieres? Dilo tú: ¿quieres?", pause=2.4, do=[("rpop", 1)]),
         E("tula", "Cuando pides algo, dices: por favor. Dilo conmigo: ¡por favor!", pause=2.4, do=[("rpop", 2)]),
         E("pipo", "Cuando alguien comparte contigo, dices: ¡gracias! Dilo fuerte: ¡gracias!", pause=2.4, do=[("rpop", 3)]),
         E("tula", "Y cuando te dan las gracias, respondes: ¡de nada! Dilo tú: ¡de nada!", pause=2.4, do=[("rpop", 4)]),
         E("pipo", "¡Muy bien! ¡Ya sabes las palabras mágicas!", pause=1.0, do=[("confetti", 1)])]

# ---------- juegos ----------
SHQ = [E(None, None, pause=1.0, do=[("scene", "card", "¿CUÁNTOS LE TOCAN?", "cyan")], chap="Juego: ¿cuántos le tocan a cada uno?"),
       E("pipo", "¡A jugar! Vamos a repartir más cosas. Tú nos dices cuántas le tocan a cada uno.", pause=0.5)]
for ok, n, own, cn, intro, q, a, who in (
        ("banana", 4, ["tula", "pipo"], None, "Hay cuatro plátanos para Tula y para Pipo. ¡A repartir!", "¿Cuántos plátanos tiene cada uno?", "¡Dos! ¡Dos plátanos para cada uno!", "tula"),
        ("manzana", 3, ["pato", "gato", "pipo"], "red", "Hay tres manzanas para Coco, Mimí y Pipo. ¡A repartir!", "¿Cuántas manzanas tiene cada uno?", "¡Una! ¡Una manzana para cada uno!", "pipo"),
        ("globo", 6, ["tula", "pato", "gato"], None, "Ahora hay seis globos para Tula, Coco y Mimí. ¡A repartir!", "¿Cuántos globos tiene cada uno?", "¡Dos! ¡Dos globos para cada uno!", "tula")):
    SHQ += [E(None, None, pause=0.5, do=[("scene", "share", ok, n, own, "¿CUÁNTOS LE TOCAN?", cn)]),
            E(who, intro, pause=0.6 + n * 0.55, do=[("sc", 1)]),
            E(other(who), q, pause=3.4, do=[("qmark", 1)]),
            E(who, a, pause=1.0, do=[("qmark", 0), ("numeral", n // len(own))])]

FEEL = [E(None, None, pause=1.0, do=[("scene", "card", "¿FELIZ O TRISTE?", "yellow")], chap="Juego: ¿cómo se siente?"),
        E("tula", "¡Otro juego! Te contamos algo… y tú nos dices si la carita está feliz o triste.", pause=0.5)]
for side, lab, cn, q, a, extra, who in (
        ("B", "¡TRISTE!", "blue", "Mimí quería jugar, pero nadie le prestó la pelota. ¿Cómo se siente Mimí?", "¡Triste! Pobre Mimí.", "¿Qué podemos hacer? ¡Prestarle la pelota y jugar todos juntos!", "tula"),
        ("A", "¡FELIZ!", "yellow", "Coco le regaló una flor a Tula. ¿Cómo se siente Tula?", "¡Feliz! ¡Muy feliz!", "¡Gracias, Coco! ¡Qué linda flor!", "pipo"),
        ("A", "¡FELIZ!", "yellow", "Y tú, amiguito, cuando compartes tus juguetes, ¿cómo te sientes?", "¡Feliz! ¡Compartir nos hace felices!", "¡Dale un abrazo a quien juega contigo!", "tula")):
    FEEL += [E(None, None, pause=0.6, do=[("scene", "opp1", "cara", side, lab, cn, "¿FELIZ O TRISTE?")]),
             E(who, q, pause=3.2, do=[("qmark", 1)]),
             E(other(who), a, pause=0.5, do=[("qmark", 0), ("reveal", 1)]),
             E(who, extra, pause=1.0)]

QUIZ = [E(None, None, pause=1.0, do=[("scene", "card", "¿CUÁNTOS HAY?", "orange")], chap="Juego: ¿cuántos hay?"),
        E("pipo", "¡Ahora a contar! Cuenta con tu dedito.", pause=0.5)]
for n, ok, q, a, who in ((5, "fresa", "¿Cuántas fresas quedaron en la canasta?", "¡Cinco! ¡Cinco fresas para compartir!", "tula"),
                         (4, "galleta", "¿Cuántas galletas de corazón hay?", "¡Cuatro! ¡Cuatro galletas!", "pipo"),
                         (3, "pato", "Coco trajo a sus hermanitos. ¿Cuántos patitos hay?", "¡Tres! ¡Tres patitos! ¡Cuac, cuac, cuac!", "tula")):
    QUIZ += [E(None, None, pause=0.6, do=[("scene", "quiz", n, ok)]),
             E(who, q, pause=3.6, do=[("qmark", 1), ("popall", 1)]),
             E(other(who), a, pause=0.9, do=[("qmark", 0), ("numeral", n)])]

# ---------- repaso del cuento ----------
REVIEW = [E(None, None, pause=0.8, do=[("scene", "story", "picnic",
                                        [ARBOL, CANASTA()] + on_mantel("fresa", None, 1, 3) +
                                        [("pato", None, 1000, 430, 250, 2, None), ("caratriste", None, 1175, 300, 150, 2, 3),
                                         ("carafeliz", None, 1175, 300, 150, 3, None), ("corazon", None, 830, 560, 150, 4, None)],
                                        [(0, "¿TE ACUERDAS?", "yellow"), (1, "PIPO ENCONTRÓ FRESAS", "red"), (2, "COCO ESTABA TRISTE", "cyan"),
                                         (3, "¡PIPO COMPARTIÓ!", "pink"), (4, "¡TODOS FELICES!", "yellow")])],
            chap="Repaso del cuento"),
          E("tula", "¡Repasemos el cuento! ¿Te acuerdas qué encontró Pipo en la canasta?", pause=3.0, do=[("qmark", 1)]),
          E("pipo", "¡Fresas! ¡Seis fresas rojas!", pause=0.6, do=[("qmark", 0), ("pop", 1)]),
          E("tula", "Al principio, Pipo no quería compartir. Y Coco, el patito, se puso…", pause=2.6, do=[("pop", 2)]),
          E("pipo", "¡Triste! Coco se puso triste.", pause=0.6),
          E("tula", "Entonces Pipo tuvo una gran idea. ¿Qué hizo Pipo?", pause=2.8, do=[("qmark", 1)]),
          E("pipo", "¡Compartí mis fresas! Tres para Coco y tres para mí.", pause=0.6, do=[("qmark", 0), ("pop", 3)]),
          E("tula", "Y al final, ¿cómo se sintieron todos?", pause=2.6, do=[("qmark", 1)]),
          E("pipo", "¡Felices! ¡Todos felices!", pause=0.5, do=[("qmark", 0), ("pop", 4)]),
          E("tula", "¡Bravo! Recuerda: compartir es dar una parte de lo que tienes. ¡Y nos hace felices a todos!", pause=2.5, do=[("confetti", 1)])]

OUTRO = [
    E(None, None, pause=0.6, do=[("scene", "bye")], chap="Despedida"),
    E("pipo", "¡Lo hiciste muy, muy bien, amiguito!"),
    E("tula", "Una última pregunta: hoy, ¿con quién vas a compartir tus juguetes?", pause=3.0),
    E("pipo", "¡Con tu hermanito, con un amigo, o con mamá y papá! ¡Y no olvides las palabras mágicas!", pause=0.8),
    E("tula", "Nos vemos en el próximo cuento. ¡Adiós!"),
    E("pipo", "¡Chau, chau! ¡Pío, pío!", pause=1.0),
    E(None, None, pause=8.0, do=[("scene", "end")]),
]

def build():
    ev = list(INTRO) + S1 + COUNT + S2 + SH1 + S3
    ev += dance("pipo", "¡Qué lindo cuento! ¡Hagamos una pausa para bailar la danza de los amigos!", "Pausa para bailar")
    ev += S4 + SH2 + MAGIC + SHQ + FEEL
    ev += dance("tula", "¡Muy bien! ¡A bailar otra vez con todos los amigos!", "¡A bailar otra vez!")
    ev += QUIZ + REVIEW + OUTRO
    return ev

if __name__ == "__main__":
    ev = build(); words = sum(len(e["text"].split()) for e in ev if e["text"])
    print(len(ev), "eventos,", words, "palabras,", round(sum(e["pause"] for e in ev), 1), "s de pausas")
