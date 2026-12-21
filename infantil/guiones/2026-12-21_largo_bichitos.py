# Episodio infantil: "Los bichitos del jardín con Tula y Pipo" (largo, 2026-12-21) — abeja, mariposa, mariquita, hormiga, caracol, lombriz, grillo y luciérnaga
# Cada evento: who (tula/pipo/None), text, pause (silencio después, en s), do (acciones visuales), chap (capítulo opcional)
# Escena "bug": ("scene", "bug", sprite, "¡LA ABEJA!", color, [objetos], "¿QUIÉN ES?"|None, noche) + qmark + reveal + sa (acción con sonido) + pop k
# Escena "spots": ("scene", "spots", n, "count"|"quiz") + rpop i | popall + qmark + numeral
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
TITLE = ("¡BICHITOS", "DEL JARDÍN!")
THUMB = {"lines": ("¡BICHITOS", "DEL JARDÍN!"), "objs": ["mariquita", "abeja", "mariposa"], "x": (820, 1360), "y": 650, "size": 290}

def E(who=None, text=None, pause=0.35, do=None, chap=None):
    e = dict(who=who, text=text, pause=pause, do=do or [])
    if chap: e["chap"] = chap
    return e

def other(w): return "tula" if w == "pipo" else "pipo"

def dance(intro_who, intro, chap):
    return [E(None, None, pause=0.6, do=[("scene", "dance")], chap=chap), E(intro_who, intro, pause=13.0, do=[("dancing", 1)])]

def meet(sk, lab, cn, objs, ask_who, ask, name, chap, q=None, night=False, sound_first=False):
    ev = [E(None, None, pause=1.3 if not sound_first else 0.8, do=[("scene", "bug", sk, lab, cn, objs, q, night)], chap=chap)]
    if sound_first: ev.append(E(None, None, pause=2.0, do=[("sa", 1)]))
    return ev + [E(ask_who, ask, pause=2.8, do=[("qmark", 1)]),
                 E(other(ask_who), name, pause=0.7, do=[("qmark", 0), ("reveal", 1)])]

INTRO = [
    E(None, None, pause=4.5, do=[("scene", "title")], chap="Hola, Tula y Pipo"),
    E("tula", "¡Hola, amiguitos! Soy Tula, la tortuga.", do=[("scene", "hello")]),
    E("pipo", "¡Y yo soy Pipo, el pajarito! ¡Pío, pío!"),
    E("pipo", "Tula, en el jardín hay unos animalitos muy chiquititos… ¿Quiénes son?", pause=0.6),
    E("tula", "¡Son los bichitos del jardín! Hoy vamos a conocerlos.", pause=0.6,
      do=[("scene", "card", "¡AL JARDÍN!", "green", ["mariquita", "abeja", "hormiga", "mariposa"])]),
    E("pipo", "Pero son tan pequeñitos… ¿cómo los vamos a ver?", pause=0.5),
    E("tula", "¡Con mucha atención! Haz unos lentes con tus manitos, así, alrededor de los ojos… ¡y a mirar!", pause=2.2),
]

# ---------- abeja ----------
BEE = meet("abeja", "¡LA ABEJA!", "yellow", ["flor", "miel"], "pipo", "¡Escucha ese ruidito! ¿Quién hace bzzz?", "¡Es una abeja!", "La abeja", sound_first=True) + [
    E("tula", "La abeja es amarilla con rayitas negras. Vuela de flor en flor.", pause=0.6, do=[("pop", 1)]),
    E("pipo", "¡Y con las flores hace algo muy rico… la miel!", pause=0.8, do=[("pop", 2)]),
    E("tula", "Vuela como una abeja: abre los brazos, muévelos rapidito, y di conmigo: ¡bzzz!", pause=2.6, do=[("sa", 1)]),
    E("pipo", "A las abejas no se las molesta. ¡Las miramos de lejos!", pause=0.8)]

# ---------- mariposa ----------
BUTT = meet("mariposa", "¡LA MARIPOSA!", "purple", ["flor"], "tula", "Mira, ¿quién viene volando, con alas de colores?", "¡Es una mariposa!", "La mariposa") + [
    E("pipo", "La mariposa tiene cuatro alas de colores. ¡Qué linda!", pause=0.6),
    E("tula", "Y ¿sabes qué? Antes de ser mariposa, era una oruguita.", pause=0.6),
    E("pipo", "Mueve los brazos despacito, como las alas de la mariposa. Arriba… y abajo.", pause=2.8, do=[("sa", 1)]),
    E("tula", "¡Muy bien! Ahora se posa en una flor a descansar.", pause=0.8, do=[("pop", 1)])]

# ---------- mariquita ----------
LADY = meet("mariquita", "¡LA MARIQUITA!", "red", [], "pipo", "¿Y quién es esta, roja y redondita?", "¡Es una mariquita!", "La mariquita") + [
    E("tula", "La mariquita es roja y tiene puntitos negros en la espalda.", pause=0.6),
    E("pipo", "¡Vamos a contar sus puntitos!", pause=0.4),
    E(None, None, pause=0.6, do=[("scene", "spots", 6, "count")], chap="¡Contamos puntitos!"),
    E("tula", "Cuenta conmigo, con tu dedito.", pause=0.6)]
for i in range(1, 7):
    LADY.append(E("tula" if i % 2 else "pipo", WORDS[i].capitalize() + ".", pause=0.6, do=[("rpop", i)]))
LADY += [E("pipo", "¡Seis puntitos! ¡Bravo!", pause=1.0, do=[("numeral", 6)])]

# ---------- hormiga ----------
ANT = meet("hormiga", "¡LA HORMIGA!", "orange", ["hoja@green"], "tula", "Mira al suelo. Algo camina rapidito… ¿Quién es?", "¡Es una hormiga!", "La hormiga") + [
    E("pipo", "La hormiga es pequeñita… ¡pero muy fuerte! Puede cargar una hoja más grande que ella.", pause=0.8, do=[("pop", 1)]),
    E("tula", "Y las hormigas trabajan en equipo. Caminan en fila, una detrás de la otra.", pause=0.6),
    E("pipo", "Camina como una hormiga, con pasitos cortitos: ¡tip, tip, tip, tip!", pause=2.6, do=[("sa", 1)]),
    E(None, None, pause=0.6, do=[("scene", "count", 5, "hormiga")], chap="¡Contamos hormigas!"),
    E("tula", "¡Mira cuántas hormigas en fila! Cuéntalas conmigo.", pause=0.5)]
for i in range(1, 6):
    ANT.append(E("pipo" if i % 2 else "tula", WORDS[i].capitalize() + ".", pause=0.6, do=[("pop", i)]))
ANT += [E("tula", "¡Cinco hormigas trabajadoras!", pause=1.0, do=[("numeral", 5)])]

# ---------- caracol ----------
SNAIL = meet("caracol", "¡EL CARACOL!", "purple", [], "pipo", "Uy, alguien viene muy, muy despacito… ¿Quién es?", "¡Es un caracol!", "El caracol") + [
    E("tula", "El caracol camina muy lento. Y lleva su casita en la espalda, ¡a todas partes!", pause=0.6),
    E("pipo", "Y cuando tiene miedo, ¡se mete adentro de su casita!", pause=0.6),
    E("tula", "Camina lento, lento, como el caracol… Ahora hazte bolita, ¡y escóndete en tu casita!", pause=3.2, do=[("sa", 1)]),
    E("pipo", "¡Ya puedes salir! ¡Hola, caracol!", pause=0.8)]

# ---------- lombriz ----------
WORM = meet("lombriz", "¡LA LOMBRIZ!", "pink", [], "tula", "¡Mira! Algo sale de la tierra, larguito y rosado… ¿Quién es?", "¡Es una lombriz!", "La lombriz") + [
    E("pipo", "La lombriz vive debajo de la tierra. No tiene patas, ¡se mueve estirándose!", pause=0.6),
    E("tula", "Y ayuda a las plantas a crecer, porque deja la tierra blandita.", pause=0.6),
    E("pipo", "Muévete como la lombriz: ¡estírate muy largo… y encógete!", pause=2.8, do=[("sa", 1)])]

# ---------- grillo ----------
CRICK = meet("grillo", "¡EL GRILLO!", "green", [], "pipo", "¿Escuchaste? Cri, cri, cri… ¿Quién canta así?", "¡Es un grillo!", "El grillo", sound_first=True) + [
    E("tula", "El grillo es verde y tiene patas largas para saltar muy alto.", pause=0.6),
    E("pipo", "¡Y canta frotando sus alitas! Cri, cri.", pause=1.6, do=[("sa", 1)]),
    E("tula", "Salta como el grillo: ¡uno, dos, tres… salta!", pause=2.6)]

# ---------- luciérnaga ----------
FIRE = [E(None, None, pause=1.0, do=[("scene", "card", "¡YA ES DE NOCHE!", "blue", ["luna", "estrella"])], chap="La luciérnaga"),
        E("tula", "Shhh… Se hizo de noche en el jardín. Todos los bichitos se van a dormir.", pause=0.8)]
FIRE += meet("luciernaga", "¡LA LUCIÉRNAGA!", "yellow", [], "pipo", "Pero mira… ¡algo brilla en la oscuridad! ¿Quién es?", "¡Es una luciérnaga!", None, night=True) + [
    E("tula", "La luciérnaga tiene una lucecita en la colita. ¡Se prende y se apaga!", pause=0.6),
    E("pipo", "Abre y cierra las manos, como una lucecita: prendo… apago… prendo… apago.", pause=2.8, do=[("sa", 1)]),
    E("tula", "¡Qué bonito brilla! Buenas noches, luciérnaga.", pause=0.8)]

# ---------- juegos ----------
WHO = [E(None, None, pause=1.0, do=[("scene", "card", "¿QUIÉN ES?", "yellow", ["sil:abeja", "sil:caracol", "sil:hormiga"])], chap="Juego: ¿quién es?"),
       E("pipo", "¡Ya es de día otra vez! ¡A jugar! Mira la sombra y dime: ¿quién es?", pause=0.8)]
for sk, lab, cn, a, who in (("caracol", "¡EL CARACOL!", "purple", "¡El caracol, con su casita!", "tula"),
                            ("abeja", "¡LA ABEJA!", "yellow", "¡La abeja! ¡Bzzz!", "pipo"),
                            ("grillo", "¡EL GRILLO!", "green", "¡El grillo saltarín! Cri, cri.", "tula"),
                            ("mariposa", "¡LA MARIPOSA!", "purple", "¡La mariposa de colores!", "pipo"),
                            ("hormiga", "¡LA HORMIGA!", "orange", "¡La hormiga trabajadora!", "tula")):
    WHO += [E(None, None, pause=0.6, do=[("scene", "bug", sk, lab, cn)]),
            E(who, "¿Quién es?", pause=3.2, do=[("qmark", 1)]),
            E(other(who), a, pause=1.0, do=[("qmark", 0), ("reveal", 1)])]

SPOTQ = [E(None, None, pause=1.0, do=[("scene", "card", "¿CUÁNTOS PUNTITOS?", "red", ["mariquita", "mariquita"])], chap="Juego: ¿cuántos puntitos?"),
         E("tula", "Llegaron más mariquitas. ¡Mira bien y dime cuántos puntitos tiene cada una!", pause=0.6)]
for n, who in ((2, "pipo"), (4, "tula"), (3, "pipo")):
    SPOTQ += [E(None, None, pause=0.8, do=[("scene", "spots", n, "quiz")]),
              E(who, "¿Cuántos puntitos tiene esta mariquita?", pause=3.6, do=[("qmark", 1), ("popall", 1)]),
              E(other(who), f"¡{WORDS[n].capitalize()}! ¡{WORDS[n].capitalize()} puntitos!", pause=0.9, do=[("qmark", 0), ("numeral", n)])]

QUIZ = [E(None, None, pause=1.0, do=[("scene", "card", "¿CUÁNTOS HAY?", "orange", ["mariposa", "abeja", "caracol"])], chap="Juego: ¿cuántos hay?"),
        E("pipo", "¡Ahora a contar bichitos! Mira bien y dime cuántos hay.", pause=0.8)]
for n, ok, q, a, who in ((3, "mariposa", "¿Cuántas mariposas hay?", "¡Tres! ¡Tres mariposas!", "tula"),
                         (2, "caracol", "¿Cuántos caracoles hay?", "¡Dos! ¡Dos caracoles!", "pipo"),
                         (4, "abeja", "¿Cuántas abejas hay?", "¡Cuatro! ¡Cuatro abejas! ¡Bzzz!", "tula")):
    QUIZ += [E(None, None, pause=0.8, do=[("scene", "quiz", n, ok)]),
             E(who, q, pause=3.6, do=[("qmark", 1), ("popall", 1)]),
             E(other(who), a, pause=0.9, do=[("qmark", 0), ("numeral", n)])]

SEQ = [E(None, None, pause=1.0, do=[("scene", "card", "¿QUIÉN SIGUE?", "cyan", ["abeja", "mariquita"])], chap="Juego: ¿quién sigue?"),
       E("tula", "Los bichitos hicieron una fila. ¡Descubre quién sigue!", pause=0.6)]
for items, mi, lab, cn, look, a, who in (([("abeja", None), ("mariquita", None), ("abeja", None), ("mariquita", None), ("abeja", None), ("mariquita", None)], 5,
                                          "¡LA MARIQUITA!", "red", "Abeja, mariquita, abeja, mariquita, abeja…", "¡La mariquita!", "pipo"),
                                         ([("caracol", None), ("caracol", None), ("hormiga", None), ("caracol", None), ("caracol", None), ("hormiga", None)], 5,
                                          "¡LA HORMIGA!", "orange", "Caracol, caracol, hormiga. Caracol, caracol…", "¡La hormiga!", "tula")):
    SEQ += [E(None, None, pause=0.6, do=[("scene", "seq", items, mi, lab, cn)]),
            E(who, look, pause=0.4),
            E(other(who), "¿Quién sigue?", pause=3.2, do=[("qmark", 1)]),
            E(who, a, pause=1.0, do=[("qmark", 0), ("reveal", 1)])]

ODD = [E(None, None, pause=1.0, do=[("scene", "card", "¿CUÁL NO ES UN BICHITO?", "pink")], chap="Juego: ¿cuál no es un bichito?"),
       E("pipo", "¡Uy! Alguien se coló entre los bichitos… ¡y no es un bichito! ¿Quién es?", pause=0.6)]
for items, oi, lab, cn, a, who in (([("abeja", None, 1), ("mariposa", None, 1), ("vaca", None, 1), ("hormiga", None, 1)], 2, "¡LA VACA!", "pink",
                                    "¡La vaca! La vaca es muy grande. ¡Muu!", "tula"),
                                   ([("mariquita", None, 1), ("grillo", None, 1), ("caracol", None, 1), ("elefante", None, 1)], 3, "¡EL ELEFANTE!", "cyan",
                                    "¡El elefante! ¡Es enorme, no es un bichito!", "pipo")):
    ODD += [E(None, None, pause=0.6, do=[("scene", "odd", items, oi, lab, cn, "¿CUÁL NO ES UN BICHITO?")]),
            E(who, "¿Cuál no es un bichito?", pause=3.4, do=[("qmark", 1)]),
            E(other(who), a, pause=1.0, do=[("qmark", 0), ("reveal", 1)])]

GONE = [E(None, None, pause=1.0, do=[("scene", "card", "¿QUÉ FALTA?", "purple")], chap="Juego: ¿quién falta?"),
        E("tula", "¡Un juego de memoria! Mira bien… cierra los ojitos… ¿y quién falta?", pause=0.6)]
for objs, mi, lab, cn, look, q, a, who in (([("mariquita", None), ("lombriz", None), ("mariposa", None)], 0, "¡LA MARIQUITA!", "red",
                                            "Mira bien: la mariquita, la lombriz y la mariposa.", "¿Quién falta?", "¡La mariquita! ¡La de los puntitos!", "pipo"),
                                           ([("grillo", None), ("abeja", None), ("caracol", None), ("hormiga", None)], 1, "¡LA ABEJA!", "yellow",
                                            "Ahora son cuatro: el grillo, la abeja, el caracol y la hormiga.", "¿Quién falta ahora?",
                                            "¡La abeja! ¡Bzzz!", "tula")):
    GONE += [E(None, None, pause=0.5, do=[("scene", "gone", objs, mi, lab, cn)]),
             E(who, look, pause=1.2),
             E(other(who), "¡Cierra los ojitos!", pause=1.6, do=[("sa", 1)]),
             E(who, q, pause=3.0, do=[("sb", 1), ("qmark", 1)]),
             E(other(who), a, pause=1.0, do=[("qmark", 0), ("reveal", 1)])]

REV_IT = [("abeja", "ABEJA", "¡La abeja: bzzz!"), ("mariposa", "MARIPOSA", "¡La mariposa de colores!"), ("mariquita", "MARIQUITA", "¡La mariquita con puntitos!"),
          ("hormiga", "HORMIGA", "¡La hormiga trabajadora!"), ("caracol", "CARACOL", "¡El caracol, con su casita!"),
          ("lombriz", "LOMBRIZ", "¡La lombriz, que se estira!"), ("grillo", "GRILLO", "¡El grillo: cri, cri!"), ("luciernaga", "LUCIÉRNAGA", "¡Y la luciérnaga, que brilla!")]
REVIEW = [E(None, None, pause=1.0, do=[("scene", "freview", [(s, n) for s, n, _ in REV_IT])], chap="Repaso: los bichitos del jardín"),
          E("tula", "¡Repasemos todos los bichitos del jardín! Dilo conmigo.", pause=0.6)]
for i, (_, _, line) in enumerate(REV_IT, 1):
    REVIEW.append(E("tula" if i % 2 else "pipo", line, pause=1.3, do=[("rpop", i)]))
REVIEW.append(E("pipo", "¡Bravo! ¡Ya conoces a los bichitos del jardín!", pause=2.0, do=[("confetti", 1)]))

OUTRO = [
    E(None, None, pause=0.6, do=[("scene", "bye")], chap="Despedida"),
    E("pipo", "¡Lo hiciste muy, muy bien, amiguito!"),
    E("tula", "Cuando salgas al jardín o a la plaza, busca bichitos con mamá o con papá. ¡Pero sin tocarlos, solo mirando!", pause=0.8),
    E("pipo", "¿Cuál bichito te gustó más a ti? Cuéntaselo a tu familia.", pause=2.4),
    E("tula", "Nos vemos en el próximo video. ¡Adiós!"),
    E("pipo", "¡Chau, chau, amiguitos!", pause=0.4),
    E("tula", "¡Bzzz!", pause=1.0),
    E(None, None, pause=8.0, do=[("scene", "end")]),
]

def build():
    ev = list(INTRO) + BEE + BUTT + LADY + ANT
    ev += dance("pipo", "¡Pausa para bailar en el jardín! Vuela como la abeja… mueve las alas como la mariposa… ¡y camina rapidito como la hormiga!", "Pausa para bailar")
    ev += SNAIL + WORM + CRICK + FIRE
    ev += dance("tula", "¡A bailar otra vez! Salta como el grillo… estírate como la lombriz… ¡y brilla como la luciérnaga!", "¡A bailar otra vez!")
    ev += WHO + SPOTQ + QUIZ + SEQ + ODD + GONE + REVIEW + OUTRO
    return ev

if __name__ == "__main__":
    ev = build(); words = sum(len(e["text"].split()) for e in ev if e["text"])
    print(len(ev), "eventos,", words, "palabras,", round(sum(e["pause"] for e in ev), 1), "s de pausas")
