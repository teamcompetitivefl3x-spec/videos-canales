# Episodio infantil: "Animales del mar con Tula y Pipo" (largo, 2026-12-13) — pez, pulpo, cangrejo, estrella de mar, medusa, caballito de mar, delfín y ballena
# Cada evento: who (tula/pipo/None), text, pause (silencio después, en s), do (acciones visuales), chap (capítulo opcional)
# ("sea", 1) en un bloque pone el fondo del mar; la escena "sea" ya lo trae.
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
TITLE = ("ANIMALES", "DEL MAR")
THUMB = {"lines": ("ANIMALES", "DEL MAR"), "objs": ["pulpo", "ballena", "cangrejo"], "x": (820, 1340), "y": 640, "size": 280, "sea": True}

def E(who=None, text=None, pause=0.35, do=None, chap=None):
    e = dict(who=who, text=text, pause=pause, do=do or [])
    if chap: e["chap"] = chap
    return e

def other(w): return "tula" if w == "pipo" else "pipo"
SEA = ("sea", 1)

def dance(intro_who, intro, chap):
    return [E(None, None, pause=0.6, do=[("scene", "dance"), SEA], chap=chap), E(intro_who, intro, pause=13.0, do=[("dancing", 1)])]

INTRO = [
    E(None, None, pause=4.5, do=[("scene", "title")], chap="Hola, Tula y Pipo"),
    E("tula", "¡Hola, amiguitos! Soy Tula, la tortuga.", do=[("scene", "hello")]),
    E("pipo", "¡Y yo soy Pipo, el pajarito! ¡Pío, pío!"),
    E("pipo", "Tula, ¿qué hay debajo del mar? ¡Yo nunca lo vi!", pause=0.6),
    E("tula", "¡Vamos a descubrirlo juntos! Hoy conocemos a los animales del mar.", pause=0.6,
      do=[("scene", "card", "¡AL FONDO DEL MAR!", "cyan", ["pulpo", "ballena", "cangrejo", "medusa"])]),
    E("pipo", "¿Y cómo bajamos hasta el fondo del mar?", pause=0.5),
    E("tula", "¡Buceando! Tápate la nariz, toma mucho aire… ¡y al agua! ¡Splash!", pause=2.0),
]

# ---------- pez ----------
FISH = [E(None, None, pause=1.4, do=[("scene", "sea", "pez", "¡EL PEZ!", "orange", [])], chap="El pez"),
        E("pipo", "¡Uy, qué lindo es aquí abajo! Mira, alguien viene nadando… ¿Quién es?", pause=2.8, do=[("qmark", 1)]),
        E("tula", "¡Es un pez!", pause=0.7, do=[("qmark", 0), ("reveal", 1)]),
        E("tula", "El pez vive en el agua. Mueve la cola para nadar: de un lado… al otro.", pause=0.6),
        E("pipo", "Y abre y cierra la boca, así: ¡glu, glu, glu! Hazlo conmigo.", pause=2.6),
        E(None, None, pause=0.6, do=[("scene", "count", 5, "pez"), SEA], chap="¡Contamos peces!"),
        E("tula", "¡Mira cuántos peces! Cuéntalos conmigo.", pause=0.5)]
for i in range(1, 6):
    FISH.append(E("tula" if i % 2 else "pipo", WORDS[i].capitalize() + ".", pause=0.6, do=[("pop", i)]))
FISH += [E("pipo", "¡Cinco peces! ¡Glu, glu!", pause=0.9, do=[("numeral", 5)])]

# ---------- pulpo ----------
OCTO = [E(None, None, pause=1.2, do=[("scene", "sea", "pulpo", "¡EL PULPO!", "purple", ["#8"])], chap="El pulpo"),
        E("pipo", "¿Y quién es ese, con tantos brazos?", pause=2.8, do=[("qmark", 1)]),
        E("tula", "¡Es un pulpo!", pause=0.7, do=[("qmark", 0), ("reveal", 1)]),
        E("tula", "El pulpo tiene muchos, muchos brazos. ¿Sabes cuántos? ¡Tiene ocho!", pause=0.7, do=[("pop", 1)]),
        E("pipo", "¡Ocho brazos! Así puede dar muchos abrazos.", pause=0.6),
        E("tula", "Mueve los brazos como un pulpo: arriba, abajo, ¡ondas, ondas, ondas!", pause=2.8),
        E("pipo", "Y cuando se asusta, el pulpo nada rapidísimo y se esconde. ¡Fiuu!", pause=1.6, do=[("sa", 1)])]

# ---------- cangrejo ----------
CRAB = [E(None, None, pause=1.2, do=[("scene", "sea", "cangrejo", "¡EL CANGREJO!", "red", ["concha"])], chap="El cangrejo"),
        E("tula", "Mira la arena. Algo camina por ahí… ¿Quién es?", pause=2.8, do=[("qmark", 1)]),
        E("pipo", "¡Es un cangrejo!", pause=0.7, do=[("qmark", 0), ("reveal", 1)]),
        E("pipo", "El cangrejo tiene dos pinzas. Hacen así: ¡chas, chas, chas!", pause=1.2, do=[("sa", 1)]),
        E("tula", "Haz pinzas con tus manos, como el cangrejo: ¡chas, chas!", pause=2.4),
        E("tula", "Al cangrejo le gusta la arena y esconderse entre las conchitas del mar.", pause=0.6, do=[("pop", 1)]),
        E("pipo", "¿Y sabes cómo camina? ¡De costado! Un pasito al costado… y otro pasito.", pause=0.6),
        E("tula", "¡Ahora tú! Camina de lado como el cangrejo.", pause=2.6)]

# ---------- estrella de mar ----------
STAR = [E(None, None, pause=1.2, do=[("scene", "sea", "estrellamar", "¡LA ESTRELLA DE MAR!", "orange", ["#5"], "¿QUÉ ES?")], chap="La estrella de mar"),
        E("pipo", "¡Mira eso en el fondo! Parece una estrella del cielo… ¿Qué es?", pause=2.8, do=[("qmark", 1)]),
        E("tula", "¡Es una estrella de mar!", pause=0.7, do=[("qmark", 0), ("reveal", 1)]),
        E("tula", "Tiene forma de estrella. Cuenta sus brazos conmigo: uno, dos, tres, cuatro, cinco.", pause=0.6),
        E("pipo", "¡Cinco brazos!", pause=0.7, do=[("pop", 1)]),
        E("pipo", "Abre tu mano como una estrella de mar: ¡cinco deditos!", pause=2.4)]

# ---------- medusa ----------
JELLY = [E(None, None, pause=1.2, do=[("scene", "sea", "medusa", "¡LA MEDUSA!", "pink", [])], chap="La medusa"),
         E("tula", "Mira, algo flota despacito, como un globo… ¿Quién es?", pause=2.8, do=[("qmark", 1)]),
         E("pipo", "¡Es una medusa!", pause=0.7, do=[("qmark", 0), ("reveal", 1)]),
         E("tula", "La medusa es blandita. Flota y flota en el agua, sube y baja.", pause=0.6),
         E("pipo", "Pero cuidado: a la medusa no se la toca, porque pica. ¡La miramos de lejos!", pause=1.0),
         E("tula", "Flota como una medusa: abre y cierra las manos, despacito… despacito.", pause=2.8),
         E(None, None, pause=0.6, do=[("scene", "count", 6, "burbuja"), SEA], chap="¡Contamos burbujas!"),
         E("pipo", "¡Mira cuántas burbujas suben! Cuéntalas conmigo.", pause=0.5)]
for i in range(1, 7):
    JELLY.append(E("pipo" if i % 2 else "tula", WORDS[i].capitalize() + ".", pause=0.6, do=[("pop", i)]))
JELLY += [E("tula", "¡Seis burbujas! Sopla tú también y haz burbujas: ¡fuuu!", pause=2.2, do=[("numeral", 6)])]

# ---------- caballito de mar ----------
HORSE = [E(None, None, pause=1.2, do=[("scene", "sea", "caballito", "¡EL CABALLITO DE MAR!", "orange", ["alga"])], chap="El caballito de mar"),
         E("pipo", "¡Oh! Mira ese. Parece un caballo chiquitito… ¿Quién es?", pause=2.8, do=[("qmark", 1)]),
         E("tula", "¡Es un caballito de mar!", pause=0.7, do=[("qmark", 0), ("reveal", 1)]),
         E("tula", "Aunque se llama caballito, es un pez. Y nada paradito, así, derechito.", pause=0.6),
         E("pipo", "Se agarra de las algas con su cola enrulada. ¡Qué lindo!", pause=0.8, do=[("pop", 1)]),
         E("tula", "Ponte derechito como el caballito de mar, y salta: ¡hop, hop, hop!", pause=2.6, do=[("sa", 1)])]

# ---------- delfín ----------
DOLPH = [E(None, None, pause=0.8, do=[("scene", "sea", "delfin", "¡EL DELFÍN!", "cyan", ["pelota"])], chap="El delfín"),
         E(None, None, pause=2.0, do=[("sa", 1)]),
         E("tula", "¡Escucha! ¿Quién hace ese ruidito? ¿Quién es?", pause=2.8, do=[("qmark", 1)]),
         E("pipo", "¡Es un delfín!", pause=0.7, do=[("qmark", 0), ("reveal", 1)]),
         E("pipo", "El delfín es muy inteligente y juguetón. ¡Le encanta jugar con la pelota!", pause=0.7, do=[("pop", 1)]),
         E("tula", "Y salta fuera del agua. Salta como un delfín: ¡arriba… y al agua! ¡Splash!", pause=2.6)]

# ---------- ballena ----------
WHALE = [E(None, None, pause=1.2, do=[("scene", "sea", "ballena", "¡LA BALLENA!", "blue", [])], chap="La ballena"),
         E("pipo", "¡Uy, uy, uy! Algo muy, muy grande se acerca… ¿Quién es?", pause=2.8, do=[("qmark", 1)]),
         E("tula", "¡Es una ballena!", pause=0.7, do=[("qmark", 0), ("reveal", 1)]),
         E("tula", "La ballena es el animal más grande del mar. ¡Es enorme!", pause=0.6),
         E("pipo", "Abre los brazos bien grandes, grandes, grandes… ¡Así de grande es la ballena!", pause=2.6),
         E("tula", "Y mira: ¡echa agua por arriba de la cabeza! ¡Fuuush!", pause=1.8, do=[("sa", 1)]),
         E("pipo", "¡Qué divertido! Parece una fuente de agua.", pause=0.8)]

SIZE = [E(None, None, pause=1.0, do=[("scene", "card", "¿GRANDE O PEQUEÑO?", "green", ["ballena", "pez"]), SEA], chap="Juego: ¿grande o pequeño?"),
        E("tula", "En el mar hay animales grandes y animales pequeños.", pause=0.4),
        E("pipo", "¡Encuentra el que te pido! Señálalo con tu dedito.", pause=0.6)]
for sk, side, goal, lb, ls, q, ans, who in (
        ("ballena", "L", "big", "GRANDE", "PEQUEÑA", "¿Cuál ballena es la grande?", "¡Esta! ¡La ballena grande, grandota!", "pipo"),
        ("cangrejo", "R", "small", "GRANDE", "PEQUEÑO", "¿Cuál cangrejo es el pequeño?", "¡Este! ¡El cangrejo pequeñito!", "tula"),
        ("pulpo", "L", "small", "GRANDE", "PEQUEÑO", "¿Y cuál pulpo es el pequeño?", "¡Este! ¡El pulpito pequeño!", "pipo")):
    SIZE += [E(None, None, pause=0.6, do=[("scene", "size", sk, side, goal, lb, ls), SEA]),
             E(who, q, pause=3.2, do=[("qmark", 1)]),
             E(other(who), ans, pause=1.0, do=[("qmark", 0), ("reveal", 1)])]

# ---------- juegos ----------
WHO = [E(None, None, pause=1.0, do=[("scene", "card", "¿QUIÉN ES?", "yellow", ["sil:medusa", "sil:cangrejo", "sil:ballena"]), SEA], chap="Juego: ¿quién es?"),
       E("pipo", "¡A jugar! Mira la sombra y dime: ¿quién es?", pause=0.8)]
for sk, lab, cn, a, who in (("cangrejo", "¡EL CANGREJO!", "red", "¡El cangrejo! ¡Chas, chas!", "tula"),
                            ("ballena", "¡LA BALLENA!", "blue", "¡La ballena! ¡La más grande del mar!", "pipo"),
                            ("caballito", "¡EL CABALLITO DE MAR!", "orange", "¡El caballito de mar!", "tula"),
                            ("pulpo", "¡EL PULPO!", "purple", "¡El pulpo, con sus ocho brazos!", "pipo"),
                            ("medusa", "¡LA MEDUSA!", "pink", "¡La medusa! La miramos de lejos.", "tula"),
                            ("delfin", "¡EL DELFÍN!", "cyan", "¡El delfín juguetón!", "pipo")):
    WHO += [E(None, None, pause=0.6, do=[("scene", "sea", sk, lab, cn)]),
            E(who, "¿Quién es?", pause=3.2, do=[("qmark", 1)]),
            E(other(who), a, pause=1.0, do=[("qmark", 0), ("reveal", 1)])]

QUIZ = [E(None, None, pause=1.0, do=[("scene", "card", "¿CUÁNTOS HAY?", "orange", ["estrellamar", "medusa", "pez"]), SEA], chap="Juego: ¿cuántos hay?"),
        E("tula", "¡Ahora a contar! Mira bien y dime cuántos hay.", pause=0.8)]
for n, ok, q, a, who in ((4, "estrellamar", "¿Cuántas estrellas de mar hay?", "¡Cuatro! ¡Cuatro estrellas de mar!", "pipo"),
                         (2, "medusa", "¿Cuántas medusas hay?", "¡Dos! ¡Dos medusas!", "tula"),
                         (3, "delfin", "¿Cuántos delfines hay?", "¡Tres! ¡Tres delfines!", "pipo")):
    QUIZ += [E(None, None, pause=0.8, do=[("scene", "quiz", n, ok), SEA]),
             E(who, q, pause=3.6, do=[("qmark", 1), ("popall", 1)]),
             E(other(who), a, pause=0.9, do=[("qmark", 0), ("numeral", n)])]

ODD = [E(None, None, pause=1.0, do=[("scene", "card", "¿QUIÉN NO VIVE EN EL MAR?", "pink"), SEA], chap="Juego: ¿quién no vive en el mar?"),
       E("pipo", "¡Uy! Alguien se metió en el mar… ¡y no vive aquí! ¿Quién es?", pause=0.6)]
for items, oi, lab, cn, a, who in (([("pez", None, 1), ("pez", None, 1), ("vaca", None, 1), ("pez", None, 1)], 2, "¡LA VACA!", "pink",
                                    "¡La vaca! La vaca vive en la granja, no en el mar. ¡Muu!", "tula"),
                                   ([("delfin", None, 1), ("perro", None, 1), ("pulpo", None, 1), ("ballena", None, 1)], 1, "¡EL PERRO!", "orange",
                                    "¡El perro! El perro vive en casa con su familia. ¡Guau!", "pipo")):
    ODD += [E(None, None, pause=0.6, do=[("scene", "odd", items, oi, lab, cn, "¿QUIÉN NO VIVE EN EL MAR?"), SEA]),
            E(who, "¿Quién no vive en el mar?", pause=3.4, do=[("qmark", 1)]),
            E(other(who), a, pause=1.0, do=[("qmark", 0), ("reveal", 1)])]

GONE = [E(None, None, pause=1.0, do=[("scene", "card", "¿QUÉ FALTA?", "purple"), SEA], chap="Juego: ¿qué falta?"),
        E("tula", "¡Un juego de memoria! Mira bien… cierra los ojitos… ¿y qué falta?", pause=0.6)]
for objs, mi, lab, cn, look, q, a, who in (([("pulpo", None), ("cangrejo", None), ("medusa", None)], 1, "¡EL CANGREJO!", "red",
                                            "Mira bien: el pulpo, el cangrejo y la medusa.", "¿Qué falta?", "¡El cangrejo! ¡Chas, chas!", "pipo"),
                                           ([("ballena", None), ("delfin", None), ("estrellamar", None), ("caballito", None)], 2, "¡LA ESTRELLA DE MAR!", "orange",
                                            "Ahora son cuatro: la ballena, el delfín, la estrella de mar y el caballito de mar.", "¿Qué falta ahora?",
                                            "¡La estrella de mar! La de cinco brazos.", "tula")):
    GONE += [E(None, None, pause=0.5, do=[("scene", "gone", objs, mi, lab, cn), SEA]),
             E(who, look, pause=1.2),
             E(other(who), "¡Cierra los ojitos!", pause=1.6, do=[("sa", 1)]),
             E(who, q, pause=3.0, do=[("sb", 1), ("qmark", 1)]),
             E(other(who), a, pause=1.0, do=[("qmark", 0), ("reveal", 1)])]

REV_IT = [("pez", "PEZ", "¡El pez: glu, glu!"), ("pulpo", "PULPO", "¡El pulpo, con ocho brazos!"), ("cangrejo", "CANGREJO", "¡El cangrejo: chas, chas!"),
          ("estrellamar", "ESTRELLA", "¡La estrella de mar!"), ("medusa", "MEDUSA", "¡La medusa, que flota!"),
          ("caballito", "CABALLITO", "¡El caballito de mar!"), ("delfin", "DELFÍN", "¡El delfín, que salta!"), ("ballena", "BALLENA", "¡Y la enorme ballena!")]
REVIEW = [E(None, None, pause=1.0, do=[("scene", "freview", [(s, n) for s, n, _ in REV_IT]), SEA], chap="Repaso: animales del mar"),
          E("tula", "¡Repasemos todos los animales del mar! Dilo conmigo.", pause=0.6)]
for i, (_, _, line) in enumerate(REV_IT, 1):
    REVIEW.append(E("tula" if i % 2 else "pipo", line, pause=1.3, do=[("rpop", i)]))
REVIEW.append(E("pipo", "¡Bravo! ¡Ya conoces a los animales del mar!", pause=2.0, do=[("confetti", 1)]))

OUTRO = [
    E("tula", "Bueno, amiguitos, ¡es hora de subir! Nadamos para arriba… arriba… ¡y afuera! ¡Splash!", pause=1.0),
    E(None, None, pause=0.6, do=[("scene", "bye")], chap="Despedida"),
    E("pipo", "¡Lo hiciste muy, muy bien, amiguito!"),
    E("tula", "Hoy conocimos al pez, al pulpo, al cangrejo, a la estrella de mar, a la medusa, al caballito de mar, al delfín… ¡y a la ballena!", pause=0.6),
    E("pipo", "¿Cuál te gustó más a ti? Cuéntaselo a mamá o a papá.", pause=2.4),
    E("tula", "Nos vemos en el próximo video. ¡Adiós!"),
    E("pipo", "¡Chau, chau, amiguitos!", pause=0.4),
    E("tula", "¡Glu, glu!", pause=1.0),
    E(None, None, pause=8.0, do=[("scene", "end")]),
]

def build():
    ev = list(INTRO) + FISH + OCTO + CRAB + STAR
    ev += dance("pipo", "¡Hagamos una pausa para bailar en el fondo del mar! Nada como un pez… mueve los brazos como un pulpo… ¡y camina de lado como el cangrejo!", "Pausa para bailar en el mar")
    ev += JELLY + HORSE + DOLPH + WHALE
    ev += dance("tula", "¡A bailar otra vez! Flota como la medusa… salta como el delfín… ¡y echa agua como la ballena: fuuush!", "¡A bailar otra vez!")
    ev += WHO + QUIZ + SIZE + ODD + GONE + REVIEW + OUTRO
    return ev

if __name__ == "__main__":
    ev = build(); words = sum(len(e["text"].split()) for e in ev if e["text"])
    print(len(ev), "eventos,", words, "palabras,", round(sum(e["pause"] for e in ev), 1), "s de pausas")
