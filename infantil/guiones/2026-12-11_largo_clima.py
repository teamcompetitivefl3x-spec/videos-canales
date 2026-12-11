# Episodio infantil: "¿Qué tiempo hace hoy? El clima con Tula y Pipo" (largo, 2026-12-11) — sol, nubes, lluvia, tormenta, arcoíris, viento y nieve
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
TITLE = ("¿QUÉ TIEMPO", "HACE HOY?")
THUMB = {"lines": ("¿QUÉ TIEMPO", "HACE HOY?"), "objs": ["solcara", "lluvia", "muneco"], "x": (820, 1360), "y": 650, "size": 270}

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
    E("pipo", "Tula, hoy quiero salir a volar… pero, ¿qué tiempo hace afuera?", pause=0.6),
    E("tula", "¡Buena pregunta! Hoy vamos a aprender el tiempo: el sol, la lluvia, el viento… ¡y la nieve!", pause=0.6,
      do=[("scene", "card", "¿QUÉ TIEMPO HACE?", "cyan", ["solcara", "lluvia", "viento", "copo"])]),
    E("pipo", "¡Y qué ropa nos ponemos cada día! ¿Listo? ¡Miremos por la ventana!", pause=0.8),
]

# ---------- sol ----------
SUN = [E(None, None, pause=1.0, do=[("scene", "wx", "sol", "¡HACE SOL!", "yellow", ["gafas", "sombrero", "vaso_lleno"])], chap="¡Hace sol!"),
       E("tula", "Mira el cielo. ¿Qué ves? ¿Qué tiempo hace?", pause=2.8, do=[("qmark", 1)]),
       E("pipo", "¡Hace sol! ¡El sol brilla mucho!", pause=0.7, do=[("qmark", 0), ("reveal", 1)]),
       E("tula", "Cuando hace sol, hace calor. ¡Podemos jugar afuera, en el parque!", pause=0.6),
       E("pipo", "¿Y qué nos ponemos cuando hace sol?", pause=2.2),
       E("tula", "¡Unas gafas de sol, para cuidar los ojitos!", pause=0.6, do=[("pop", 1)]),
       E("pipo", "¡Un sombrero, para cuidar la cabeza!", pause=0.6, do=[("pop", 2)]),
       E("tula", "Y tomamos mucha agua fresca. ¡Glu, glu, glu!", pause=0.7, do=[("pop", 3)]),
       E("pipo", "¡Uf, qué calor! Abanícate con la mano, así: ¡fiu, fiu, fiu!", pause=2.6)]

# ---------- nublado ----------
CLOUD = [E(None, None, pause=1.2, do=[("scene", "wx", "nublado", "¡ESTÁ NUBLADO!", "cyan")], chap="Está nublado"),
         E("pipo", "¡Uy! ¿Y ahora? ¿Dónde está el sol?", pause=2.6, do=[("qmark", 1)]),
         E("tula", "¡Se escondió detrás de las nubes! Está nublado.", pause=0.7, do=[("qmark", 0), ("reveal", 1)]),
         E("tula", "Cuando está nublado, hay muchas nubes grises en el cielo.", pause=0.6),
         E("pipo", "¡Juguemos a las escondidas con el sol! Tápate los ojos… ¿dónde está el sol?", pause=1.8),
         E("tula", "¡Aquí está! ¡Cucú!", pause=0.8),
         E(None, None, pause=0.6, do=[("scene", "count", 5, "nubegris")], chap="¡Contamos nubes!"),
         E("pipo", "¡Mira cuántas nubes grises! Cuéntalas conmigo.", pause=0.5)]
for i in range(1, 6):
    CLOUD.append(E("pipo" if i % 2 else "tula", WORDS[i].capitalize() + ".", pause=0.6, do=[("pop", i)]))
CLOUD += [E("tula", "¡Cinco nubes! Y cuando hay muchas nubes grises… ¡puede llover!", pause=0.9, do=[("numeral", 5)])]

# ---------- lluvia ----------
RAIN = [E(None, None, pause=0.6, do=[("scene", "wx", "lluvia", "¡LLUEVE!", "blue", ["paraguas", "botas"])], chap="¡Llueve!"),
        E(None, None, pause=2.2, do=[("sa", 1)]),
        E("tula", "¡Escucha! ¿Qué es ese ruido? Plic, ploc, plic, ploc… ¿Qué tiempo hace?", pause=2.6, do=[("qmark", 1)]),
        E("pipo", "¡Está lloviendo! ¡Caen gotitas de agua del cielo!", pause=0.7, do=[("qmark", 0), ("reveal", 1)]),
        E("tula", "Haz la lluvia con tus deditos: plic, ploc, plic, ploc.", pause=2.6),
        E("pipo", "¿Y qué nos ponemos cuando llueve?", pause=2.2),
        E("tula", "¡Un paraguas, para no mojarnos!", pause=0.6, do=[("pop", 1)]),
        E("pipo", "¡Y botas de lluvia, para saltar en los charcos! ¡Chap, chap!", pause=0.7, do=[("pop", 2)]),
        E("tula", "La lluvia es muy buena: les da agua a las plantas, a los árboles y a las flores.", pause=0.8),
        E(None, None, pause=0.6, do=[("scene", "count", 6, "gota")], chap="¡Contamos gotitas!"),
        E("tula", "¡Cuenta las gotitas conmigo!", pause=0.5)]
for i in range(1, 7):
    RAIN.append(E("tula" if i % 2 else "pipo", WORDS[i].capitalize() + ".", pause=0.55, do=[("pop", i)]))
RAIN += [E("pipo", "¡Seis gotitas de lluvia! ¡Plic, ploc!", pause=0.9, do=[("numeral", 6)])]

# ---------- tormenta y arcoíris ----------
STORM = [E(None, None, pause=1.0, do=[("scene", "wx", "tormenta", "¡TORMENTA!", "purple")], chap="¡Una tormenta!"),
         E("tula", "Mira, el cielo se puso muy oscuro… ¿Qué pasa?", pause=0.6),
         E(None, None, pause=2.2, do=[("sa", 1)]),
         E("pipo", "¡Pum! ¡Un trueno! ¡Es una tormenta!", pause=0.7, do=[("reveal", 1)]),
         E("tula", "En una tormenta hay mucha lluvia, relámpagos que brillan y truenos que suenan fuerte.", pause=0.6),
         E("pipo", "¿A ti te dan un poquito de miedo los truenos? ¡A mí sí!", pause=1.8),
         E("tula", "No pasa nada, Pipo. Nos quedamos en casa, calentitos, y abrazamos a mamá o a papá.", pause=0.8),
         E("pipo", "Hagamos el trueno con las manos en las piernas: ¡pum, pum, pum!", pause=2.6),
         E("tula", "Y la tormenta se va… se va… ¡y vuelve a salir el sol!", pause=0.8)]

RB_IT = [("red", "¡ROJO!", "¡Rojo!"), ("orange", "¡NARANJA!", "¡Naranja!"), ("yellow", "¡AMARILLO!", "¡Amarillo!"),
         ("green", "¡VERDE!", "¡Verde!"), ("blue", "¡AZUL!", "¡Azul!"), ("purple", "¡MORADO!", "¡Morado!")]
RAINBOW_EV = [E(None, None, pause=0.8, do=[("scene", "rainbow", [(c, n) for c, n, _ in RB_IT])], chap="¡El arcoíris!"),
              E("pipo", "¡Oh, mira! Cuando sale el sol después de la lluvia… ¡aparece el arcoíris!", pause=0.6),
              E("tula", "Digamos sus colores juntos.", pause=0.6)]
for i, (_, _, w) in enumerate(RB_IT, 1):
    RAINBOW_EV.append(E("tula" if i % 2 else "pipo", w, pause=1.1, do=[("rpop", i)]))
RAINBOW_EV.append(E("pipo", "¡Qué lindo arcoíris de colores!", pause=1.6, do=[("confetti", 1)]))

# ---------- viento ----------
WIND = [E(None, None, pause=0.6, do=[("scene", "wx", "viento", "¡HACE VIENTO!", "cyan", ["cometa", "hoja"])], chap="¡Hace viento!"),
        E(None, None, pause=1.8, do=[("sa", 1)]),
        E("pipo", "¡Uy, uy, uy! ¡Las hojas vuelan! ¿Qué tiempo hace ahora?", pause=2.6, do=[("qmark", 1)]),
        E("tula", "¡Hace viento! El viento sopla y mueve las hojas de los árboles.", pause=0.7, do=[("qmark", 0), ("reveal", 1)]),
        E("pipo", "¡Sopla como el viento! ¡Fuuu, fuuu!", pause=2.4),
        E("tula", "Con el viento podemos volar una cometa. ¡Mira cómo sube!", pause=0.6, do=[("pop", 1)]),
        E("pipo", "¡Y las hojas bailan en el aire!", pause=0.6, do=[("pop", 2)]),
        E("tula", "Mueve los brazos como los árboles cuando sopla el viento. ¡De un lado… al otro!", pause=3.0)]

# ---------- nieve ----------
SNOW = [E(None, None, pause=0.6, do=[("scene", "wx", "nieve", "¡NIEVA!", "cyan", ["gorrolana", "bufanda", "guante"])], chap="¡Nieva!"),
        E(None, None, pause=1.4, do=[("sa", 1)]),
        E("tula", "¡Uy, qué frío! Mira lo que cae del cielo… ¿Qué tiempo hace?", pause=2.6, do=[("qmark", 1)]),
        E("pipo", "¡Está nevando! ¡Caen copos de nieve blancos!", pause=0.7, do=[("qmark", 0), ("reveal", 1)]),
        E("tula", "La nieve es agua muy, muy fría. Y cuando hace frío… ¡temblamos!", pause=0.6),
        E("pipo", "¡Tiembla de frío conmigo! ¡Uy, uy, uy, qué frío!", pause=2.2),
        E("tula", "¿Qué nos ponemos cuando hace frío?", pause=2.2),
        E("pipo", "¡Un gorro de lana!", pause=0.6, do=[("pop", 1)]),
        E("tula", "¡Una bufanda calentita!", pause=0.6, do=[("pop", 2)]),
        E("pipo", "¡Y guantes para las manos!", pause=0.8, do=[("pop", 3)]),
        E(None, None, pause=0.6, do=[("scene", "fruit", "muneco", "guess", "¡MUÑECO DE NIEVE!", "cyan", "¿QUÉ ES?")]),
        E("tula", "¿Y qué podemos hacer con la nieve? Mira esta sombra… ¿Qué es?", pause=2.8, do=[("qmark", 1)]),
        E("pipo", "¡Un muñeco de nieve! Con su nariz de zanahoria.", pause=0.7, do=[("qmark", 0), ("reveal", 1)]),
        E("tula", "¡Hagamos uno juntos! Una bola grande… una bola chiquita… ¡y un sombrero!", pause=2.2)]

# ---------- juegos ----------
WXQ = [E(None, None, pause=1.0, do=[("scene", "quiz_intro")], chap="Juego: ¿qué tiempo hace?"),
       E("pipo", "¡A jugar! Mira el cielo y dime: ¿qué tiempo hace?", pause=0.8)]
for tipo, lab, cn, a, who, snd in (("nieve", "¡NIEVA!", "cyan", "¡Nieva! ¡Caen copos de nieve!", "tula", False),
                                   ("sol", "¡HACE SOL!", "yellow", "¡Hace sol! ¡Qué calor!", "pipo", False),
                                   ("lluvia", "¡LLUEVE!", "blue", "¡Llueve! ¡Plic, ploc!", "tula", True),
                                   ("viento", "¡HACE VIENTO!", "cyan", "¡Hace viento! ¡Fuuu!", "pipo", True)):
    WXQ += [E(None, None, pause=0.5, do=[("scene", "wx", tipo, lab, cn)])]
    if snd: WXQ += [E(None, None, pause=1.0, do=[("sa", 1)])]
    WXQ += [E(who, "¿Qué tiempo hace?", pause=3.0, do=[("qmark", 1)]),
            E(other(who), a, pause=1.0, do=[("qmark", 0), ("reveal", 1)])]

WEAR = [E(None, None, pause=1.0, do=[("scene", "card", "¿QUÉ NOS PONEMOS?", "pink", ["paraguas", "gafas", "gorrolana"])], chap="Juego: ¿qué nos ponemos?"),
        E("tula", "¡Otro juego! Mira qué tiempo hace… y elige qué nos ponemos.", pause=0.6)]
for sk, opts, idx, lab, cn, q, a, who in (
        ("lluvia", ["gafas", "paraguas", "bufanda"], 1, "¡EL PARAGUAS!", "blue", "Está lloviendo. ¿Qué nos ponemos?", "¡El paraguas! Así no nos mojamos.", "tula"),
        ("copo", ["sombrero", "vaso_lleno", "gorrolana"], 2, "¡EL GORRO DE LANA!", "cyan", "Está nevando y hace mucho frío. ¿Qué nos ponemos?", "¡El gorro de lana! Para tener la cabeza calentita.", "pipo"),
        ("solcara", ["guante", "gafas", "botas"], 1, "¡LAS GAFAS DE SOL!", "yellow", "Hace mucho sol. ¿Qué nos ponemos?", "¡Las gafas de sol! Para cuidar los ojitos.", "tula"),
        ("lluvia", ["botas", "bufanda", "sombrero"], 0, "¡LAS BOTAS!", "green", "Hay charcos por todas partes. ¿Qué nos ponemos en los pies?", "¡Las botas de lluvia! ¡Chap, chap!", "pipo")):
    WEAR += [E(None, None, pause=0.6, do=[("scene", "efind", sk, opts, idx, lab, cn, "¿QUÉ NOS PONEMOS?")]),
             E(who, q, pause=3.4, do=[("qmark", 1)]),
             E(other(who), a, pause=1.0, do=[("qmark", 0), ("reveal", 1)])]

QUIZ = [E(None, None, pause=1.0, do=[("scene", "card", "¿CUÁNTOS HAY?", "yellow", ["copo", "paraguas", "muneco"])], chap="Juego: ¿cuántos hay?"),
        E("pipo", "¡Ahora a contar! Mira bien y dime cuántos hay.", pause=0.8)]
for n, ok, q, a, who in ((4, "copo", "¿Cuántos copos de nieve hay?", "¡Cuatro! ¡Cuatro copos de nieve!", "tula"),
                         (3, "paraguas", "¿Cuántos paraguas hay?", "¡Tres! ¡Tres paraguas de colores!", "pipo"),
                         (2, "muneco", "¿Cuántos muñecos de nieve hay?", "¡Dos! ¡Dos muñecos de nieve!", "tula")):
    QUIZ += [E(None, None, pause=0.8, do=[("scene", "quiz", n, ok)]),
             E(who, q, pause=3.6, do=[("qmark", 1), ("popall", 1)]),
             E(other(who), a, pause=0.9, do=[("qmark", 0), ("numeral", n)])]

ODD = [E(None, None, pause=1.0, do=[("scene", "card", "¿CUÁL ES DIFERENTE?", "orange")], chap="Juego: ¿cuál es diferente?"),
       E("tula", "¡Busca el que es diferente!", pause=0.6)]
for items, oi, lab, cn, a, who in (([("copo", None, 1), ("copo", None, 1), ("solcara", None, 1), ("copo", None, 1)], 2, "¡EL SOL!", "yellow",
                                    "¡El sol! Los copos de nieve son fríos… y el sol es calentito.", "pipo"),
                                   ([("paraguas", None, 1), ("gafas", None, 1), ("paraguas", None, 1), ("paraguas", None, 1)], 1, "¡LAS GAFAS!", "pink",
                                    "¡Las gafas de sol! Los paraguas son para la lluvia.", "tula")):
    ODD += [E(None, None, pause=0.6, do=[("scene", "odd", items, oi, lab, cn)]),
            E(who, "¿Cuál es diferente?", pause=3.4, do=[("qmark", 1)]),
            E(other(who), a, pause=1.0, do=[("qmark", 0), ("reveal", 1)])]

GONE = [E(None, None, pause=1.0, do=[("scene", "card", "¿QUÉ FALTA?", "purple")], chap="Juego: ¿qué falta?"),
        E("pipo", "¡Un juego de memoria! Mira bien… cierra los ojitos… ¿y qué falta?", pause=0.6)]
for objs, mi, lab, cn, look, q, a, who in (([("solcara", None), ("lluvia", None), ("copo", None)], 1, "¡LA LLUVIA!", "blue",
                                            "Mira bien: el sol, la lluvia y la nieve.", "¿Qué falta?", "¡La lluvia! ¡Plic, ploc!", "tula"),
                                           ([("paraguas", None), ("bufanda", None), ("sombrero", None), ("botas", None)], 2, "¡EL SOMBRERO!", "orange",
                                            "Ahora son cuatro: un paraguas, una bufanda, un sombrero y unas botas.", "¿Qué falta ahora?", "¡El sombrero! El sombrero para el sol.", "pipo")):
    GONE += [E(None, None, pause=0.5, do=[("scene", "gone", objs, mi, lab, cn)]),
             E(who, look, pause=1.2),
             E(other(who), "¡Cierra los ojitos!", pause=1.6, do=[("sa", 1)]),
             E(who, q, pause=3.0, do=[("sb", 1), ("qmark", 1)]),
             E(other(who), a, pause=1.0, do=[("qmark", 0), ("reveal", 1)])]

REV_IT = [("solcara", "SOL", "¡Hace sol!"), ("solnube", "NUBLADO", "¡Está nublado!"), ("lluvia", "LLUVIA", "¡Llueve: plic, ploc!"),
          ("tormenta", "TORMENTA", "¡Tormenta: pum, pum!"), ("arcoiris", "ARCOÍRIS", "¡El arcoíris de colores!"),
          ("viento", "VIENTO", "¡Hace viento: fuuu!"), ("copo", "NIEVE", "¡Nieva! ¡Qué frío!")]
REVIEW = [E(None, None, pause=1.0, do=[("scene", "freview", [(s, n) for s, n, _ in REV_IT])], chap="Repaso: ¿qué tiempo hace?"),
          E("tula", "¡Repasemos todo el tiempo que aprendimos! Dilo conmigo.", pause=0.6)]
for i, (_, _, line) in enumerate(REV_IT, 1):
    REVIEW.append(E("tula" if i % 2 else "pipo", line, pause=1.3, do=[("rpop", i)]))
REVIEW.append(E("pipo", "¡Bravo! ¡Ya sabes qué tiempo hace!", pause=2.0, do=[("confetti", 1)]))

OUTRO = [
    E(None, None, pause=0.6, do=[("scene", "bye")], chap="Despedida"),
    E("tula", "¡Lo hiciste muy, muy bien, amiguito!"),
    E("pipo", "Hoy aprendimos el sol, las nubes, la lluvia, el viento, la nieve… ¡y el arcoíris!", pause=0.6),
    E("tula", "Ahora ve a la ventana con mamá o papá, y mira: ¿qué tiempo hace hoy?", pause=2.4),
    E("pipo", "¡Y elige bien tu ropa! Nos vemos en el próximo video. ¡Adiós!"),
    E("tula", "¡Chau, chau, amiguitos!", pause=0.4),
    E("pipo", "¡Pío, pío!", pause=1.0),
    E(None, None, pause=8.0, do=[("scene", "end")]),
]

def build():
    ev = list(INTRO) + SUN + CLOUD + RAIN
    ev += dance("pipo", "¡Hagamos una pausa para bailar bajo la lluvia! Salta en los charcos… ¡chap, chap! ¡Y gira con tu paraguas!", "Pausa para bailar bajo la lluvia")
    ev += STORM + RAINBOW_EV + WIND + SNOW
    ev += dance("tula", "¡A bailar otra vez! Gira, gira como un copo de nieve… y sopla como el viento: ¡fuuu!", "¡A bailar otra vez!")
    ev += WXQ + WEAR + QUIZ + ODD + GONE + REVIEW + OUTRO
    return ev

if __name__ == "__main__":
    ev = build(); words = sum(len(e["text"].split()) for e in ev if e["text"])
    print(len(ev), "eventos,", words, "palabras,", round(sum(e["pause"] for e in ev), 1), "s de pausas")
