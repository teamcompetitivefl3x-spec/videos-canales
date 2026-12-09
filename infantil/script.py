# Episodio infantil: "¡Los vehículos y sus sonidos con Tula y Pipo!" (largo, 2026-12-09) — tierra, agua y aire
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
TITLE = ("¡LOS VEHÍCULOS", "Y SUS SONIDOS!")
THUMB = {"lines": ("¡LOS", "VEHÍCULOS!"), "objs": ["bomberos", "tren", "avion"], "x": (830, 1370), "y": 650, "size": 285}

def E(who=None, text=None, pause=0.35, do=None, chap=None):
    e = dict(who=who, text=text, pause=pause, do=do or [])
    if chap: e["chap"] = chap
    return e

def other(w): return "tula" if w == "pipo" else "pipo"

INTRO = [
    E(None, None, pause=4.5, do=[("scene", "title")], chap="Hola, Tula y Pipo"),
    E("tula", "¡Hola, amiguitos! Soy Tula, la tortuga.", do=[("scene", "hello")]),
    E("pipo", "¡Y yo soy Pipo, el pajarito! ¡Pío, pío!"),
    E("pipo", "Tula, ¡escucha! ¿Qué es ese ruido? ¡Bip, bip! ¡Chu, chu!", pause=0.6),
    E("tula", "¡Son los vehículos! Hoy vamos a conocer autos, trenes, aviones… ¡y cómo suenan!", pause=0.6,
      do=[("scene", "card", "¡LOS VEHÍCULOS!", "orange", ["auto", "tren", "avion"])]),
    E("pipo", "Algunos van por la tierra, otros van por el agua… ¡y otros vuelan por el aire, como yo!", pause=0.5),
    E("tula", "Mira, escucha y haz los sonidos con nosotros. ¿Listo? ¡Vamos!", pause=0.8),
]

def veh(spr, mode, snd, name, cn, asker, q, ans, facts, sound_line, repeat, chap=None, after=None):
    """Presentación de un vehículo: llega, ¿qué es?, nombre, dato, sonido y el niño lo repite."""
    o = other(asker)
    ev = [E(None, None, pause=1.0, do=[("scene", "veh", spr, snd, name, cn, mode)], chap=chap),
          E(asker, q, pause=2.8, do=[("qmark", 1)]),
          E(o, ans, pause=0.7, do=[("qmark", 0), ("reveal", 1)])]
    for k, f in enumerate(facts):
        ev.append(E(o if k % 2 == 0 else asker, f, pause=0.6))
    ev += [E(None, None, pause=1.7, do=[("sa", 1)]),
           E(asker, sound_line, pause=0.5),
           E(o, repeat, pause=2.2)]
    if after: ev.append(E(asker, after, pause=0.7))
    return ev

def dance(intro_who, intro, chap):
    return [E(None, None, pause=0.6, do=[("scene", "dance")], chap=chap), E(intro_who, intro, pause=13.0, do=[("dancing", 1)])]

# ---------- por la tierra ----------
LAND = [E(None, None, pause=0.8, do=[("scene", "card", "POR LA TIERRA", "green", ["auto", "bici", "tren"])], chap="Por la tierra: auto, autobús, bomberos, bici y tren"),
        E("tula", "Primero, los vehículos que van por la tierra. ¡Por la calle y por las vías!", pause=0.6)]
LAND += veh("auto", "road", "¡BIP, BIP!", "¡AUTO!", "red", "pipo", "¡Mira! ¿Qué viene por la calle?", "¡Es un auto!",
            ["El auto tiene cuatro ruedas y lleva a la familia de paseo."],
            "¿Cómo hace el auto? ¡Bip, bip!", "Ahora tú: ¡bip, bip!", after="Y recuerda: en el auto, siempre en tu sillita y con el cinturón puesto.")
LAND += veh("autobus", "road", "¡POM, POM!", "¡AUTOBÚS!", "yellow", "tula", "¿Y qué es esto tan largo y amarillo?", "¡Es un autobús!",
            ["El autobús lleva a muchas personas. ¡Suben, se sientan… y allá van!", "Tiene muchas ventanas. ¿Cuántas ventanas ves?"],
            "La bocina del autobús hace: ¡pom, pom!", "Dilo tú: ¡pom, pom!")
LAND += veh("bomberos", "road", "¡NINO, NINO!", "¡BOMBEROS!", "red", "pipo", "¡Uy! ¿Quién viene ahí, tan rápido?", "¡Es el camión de bomberos!",
            ["Es rojo, tiene una escalera muy larga y lleva agua para apagar el fuego."],
            "¡La sirena hace: nino, nino, nino!", "Hazlo tú: ¡nino, nino!", after="¡Gracias, bomberos, por cuidarnos!")
LAND += veh("bici", "road", "¡RIN, RIN!", "¡BICICLETA!", "cyan", "tula", "Y esto, ¿qué es? Tiene dos ruedas y pedales.", "¡Es una bicicleta!",
            ["Para andar en bici hay que pedalear con los pies. ¡Pedalea, pedalea!"],
            "El timbre de la bici hace: ¡rin, rin!", "Mueve los pies como si pedalearas. ¡Uno, dos, uno, dos! ¡Rin, rin!",
            after="Y en la bici, siempre con casco.")
LAND += veh("tren", "rail", "¡CHU, CHU!", "¡TREN!", "green", "pipo", "¿Qué es eso que va por las vías?", "¡Es el tren!",
            ["El tren va por las vías, con sus ruedas de metal. ¡Y echa humito por la chimenea!"],
            "¡El tren hace: chu, chu!", "Dilo conmigo: ¡chu, chu!")
LAND += [E(None, None, pause=0.8, do=[("scene", "count", 5, "auto")], chap="¡Contamos autos!"),
         E("pipo", "¡Mira cuántos autos! ¡Cuéntalos conmigo!", pause=0.5)]
for i in range(1, 6):
    LAND.append(E("pipo", WORDS[i].capitalize() + ".", pause=0.6, do=[("pop", i)]))
LAND.append(E("tula", "¡Cinco autos! ¡Bip, bip, bip, bip, bip!", pause=0.9, do=[("numeral", 5)]))

# ---------- por el agua ----------
WATER = [E(None, None, pause=0.8, do=[("scene", "card", "POR EL AGUA", "blue", ["buque", "barco"])], chap="Por el agua: barco y velero"),
         E("pipo", "¡Ahora vamos al agua! ¿Qué vehículos van por el mar?", pause=0.6)]
WATER += veh("buque", "water", "¡BUUU!", "¡BARCO!", "blue", "tula", "¿Qué es esto tan grande que flota en el mar?", "¡Es un barco!",
             ["El barco grande lleva personas y cosas por el mar, de un lugar a otro."],
             "El barco hace: ¡buuu, buuu!", "Dilo tú, con voz grave: ¡buuu!")
WATER += veh("barco", "water", "¡FUUU!", "¡VELERO!", "red", "pipo", "¿Y este barquito con una tela grande?", "¡Es un velero!",
             ["La tela se llama vela. El viento sopla… y el velero avanza."],
             "¡Escucha cómo sopla el viento!", "Sopla tú, como el viento: ¡fuuu!", after="¡Muy bien! ¡Así se mueve el velero!")

# ---------- por el aire ----------
AIR = [E(None, None, pause=0.8, do=[("scene", "card", "POR EL AIRE", "cyan", ["avion", "helicoptero", "cohete"])], chap="Por el aire: avión, helicóptero y cohete"),
       E("pipo", "¡Y ahora mis favoritos! ¡Los que vuelan por el aire, como yo!", pause=0.6)]
AIR += veh("avion", "air", "¡FIUUUM!", "¡AVIÓN!", "blue", "tula", "¿Qué vuela tan alto en el cielo?", "¡Es un avión!",
           ["El avión tiene alas grandes y vuela muy alto, por encima de las nubes."],
           "El avión hace: ¡fiuuum!", "Abre los brazos como alas… ¡y vuela! ¡Fiuuum!")
AIR += veh("helicoptero", "air", "¡TACA, TACA!", "¡HELICÓPTERO!", "orange", "pipo", "¿Y qué es esto que tiene una hélice arriba?", "¡Es un helicóptero!",
           ["La hélice gira y gira, muy rápido. ¡Y el helicóptero puede subir derechito hacia arriba!"],
           "¡El helicóptero hace: taca, taca, taca!", "Gira tus manos como la hélice: ¡taca, taca, taca!")
AIR += [E(None, None, pause=1.0, do=[("scene", "veh", "cohete", "¡DESPEGUE!", "¡COHETE!", "red", "up")]),
        E("tula", "¡Y mira esto! ¿Qué viaja hasta las estrellas?", pause=2.8, do=[("qmark", 1)]),
        E("pipo", "¡Es un cohete!", pause=0.7, do=[("qmark", 0), ("reveal", 1)]),
        E("pipo", "El cohete viaja al espacio, muy, muy lejos. ¡Más alto que los aviones!", pause=0.6),
        E("tula", "Contemos juntos para que despegue: tres… dos… uno…", pause=0.3),
        E(None, None, pause=2.0, do=[("sa", 1)]),
        E("pipo", "¡Despegue! ¡Allá va el cohete!", pause=1.0)]

# ---------- juegos ----------
SOUND = [E(None, None, pause=1.0, do=[("scene", "quiz_intro")], chap="Juego: ¿quién hace este sonido?"),
         E("tula", "¡A jugar! Escucha el sonido… y dime: ¿quién hace este sonido?", pause=0.8)]
for spr, snd, name, cn, said, ans, who in (("tren", "¡CHU, CHU!", "TREN", "green", "chu, chu", "¡El tren! ¡Chu, chu!", "pipo"),
                                             ("bomberos", "¡NINO, NINO!", "BOMBEROS", "red", "nino, nino", "¡El camión de bomberos!", "tula"),
                                             ("bici", "¡RIN, RIN!", "BICICLETA", "cyan", "rin, rin", "¡La bicicleta! ¡Rin, rin!", "pipo"),
                                             ("buque", "¡BUUU!", "BARCO", "blue", "buuu", "¡El barco! ¡Buuu!", "tula")):
    SOUND += [E(None, None, pause=0.6, do=[("scene", "animal", spr, snd, name, cn)]),
              E(None, None, pause=1.8, do=[("qmark", 1)]),
              E(who, f"¿Quién hace {said}?", pause=3.0),
              E(other(who), ans, pause=1.0, do=[("reveal", 1)])]

WHERE = [E(None, None, pause=1.0, do=[("scene", "card", "¿POR DÓNDE VA?", "purple", ["auto", "buque", "avion"])], chap="Juego: ¿por dónde va?"),
         E("pipo", "¡Otro juego! ¿Este vehículo va por la tierra, por el agua… o por el aire?", pause=0.6)]
for spr, z, lab, cn, q, a, who in (("avion", 2, "¡POR EL AIRE!", "cyan", "¿Por dónde va el avión?", "¡Por el aire! El avión vuela.", "tula"),
                                   ("barco", 1, "¡POR EL AGUA!", "blue", "¿Por dónde va el velero?", "¡Por el agua! El velero navega.", "pipo"),
                                   ("autobus", 0, "¡POR LA TIERRA!", "green", "¿Por dónde va el autobús?", "¡Por la tierra! El autobús va por la calle.", "tula"),
                                   ("helicoptero", 2, "¡POR EL AIRE!", "cyan", "¿Y el helicóptero?", "¡Por el aire! ¡Taca, taca!", "pipo"),
                                   ("tren", 0, "¡POR LA TIERRA!", "green", "¿Por dónde va el tren?", "¡Por la tierra, por las vías! ¡Chu, chu!", "tula")):
    WHERE += [E(None, None, pause=0.6, do=[("scene", "where", spr, z, lab, cn)]),
              E(who, q, pause=3.2, do=[("qmark", 1)]),
              E(other(who), a, pause=1.1, do=[("qmark", 0), ("reveal", 1)])]

QUIZ = [E(None, None, pause=1.0, do=[("scene", "card", "¿CUÁNTOS HAY?", "yellow", ["bici", "helicoptero", "cohete"])], chap="Juego: ¿cuántos hay?"),
        E("tula", "¡Ahora a contar! Mira bien y dime cuántos hay.", pause=0.8)]
for n, ok, q, who in ((3, "bici", "¿Cuántas bicicletas hay?", "pipo"), (2, "helicoptero", "¿Cuántos helicópteros hay?", "tula"),
                      (5, "cohete", "¿Cuántos cohetes hay?", "pipo")):
    pl = q.split()[1].rstrip("?")
    QUIZ += [E(None, None, pause=0.8, do=[("scene", "quiz", n, ok)]),
             E(who, q, pause=3.6, do=[("qmark", 1), ("popall", 1)]),
             E(other(who), f"¡{WORDS[n].capitalize()}! ¡Hay {WORDS[n]} {pl}!", pause=0.9, do=[("qmark", 0), ("numeral", n)])]

COLOR = [E(None, None, pause=1.0, do=[("scene", "card", "¿DE QUÉ COLOR ES?", "pink", ["bomberos", "autobus"])], chap="Juego: ¿de qué color es?"),
         E("pipo", "¡Uy! ¡Los vehículos perdieron su color! ¿Te acuerdas de qué color eran?", pause=0.6)]
for spr, lab, cn, q, a, who in (("bomberos", "¡ROJO!", "red", "¿De qué color es el camión de bomberos?", "¡Rojo! ¡El camión de bomberos es rojo!", "tula"),
                                ("autobus", "¡AMARILLO!", "yellow", "¿De qué color es el autobús?", "¡Amarillo! ¡El autobús es amarillo!", "pipo"),
                                ("avion", "¡AZUL!", "blue", "¿De qué color es el avión?", "¡Azul! ¡El avión es azul!", "pipo")):
    COLOR += [E(None, None, pause=0.6, do=[("scene", "fruit", spr, "color", lab, cn)]),
              E(who, q, pause=3.2, do=[("qmark", 1)]),
              E(other(who), a, pause=1.0, do=[("qmark", 0), ("reveal", 1)])]

ODD = [E(None, None, pause=1.0, do=[("scene", "card", "¿CUÁL ES DIFERENTE?", "orange")], chap="Juego: ¿cuál es diferente?"),
       E("tula", "¡Busca el que es diferente!", pause=0.6)]
for items, oi, lab, cn, a, who in (([("auto", None, 1), ("auto", None, 1), ("avion", None, 1), ("auto", None, 1)], 2, "¡EL AVIÓN!", "blue",
                                    "¡El avión! Los autos van por la calle… y el avión vuela.", "pipo"),
                                   ([("buque", None, 1), ("tren", None, 1), ("buque", None, 1), ("buque", None, 1)], 1, "¡EL TREN!", "green",
                                    "¡El tren! Los barcos van por el agua… y el tren va por las vías.", "tula")):
    ODD += [E(None, None, pause=0.6, do=[("scene", "odd", items, oi, lab, cn)]),
            E(who, "¿Cuál es diferente?", pause=3.4, do=[("qmark", 1)]),
            E(other(who), a, pause=1.0, do=[("qmark", 0), ("reveal", 1)])]

GONE = [E(None, None, pause=1.0, do=[("scene", "card", "¿QUÉ FALTA?", "purple")], chap="Juego: ¿qué falta?"),
        E("pipo", "¡Un juego de memoria! Mira bien… cierra los ojitos… ¿y qué falta?", pause=0.6)]
for objs, mi, lab, cn, look, q, a, who in (([("auto", None), ("tren", None), ("avion", None)], 1, "¡EL TREN!", "green",
                                            "Mira bien: un auto, un tren y un avión.", "¿Qué falta?", "¡El tren! ¡Chu, chu!", "tula"),
                                           ([("bici", None), ("buque", None), ("helicoptero", None), ("autobus", None)], 2, "¡EL HELICÓPTERO!", "orange",
                                            "Ahora son cuatro: una bici, un barco, un helicóptero y un autobús.", "¿Qué falta ahora?", "¡El helicóptero! ¡Taca, taca!", "pipo")):
    GONE += [E(None, None, pause=0.5, do=[("scene", "gone", objs, mi, lab, cn)]),
             E(who, look, pause=1.2),
             E(other(who), "¡Cierra los ojitos!", pause=1.6, do=[("sa", 1)]),
             E(who, q, pause=3.0, do=[("sb", 1), ("qmark", 1)]),
             E(other(who), a, pause=1.0, do=[("qmark", 0), ("reveal", 1)])]

REV_IT = [("auto", "AUTO", "¡El auto: bip, bip!"), ("autobus", "AUTOBÚS", "¡El autobús: pom, pom!"),
          ("bomberos", "BOMBEROS", "¡Los bomberos: nino, nino!"), ("bici", "BICI", "¡La bici: rin, rin!"),
          ("tren", "TREN", "¡El tren: chu, chu!"), ("buque", "BARCO", "¡El barco: buuu!"),
          ("avion", "AVIÓN", "¡El avión: fiuuum!"), ("helicoptero", "HELICÓPTERO", "¡El helicóptero: taca, taca!")]
REVIEW = [E(None, None, pause=1.0, do=[("scene", "freview", [(s, n) for s, n, _ in REV_IT])], chap="Repaso: los vehículos y sus sonidos"),
          E("tula", "¡Repasemos! Di el sonido conmigo.", pause=0.6)]
for i, (_, _, line) in enumerate(REV_IT, 1):
    REVIEW.append(E("tula" if i % 2 else "pipo", line, pause=1.3, do=[("rpop", i)]))
REVIEW.append(E("pipo", "¡Bravo! ¡Ya conoces los vehículos y sus sonidos!", pause=2.0, do=[("confetti", 1)]))

OUTRO = [
    E(None, None, pause=0.6, do=[("scene", "bye")], chap="Despedida"),
    E("tula", "¡Lo hiciste muy, muy bien, amiguito!"),
    E("pipo", "Hoy conocimos vehículos de la tierra, del agua… ¡y del aire!", pause=0.6),
    E("tula", "Cuando salgas a pasear, mira bien: ¿qué vehículos ves? ¿Cómo suenan?", pause=2.2),
    E("tula", "Nos vemos en el próximo video. ¡Adiós!"),
    E("pipo", "¡Chau, chau! ¡Pío, pío!", pause=1.0),
    E(None, None, pause=8.0, do=[("scene", "end")]),
]

def build():
    ev = list(INTRO) + LAND
    ev += dance("pipo", "¡Hagamos una pausa para bailar! Agarra el volante con tus manos… ¡y maneja! Gira, gira… ¡bip, bip!", "Pausa para bailar: ¡a manejar!")
    ev += WATER + AIR + SOUND + WHERE
    ev += dance("tula", "¡A bailar otra vez! Abre tus alas como un avión… ¡y vuela por toda la casa! ¡Fiuuum!", "¡A bailar otra vez: a volar!")
    ev += QUIZ + COLOR + GONE + REVIEW + OUTRO
    return ev

if __name__ == "__main__":
    ev = build(); words = sum(len(e["text"].split()) for e in ev if e["text"])
    print(len(ev), "eventos,", words, "palabras,", round(sum(e["pause"] for e in ev), 1), "s de pausas")
    for e in ev:
        if e["text"]: print(e["who"], "|", e["text"])
