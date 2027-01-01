# Episodio infantil: "¡Los meses del año con Tula y Pipo!" (largo, 2027-01-01): los 12 meses, en orden, con un juego para cada mes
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
WORDS = ["cero", "uno", "dos", "tres", "cuatro", "cinco", "seis", "siete", "ocho", "nueve", "diez", "once", "doce"]
TITLE = ("¡LOS MESES", "DEL AÑO!")
THUMB = {"lines": ("¡LOS MESES", "DEL AÑO!"), "objs": ["mes_1", "globo", "mes_12"], "x": (850, 1320), "y": 640, "sizes": [270, 230, 270]}

MN = ["", "enero", "febrero", "marzo", "abril", "mayo", "junio", "julio", "agosto", "septiembre", "octubre", "noviembre", "diciembre"]

def E(who=None, text=None, pause=0.35, do=None, chap=None):
    e = dict(who=who, text=text, pause=pause, do=do or [])
    if chap: e["chap"] = chap
    return e

def other(w): return "tula" if w == "pipo" else "pipo"

INTRO = [
    E(None, None, pause=4.5, do=[("scene", "title")], chap="Hola, Tula y Pipo"),
    E("tula", "¡Hola, amiguitos! Soy Tula, la tortuga.", do=[("scene", "hello")]),
    E("pipo", "¡Y yo soy Pipo, el pajarito! ¡Pío, pío!"),
    E("pipo", "Tula, Tula, ¿qué vamos a aprender hoy?"),
    E("tula", "¡Hoy vamos a aprender los meses del año!", pause=0.6,
      do=[("scene", "card", "¡LOS MESES DEL AÑO!", "orange", ["mes_1", "mes_6", "mes_12"])]),
    E("pipo", "¿Los meses? ¿Qué es un mes?"),
    E("tula", "Un mes es un grupo de muchos días. Y cuando juntamos todos los meses… ¡tenemos un año entero!"),
    E("pipo", "¡Un año! En un año cumplimos años, ¿verdad?"),
    E("tula", "¡Sí! Cada año crecemos un poquito. ¿Cuántos años tienes tú? Muéstrame con tus deditos.", pause=2.6),
    E("pipo", "¡Qué grande! Tula, ¿y cuántos meses tiene un año?"),
    E("tula", "¡Vamos a contarlos! Cuenta con tus deditos.", pause=0.6),
]

COUNT = [E(None, None, pause=0.6, do=[("scene", "year", 12, None, None, "count")], chap="¿Cuántos meses tiene el año?")]
for i in range(1, 13):
    COUNT.append(E("tula" if i % 2 else "pipo", "¡" + WORDS[i].capitalize() + "!", pause=0.5, do=[("rpop", i)]))
COUNT += [
    E("pipo", "¡Doce! ¡El año tiene doce meses!", pause=0.6, do=[("confetti", 1)]),
    E("tula", "¡Doce! Son muchos, ¿verdad? Diez deditos… ¡y dos más!", pause=1.2),
    E("pipo", "¡Ahora vamos a conocerlos uno por uno!", pause=0.6),
]

def song(chap, intro_who, intro, fast=False):
    ev = [E(None, None, pause=0.5, do=[("scene", "year", 12, None, None, "names")], chap=chap),
          E(intro_who, intro, pause=0.7)]
    for i in range(1, 13):
        ev.append(E("tula" if i % 2 else "pipo", "¡" + MN[i].capitalize() + "!", pause=0.3 if fast else 0.55, do=[("rpop", i)]))
    return ev

# Cada mes: (sprites, [(quién, texto, pausa[, "pop1"|"pop2"|"q"])...])
MONTH = {
    1: ([("globo", "red"), ("estrella", "yellow")], [
        ("tula", "El primer mes del año es… ¡enero!", 0.5),
        ("pipo", "Enero es el mes número uno. Dilo conmigo: ¡enero!", 2.0),
        ("tula", "En enero empieza el año nuevo. ¡Inflamos globos para festejar!", 0.6, "pop1"),
        ("pipo", "¡Y las estrellitas brillan! Aplaude conmigo: ¡feliz año nuevo!", 2.6, "pop2"),
        ("tula", "Después de enero viene… ¿qué mes viene?", 2.8, "q"),
    ]),
    2: ([("corazon", "pink")], [
        ("pipo", "¡Febrero! El mes número dos.", 0.5),
        ("tula", "Fe… bre… ro. Dilo conmigo: ¡febrero!", 2.0),
        ("pipo", "En febrero hacemos corazones de papel para nuestros amigos.", 0.6, "pop1"),
        ("tula", "Haz un corazón con tus manitos… ¡y dale un abrazo a alguien que quieres!", 3.0),
        ("pipo", "¡Qué lindo! Después de febrero viene… ¿qué mes viene?", 2.8, "q"),
    ]),
    3: ([("cometa", "orange")], [
        ("tula", "¡Marzo! El mes número tres.", 0.5),
        ("pipo", "Dilo conmigo: ¡marzo!", 2.0),
        ("tula", "En marzo salimos al parque a volar la cometa.", 0.6, "pop1"),
        ("pipo", "Sopla el viento… Mueve tus brazos como el viento: ¡fuuu, fuuu!", 3.0),
        ("tula", "¡La cometa vuela alto! Después de marzo viene… ¿qué mes viene?", 2.8, "q"),
    ]),
    4: ([("paraguas", None), ("lluvia", None)], [
        ("pipo", "¡Abril! El mes número cuatro.", 0.5),
        ("tula", "Dilo conmigo: ¡abril!", 2.0),
        ("pipo", "En abril abrimos el paraguas de colores…", 0.6, "pop1"),
        ("tula", "¡Porque caen gotitas de lluvia! Haz la lluvia con tus deditos: plic, plic, plic.", 3.0, "pop2"),
        ("pipo", "Después de abril viene… ¿qué mes viene?", 2.8, "q"),
    ]),
    5: ([("regadera", "green"), ("flor", "pink")], [
        ("tula", "¡Mayo! El mes número cinco.", 0.5),
        ("pipo", "Dilo conmigo: ¡mayo!", 2.0),
        ("tula", "En mayo regamos las plantitas del jardín.", 0.6, "pop1"),
        ("pipo", "¡Mira cómo crece la flor! Crece, crece, crece… ¡estírate como una flor!", 3.0, "pop2"),
        ("tula", "Después de mayo viene… ¿qué mes viene?", 2.8, "q"),
    ]),
    6: ([("barco", None), ("pez", "orange")], [
        ("pipo", "¡Junio! El mes número seis.", 0.5),
        ("tula", "Dilo conmigo: ¡junio!", 2.0),
        ("pipo", "En junio jugamos con un barquito en el agua.", 0.6, "pop1"),
        ("tula", "¡Y nadamos como pececitos! Mueve tus manos así: glu, glu, glu.", 3.0, "pop2"),
        ("pipo", "¡Ya vamos por la mitad del año! Seis meses. ¡Hagamos una pausa!", 0.6),
    ]),
    7: ([("tambor", "blue")], [
        ("tula", "¡Julio! El mes número siete.", 0.5),
        ("pipo", "Dilo conmigo: ¡julio!", 2.0),
        ("tula", "En julio hacemos música con el tambor.", 0.6, "pop1"),
        ("pipo", "Toca el tambor en tus piernas: ¡pum, pum, pum! ¡Pum, pum, pum!", 3.0),
        ("tula", "¡Muy bien! Después de julio viene… ¿qué mes viene?", 2.8, "q"),
    ]),
    8: ([("cohete", None), ("luna", None)], [
        ("pipo", "¡Agosto! El mes número ocho.", 0.5),
        ("tula", "Dilo conmigo: ¡agosto!", 2.0),
        ("pipo", "En agosto jugamos a viajar en un cohete…", 0.6, "pop1"),
        ("tula", "¡Hasta la luna! Cuenta conmigo: tres, dos, uno… ¡despegue!", 3.0, "pop2"),
        ("pipo", "¡Fiuuu! Después de agosto viene… ¿qué mes viene?", 2.8, "q"),
    ]),
    9: ([("libro", "lime")], [
        ("tula", "¡Septiembre! El mes número nueve.", 0.5),
        ("pipo", "Sep… tiem… bre. ¡Es una palabra larga! Dilo conmigo: ¡septiembre!", 2.0),
        ("tula", "En septiembre leemos un cuento muy lindo.", 0.6, "pop1"),
        ("pipo", "Abre tus manos como un libro… y pasa la página. ¡Había una vez!", 3.0),
        ("tula", "Después de septiembre viene… ¿qué mes viene?", 2.8, "q"),
    ]),
    10: ([("mariposa", None)], [
        ("pipo", "¡Octubre! El mes número diez.", 0.5),
        ("tula", "Dilo conmigo: ¡octubre!", 2.0),
        ("pipo", "En octubre miramos a las mariposas de colores.", 0.6, "pop1"),
        ("tula", "Mueve tus brazos como alas… ¡y vuela como una mariposa!", 3.0),
        ("pipo", "¡Qué bien vuelas! Después de octubre viene… ¿qué mes viene?", 2.8, "q"),
    ]),
    11: ([("paleta", None)], [
        ("tula", "¡Noviembre! El mes número once.", 0.5),
        ("pipo", "Dilo conmigo: ¡noviembre!", 2.0),
        ("tula", "En noviembre pintamos un dibujo con muchos colores.", 0.6, "pop1"),
        ("pipo", "Mueve tu mano como un pincel: arriba… y abajo. Arriba… y abajo.", 3.0),
        ("tula", "¡Qué lindo dibujo! Después de noviembre viene… ¿qué mes viene?", 2.8, "q"),
    ]),
    12: ([("arbolnav", None), ("regalo", "red")], [
        ("pipo", "¡Diciembre! El mes número doce. ¡El último mes del año!", 0.5),
        ("tula", "Dilo conmigo: ¡diciembre!", 2.0),
        ("pipo", "En diciembre hay fiestas en familia. ¡Decoramos el arbolito!", 0.6, "pop1"),
        ("tula", "¡Y compartimos regalos! Dale un abrazo grande a tu familia.", 3.0, "pop2"),
        ("pipo", "Y después de diciembre… ¡vuelve enero! Y empieza un año nuevo otra vez.", 0.8),
    ]),
}
CHAPS = {1: "Enero: ¡año nuevo!", 2: "Febrero: ¡corazones!", 3: "Marzo: ¡a volar la cometa!", 4: "Abril: ¡el paraguas!",
         5: "Mayo: ¡a regar las flores!", 6: "Junio: ¡el barquito!", 7: "Julio: ¡a tocar el tambor!", 8: "Agosto: ¡el cohete!",
         9: "Septiembre: ¡un cuento!", 10: "Octubre: ¡mariposas!", 11: "Noviembre: ¡a pintar!", 12: "Diciembre: ¡fiestas en familia!"}

def month_segment(i):
    objs, lines = MONTH[i]
    ev = [E(None, None, pause=0.9, do=[("scene", "month", i, objs, False)], chap=CHAPS[i])]
    for ln in lines:
        who, txt, p = ln[:3]; tag = ln[3] if len(ln) > 3 else None
        do = {"pop1": [("pop", 1)], "pop2": [("pop", 2)], "q": [("qmark", 1)]}.get(tag, [])
        ev.append(E(who, txt, pause=p, do=do))
    return ev

def dance(intro_who, intro, chap, p=14.0):
    return [E(None, None, pause=0.6, do=[("scene", "dance")], chap=chap), E(intro_who, intro, pause=p, do=[("dancing", 1)])]

# Juego: ¿qué mes sigue?
NEXT = [E(None, None, pause=1.0, do=[("scene", "card", "¿QUÉ MES SIGUE?", "cyan")], chap="Juego: ¿qué mes sigue?"),
        E("tula", "¡A jugar! Te mostramos unos meses… y tú nos dices cuál viene después.", pause=0.4),
        E("pipo", "¡Responde fuerte, fuerte! ¡Pío!", pause=0.5)]
for upto, q, a, who in ((2, "Enero… y después… ¿qué mes sigue?", "¡Febrero! Enero, febrero.", "pipo"),
                        (5, "Marzo, abril… ¿y qué mes sigue?", "¡Mayo! ¡Muy bien!", "tula"),
                        (12, "Septiembre, octubre, noviembre… ¿y qué mes sigue?", "¡Diciembre! El último mes del año.", "pipo")):
    NEXT += [E(None, None, pause=0.8, do=[("scene", "year", upto, upto, "¿QUÉ MES SIGUE?")]),
             E(who, q, pause=3.4, do=[("qmark", 1)]),
             E(other(who), a, pause=1.0, do=[("qmark", 0), ("reveal", 1)])]

# Juego: ¿qué mes falta?
MISS = [E(None, None, pause=1.0, do=[("scene", "card", "¿QUÉ MES FALTA?", "purple")], chap="Juego: ¿qué mes falta?"),
        E("pipo", "¡Oh, no! ¡Se escondió un mes! ¿Nos ayudas a encontrarlo?", pause=0.5)]
for m, q, a, who in ((3, "Enero, febrero… ¿qué mes falta?… abril.", "¡Marzo! ¡El mes de la cometa!", "tula"),
                     (7, "Mayo, junio… ¿qué mes falta?… agosto.", "¡Julio! ¡Pum, pum, el tambor!", "pipo"),
                     (10, "Septiembre… ¿qué mes falta?… noviembre.", "¡Octubre! ¡El mes de las mariposas!", "tula")):
    MISS += [E(None, None, pause=0.8, do=[("scene", "year", 12, m, "¿QUÉ MES FALTA?")]),
             E(who, q, pause=3.4, do=[("qmark", 1)]),
             E(other(who), a, pause=1.0, do=[("qmark", 0), ("reveal", 1)])]

# Juego: ¿te acuerdas? (memoria)
MEM = [E(None, None, pause=1.0, do=[("scene", "card", "¿TE ACUERDAS?", "pink")], chap="Juego: ¿te acuerdas qué mes fue?"),
       E("tula", "¡Un juego de memoria! ¿Te acuerdas qué hicimos en cada mes?", pause=0.5)]
for i, objs, q, a, who in ((8, [("cohete", None)], "¿En qué mes viajamos en el cohete? Tres, dos, uno…", "¡En agosto! ¡Hasta la luna!", "pipo"),
                           (1, [("globo", "red")], "¿En qué mes inflamos globos para el año nuevo?", "¡En enero! ¡El primer mes!", "tula"),
                           (4, [("paraguas", None)], "¿Y en qué mes abrimos el paraguas? Plic, plic…", "¡En abril! ¡Muy bien!", "pipo")):
    MEM += [E(None, None, pause=0.8, do=[("scene", "month", i, objs, True)]),
            E(who, q, pause=3.6, do=[("qmark", 1)]),
            E(other(who), a, pause=1.2, do=[("qmark", 0), ("reveal", 1)])]

# Juego: ¿cuántos hay?
QUIZ = [E(None, None, pause=1.0, do=[("scene", "card", "¿CUÁNTOS HAY?", "orange")], chap="Juego: ¿cuántos hay?"),
        E("pipo", "¡Ahora a contar! Cuenta con tu dedito.", pause=0.5)]
for n, ok, q, a, who in ((4, "globo", "¿Cuántos globos hay para el año nuevo?", "¡Cuatro! ¡Cuatro globos!", "tula"),
                         (3, "cohete", "¿Cuántos cohetes van a la luna?", "¡Tres! ¡Tres cohetes! ¡Fiuuu!", "pipo"),
                         (5, "regalo", "¿Cuántos regalos hay en diciembre?", "¡Cinco! ¡Cinco regalos!", "tula")):
    QUIZ += [E(None, None, pause=0.6, do=[("scene", "quiz", n, ok)]),
             E(who, q, pause=3.6, do=[("qmark", 1), ("popall", 1)]),
             E(other(who), a, pause=0.9, do=[("qmark", 0), ("numeral", n)])]

# Juego: ¿de qué color es?
COLOR = [E(None, None, pause=1.0, do=[("scene", "card", "¿DE QUÉ COLOR ES?", "yellow")], chap="Juego: ¿de qué color es?"),
         E("tula", "¡Estos dibujos perdieron su color! ¿Nos ayudas a pintarlos?", pause=0.5)]
for ok, lab, cn, q, a, who in (("globo@red", "¡ROJO!", "red", "¿De qué color es el globo de enero?", "¡Rojo! ¡Como una frutilla!", "pipo"),
                               ("tambor@blue", "¡AZUL!", "blue", "¿De qué color es el tambor de julio?", "¡Azul! ¡Como el mar!", "tula"),
                               ("corazon@pink", "¡ROSADO!", "pink", "¿Y el corazón de febrero? ¿De qué color es?", "¡Rosado! ¡Qué lindo corazón!", "pipo")):
    COLOR += [E(None, None, pause=0.6, do=[("scene", "fruit", ok, "color", lab, cn)]),
              E(who, q, pause=3.2, do=[("qmark", 1)]),
              E(other(who), a, pause=0.9, do=[("qmark", 0), ("reveal", 1)])]

# Mi cumpleaños
CUMPLE = [E(None, None, pause=0.8, do=[("scene", "story", "uso", [("pastel", None, 960, 470, 380, 0, None), ("globo", "red", 700, 360, 200, 1, None),
                                                                 ("globo", "blue", 1220, 360, 200, 1, None), ("regalo", "green", 1200, 620, 180, 2, None)],
                                        [(0, "¡MI CUMPLEAÑOS!", "pink"), (2, "¿EN QUÉ MES?", "yellow")])], chap="¿En qué mes es tu cumpleaños?"),
          E("pipo", "Tula, ¡cada uno cumple años en un mes distinto!", pause=0.5, do=[("pop", 1)]),
          E("tula", "¡Sí! Amiguito, ¿en qué mes es tu cumpleaños? Si no sabes, pregúntale a mamá o a papá.", pause=3.6, do=[("pop", 2)]),
          E("pipo", "¡Ese es un mes muy especial! Cantemos juntos: ¡que los cumplas feliz!", pause=1.0, do=[("confetti", 1)])]

# Repaso
REVIEW = [E(None, None, pause=0.6, do=[("scene", "year", 12, None, None, "names")], chap="Repaso: ¡los doce meses!"),
          E("tula", "¡Ahora repasemos todos los meses, bien rápido! ¿Listo?", pause=0.6)]
for i in range(1, 13):
    REVIEW.append(E("pipo" if i % 2 else "tula", "¡" + MN[i].capitalize() + "!", pause=0.28, do=[("rpop", i)]))
REVIEW += [E("tula", "¡Bravo! ¡Ya sabes los doce meses del año!", pause=2.5, do=[("confetti", 1)])]

OUTRO = [
    E(None, None, pause=0.6, do=[("scene", "bye")], chap="Despedida"),
    E("pipo", "¡Lo hiciste muy, muy bien, amiguito!"),
    E("tula", "Una última pregunta: ¿en qué mes estamos hoy? Pregúntale a mamá o a papá.", pause=3.0),
    E("pipo", "¡Y que tengas un año lleno de juegos y abrazos!", pause=0.8),
    E("tula", "Nos vemos en el próximo video. ¡Adiós!"),
    E("pipo", "¡Chau, chau! ¡Pío, pío!", pause=1.0),
    E(None, None, pause=7.0, do=[("scene", "end")]),
]

def build():
    ev = list(INTRO) + COUNT
    ev += song("La canción de los meses", "pipo", "¡Ahora cantemos sus nombres! Repite con nosotros.")
    for i in range(1, 7):
        ev += month_segment(i)
    ev += dance("pipo", "¡A bailar! Mueve los brazos, mueve los pies… ¡y da una vuelta!", "Pausa para bailar")
    for i in range(7, 13):
        ev += month_segment(i)
    ev += NEXT + MISS + QUIZ + COLOR + CUMPLE + REVIEW + OUTRO
    return ev

if __name__ == "__main__":
    ev = build(); words = sum(len(e["text"].split()) for e in ev if e["text"])
    print(len(ev), "eventos,", words, "palabras,", round(sum(e["pause"] for e in ev), 1), "s de pausas")
