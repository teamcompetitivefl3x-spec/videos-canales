# Episodio infantil: "Los instrumentos musicales con Tula y Pipo" (largo, 2026-12-17) — tambor, maracas, guitarra, piano, trompeta, flauta, xilófono y triángulo
# Cada evento: who (tula/pipo/None), text, pause (silencio después, en s), do (acciones visuales), chap (capítulo opcional)
# ("play", instrumento, frase[, volumen]) hace sonar una frase de instr.py y la anima; mientras suena, calla la música de fondo.
import instr as INS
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
TITLE = ("¡INSTRUMENTOS", "MUSICALES!")
MUSIC = "banda"
THUMB = {"lines": ("INSTRUMENTOS", "MUSICALES"), "objs": ["tambor", "guitarra", "trompeta"], "x": (850, 1340), "y": 680, "size": 310}

def E(who=None, text=None, pause=0.35, do=None, chap=None):
    e = dict(who=who, text=text, pause=pause, do=do or [])
    if chap: e["chap"] = chap
    return e
def other(w): return "tula" if w == "pipo" else "pipo"
def P(kind, key, gain=1.0, extra=0.2, do=None):   # suena una frase y se espera a que termine
    return E(None, None, pause=INS.dur(kind, key) + extra, do=(do or []) + [("play", kind, key, gain)])
def dance(intro_who, intro, chap, secs=10.0):
    return [E(None, None, pause=0.6, do=[("scene", "dance")], chap=chap), E(intro_who, intro, pause=secs, do=[("dancing", 1)])]
def meet(sk, lab, cn, ono, key, ask_who, ask, name, chap):   # se oye primero, se ve la sombra, ¿qué es?, aparece y toca
    return [E(None, None, pause=1.0, do=[("scene", "instr", sk, lab, cn, ono)], chap=chap), P(sk, key),
            E(ask_who, ask, pause=2.7, do=[("qmark", 1)]),
            E(other(ask_who), name, pause=0.7, do=[("qmark", 0), ("reveal", 1)])]

INTRO = [
    E(None, None, pause=4.5, do=[("scene", "title")], chap="Hola, Tula y Pipo"),
    E("tula", "¡Hola, amiguitos! Soy Tula, la tortuga.", do=[("scene", "hello")]),
    E("pipo", "¡Y yo soy Pipo, el pajarito! ¡Pío, pío!"),
    E("pipo", "Tula, yo canto: ¡pío, pío! Pero… ¿quién me acompaña con música?", pause=0.6),
    E("tula", "¡Los instrumentos musicales! Cada uno tiene un sonido especial.", pause=0.6,
      do=[("scene", "card", "¡A HACER MÚSICA!", "pink", ["tambor", "guitarra", "trompeta", "xilofono"])]),
    E("tula", "Hoy vamos a conocer ocho instrumentos, y al final… ¡tocaremos todos juntos!", pause=0.5),
    E("pipo", "¡Sí! Abre bien las orejitas. ¿Listo? ¡Empezamos!", pause=1.2),
]

DRUM = meet("tambor", "¡EL TAMBOR!", "blue", "¡PUM, PUM, PUM!", "a", "pipo", "¿Escuchaste? ¡Pum, pum, pum! ¿Qué instrumento es?", "¡Es el tambor!", "El tambor") + [
    E("tula", "El tambor es redondo y se toca dando golpecitos con dos palillos.", pause=0.4),
    P("tambor", "b"),
    E("pipo", "¡Toca tu tambor! Da golpecitos en tus piernas: ¡pum, pum, pum!", pause=0.3), P("tambor", "c"),
    E(None, None, pause=0.7, do=[("scene", "echo", "tambor", [0, 0.6, 1.2])], chap="Juego: repite el ritmo"),
    E("tula", "Ahora un juego: yo toco, y tú repites con las palmas.", pause=0.4),
    E(None, None, pause=2.0, do=[("beat", 1)]), E("pipo", "¡Te toca a ti!", pause=0.2), E(None, None, pause=2.3, do=[("turn", 1)]),
    E("tula", "¡Muy bien! ¿Y este?", pause=0.3, do=[("scene", "echo", "tambor", [0, 0.6, 1.2, 1.5, 1.8])]),
    E(None, None, pause=2.6, do=[("beat", 1)]), E("pipo", "¡Con las palmas!", pause=0.2), E(None, None, pause=2.8, do=[("turn", 1)]),
    E("tula", "¡Bravo! ¡Qué buen ritmo tienes!", pause=0.7)]

MARA = meet("maracas", "¡LAS MARACAS!", "red", "¡CHIQUI, CHIQUI, CHA!", "a", "tula", "¡Chiqui, chiqui, cha! ¿Qué instrumento es?", "¡Son las maracas!", "Las maracas") + [
    E("pipo", "Las maracas tienen semillitas adentro. ¡Por eso suenan cuando las mueves!", pause=0.3), P("maracas", "b"),
    E("tula", "Cierra tus manitos y agita tus maracas: ¡chiqui, chiqui, cha!", pause=0.2), P("maracas", "a", extra=0.6)]

GUIT = meet("guitarra", "¡LA GUITARRA!", "orange", "¡TRIN, TRIN!", "a", "pipo", "¡Qué sonido tan lindo! ¿Qué instrumento es?", "¡Es la guitarra!", "La guitarra") + [
    E("tula", "La guitarra tiene cuerdas. Las tocamos con los deditos, y suenan así.", pause=0.3), P("guitarra", "b"),
    E("pipo", "¿Cuántas cuerdas tiene la guitarra? Cuenta conmigo: una, dos, tres, cuatro, cinco, ¡seis!", pause=0.5),
    E("tula", "¡Seis cuerdas! Ahora toca tu guitarra en la pancita.", pause=0.2), P("guitarra", "a", extra=0.4)]

PIAN = meet("piano", "¡EL PIANO!", "purple", "¡TIN, TON, TIN!", "a", "tula", "Escucha… ¿Qué instrumento es?", "¡Es el piano!", "El piano") + [
    E("pipo", "El piano tiene teclas blancas y teclas negras. ¡Cada tecla hace un sonido!", pause=0.3), P("piano", "b"),
    E("tula", "Mueve todos tus deditos en el aire, como si tocaras el piano.", pause=0.2), P("piano", "c", extra=0.5)]

TRUM = meet("trompeta", "¡LA TROMPETA!", "yellow", "¡TARARÍ!", "a", "pipo", "¡Uy, ese suena fuerte! ¿Qué instrumento es?", "¡Es la trompeta!", "La trompeta") + [
    E("tula", "La trompeta es brillante y dorada. Para tocarla, ¡hay que soplar!", pause=0.3), P("trompeta", "b"),
    E("pipo", "Infla los cachetes y sopla tu trompeta: ¡tarará, tarará!", pause=2.2)]

FLUT = meet("flauta", "¡LA FLAUTA!", "green", "¡FIU, FIU!", "a", "tula", "¡Parece un pajarito! Pipo, ¿eres tú?", "¡No, no soy yo! ¡Es la flauta!", "La flauta") + [
    E("tula", "La flauta es larga y tiene agujeritos. Soplamos despacito y movemos los dedos.", pause=0.3), P("flauta", "b"),
    E("pipo", "Sopla suavecito, como si apagaras una velita: ¡fuuu!", pause=2.2)]

XYLO = meet("xilofono", "¡EL XILÓFONO!", "pink", "¡TIN, TIN, TIN!", "a", "pipo", "¡Suena como gotitas de agua! ¿Qué instrumento es?", "¡Es el xilófono!", "El xilófono") + [
    E("tula", "El xilófono tiene barras de colores. Las más largas suenan grave… y las más cortitas, agudo.", pause=0.3),
    E("pipo", "¡Cantemos las notas musicales! Repite conmigo.", pause=0.4, do=[("scene", "xylo")], chap="Do, re, mi: las notas musicales")]
for i, nm in enumerate(("Do.", "Re.", "Mi.", "Fa.", "Sol.", "La.", "Si.", "¡Do!"), 1):
    XYLO.append(E("tula" if i % 2 else "pipo", nm, pause=1.25, do=[("play", "xilofono", f"n{i}")]))
XYLO += [E("tula", "¡Qué bien cantas! Escucha cómo suben las notas…", pause=0.2), P("xilofono", "sube"),
         E("pipo", "¡Y ahora bajan, como en un tobogán!", pause=0.2), P("xilofono", "baja", extra=0.4)]

TRIA = meet("triangulom", "¡EL TRIÁNGULO!", "cyan", "¡TIIIN!", "a", "tula", "¡Tiiin! ¿Qué será? ¡Tiene tres lados!", "¡Es el triángulo!", "El triángulo") + [
    E("pipo", "Tiene forma de triángulo y se llama… ¡triángulo! Se toca con una varillita.", pause=0.3), P("triangulom", "una"),
    E("tula", "¡Shhh! Escucha cómo el sonido se va apagando, poquito a poco.", pause=0.2), P("triangulom", "una", extra=0.8)]

VOL = [E(None, None, pause=0.8, do=[("scene", "card", "¿FUERTE O SUAVE?", "red", ["tambor", "flauta"])], chap="Juego: ¿fuerte o suave?"),
       E("tula", "La música puede sonar fuerte… o muy suavecita. ¡Escucha y dime cómo suena!", pause=0.5)]
for sk, key, goal, a, who in (("tambor", "c", "fuerte", "¡Fuerte! ¡Muy fuerte!", "pipo"), ("piano", "c", "suave", "Suave… suavecito, como para dormir.", "tula"),
                              ("trompeta", "b", "fuerte", "¡Fuerte! ¡Tarará!", "pipo")):
    g = 1.35 if goal == "fuerte" else 0.28
    VOL += [E(None, None, pause=0.6, do=[("scene", "vol", sk, goal)]), P(sk, key, g, extra=0.0),
            E(other(who), "¿Fuerte o suave?", pause=2.5, do=[("qmark", 1)]),
            E(who, a, pause=0.9, do=[("qmark", 0), ("reveal", 1)])]

LIST = [E(None, None, pause=0.8, do=[("scene", "card", "¿QUÉ SUENA?", "cyan", ["nota@red", "nota@green", "nota@blue"])], chap="Juego: ¿qué instrumento suena?"),
        E("pipo", "¡A jugar! Escucha bien y descubre qué instrumento suena.", pause=0.6)]
for ops, oi, key, lab, cn, a, who in ((["piano", "tambor", "flauta"], 1, "b", "¡EL TAMBOR!", "blue", "¡El tambor! ¡Pum, pum!", "tula"),
                                      (["guitarra", "maracas", "trompeta"], 2, "a", "¡LA TROMPETA!", "yellow", "¡La trompeta! ¡Tarará!", "pipo"),
                                      (["maracas", "piano", "triangulom"], 0, "b", "¡LAS MARACAS!", "red", "¡Las maracas! ¡Chiqui, cha!", "tula"),
                                      (["tambor", "xilofono", "guitarra"], 2, "b", "¡LA GUITARRA!", "orange", "¡La guitarra, con sus seis cuerdas!", "pipo")):
    LIST += [E(None, None, pause=1.3, do=[("scene", "listen", ops, oi, lab, cn)]), P(ops[oi], key, extra=0.0),
             E(other(who), "¿Qué instrumento suena?", pause=3.0, do=[("qmark", 1)]),
             E(who, a, pause=0.3, do=[("qmark", 0), ("reveal", 1)]), P(ops[oi], key, extra=0.1)]

QUIZ = [E(None, None, pause=0.8, do=[("scene", "card", "¿CUÁNTOS HAY?", "orange", ["maracas", "tambor", "nota"])], chap="Juego: ¿cuántos hay?"),
        E("tula", "¡Ahora a contar! Mira bien y dime cuántos hay.", pause=0.6)]
for n, ok, q, a, who in ((3, "tambor", "¿Cuántos tambores hay?", "¡Tres! ¡Tres tambores!", "pipo"),
                         (5, "nota", "¿Cuántas notas musicales hay?", "¡Cinco! ¡Cinco notas musicales!", "tula"),
                         (4, "guitarra", "¿Cuántas guitarras hay?", "¡Cuatro! ¡Cuatro guitarras!", "pipo")):
    QUIZ += [E(None, None, pause=0.7, do=[("scene", "quiz", n, ok)]),
             E(who, q, pause=3.4, do=[("qmark", 1), ("popall", 1)]),
             E(other(who), a, pause=0.9, do=[("qmark", 0), ("numeral", n)])]

ODD = [E(None, None, pause=0.8, do=[("scene", "card", "¿CUÁL NO HACE MÚSICA?", "green")], chap="Juego: ¿cuál no es un instrumento?"),
       E("pipo", "¡Uy! Alguien se coló en la banda… ¡y no es un instrumento!", pause=0.5)]
for items, oi, lab, cn, a, who in ((["guitarra", "banana", "tambor", "trompeta"], 1, "¡EL PLÁTANO!", "yellow", "¡El plátano! El plátano se come, no se toca. ¡Ñam, ñam!", "tula"),
                                   (["piano", "flauta", "maracas", "zapato"], 3, "¡EL ZAPATO!", "red", "¡El zapato! El zapato va en el pie. ¡Qué gracioso!", "pipo")):
    ODD += [E(None, None, pause=0.6, do=[("scene", "odd", [(k, None, 1) for k in items], oi, lab, cn, "¿CUÁL NO ES UN INSTRUMENTO?")]),
            E(who, "¿Cuál no es un instrumento?", pause=3.2, do=[("qmark", 1)]),
            E(other(who), a, pause=0.9, do=[("qmark", 0), ("reveal", 1)])]

GONE = [E(None, None, pause=0.6, do=[("scene", "gone", [("xilofono", None), ("trompeta", None), ("triangulom", None)], 0, "¡EL XILÓFONO!", "pink")], chap="Juego: ¿qué falta?"),
        E("tula", "¡Juego de memoria! Mira bien: el xilófono, la trompeta y el triángulo.", pause=1.0),
        E("pipo", "¡Cierra los ojitos!", pause=1.5, do=[("sa", 1)]),
        E("tula", "¿Qué falta?", pause=3.0, do=[("sb", 1), ("qmark", 1)]),
        E("pipo", "¡El xilófono! ¡El de las barras de colores!", pause=1.0, do=[("qmark", 0), ("reveal", 1)])]

ORDER = ["tambor", "maracas", "guitarra", "piano", "trompeta", "flauta", "xilofono", "triangulom"]
ORCH = [E("tula", "¡Llegó el momento! Cuando muchos instrumentos tocan juntos, se llama… ¡orquesta!", pause=0.5, do=[("scene", "orch", ORDER)], chap="¡La orquesta de Tula y Pipo!"),
        E("pipo", "¡Vamos a llamarlos uno por uno!", pause=0.5)]
for i, nm in enumerate(("¡El tambor!", "¡Las maracas!", "¡La guitarra!", "¡El piano!", "¡La trompeta!", "¡La flauta!", "¡El xilófono!", "¡Y el triángulo!"), 1):
    ORCH.append(E("tula" if i % 2 else "pipo", nm, pause=3.3 if i < 8 else 1.6, do=[("rpop", i)]))
ORCH += [E("pipo", "¡Todos juntos! ¡Baila y toca con nosotros!", pause=13.5, do=[("confetti", 1)]), E("tula", "¡Bravo! ¡Un aplauso para la orquesta!", pause=1.8, do=[("scene", "card", "¡BRAVO!", "yellow", ["nota@red", "mano", "mano", "nota@blue"]), ("confetti", 1)])]

REV_IT = [("tambor", "TAMBOR", "El tambor.", "tres"), ("maracas", "MARACAS", "Las maracas.", "a"), ("guitarra", "GUITARRA", "La guitarra.", "a"), ("piano", "PIANO", "El piano.", "a"),
          ("trompeta", "TROMPETA", "La trompeta.", "a"), ("flauta", "FLAUTA", "La flauta.", "a"), ("xilofono", "XILÓFONO", "El xilófono.", "a"), ("triangulom", "TRIÁNGULO", "¡Y el triángulo!", "una")]
REVIEW = [E(None, None, pause=0.8, do=[("scene", "freview", [(s, n) for s, n, _, _ in REV_IT])], chap="Repaso: los instrumentos"),
          E("tula", "¡Repasemos! Di el nombre de cada instrumento conmigo.", pause=0.5)]
for i, (sk, _, line, key) in enumerate(REV_IT, 1):
    REVIEW += [E("tula" if i % 2 else "pipo", line, pause=0.25, do=[("rpop", i)]), P(sk, key, 0.8, extra=0.0)]
REVIEW.append(E("pipo", "¡Bravo! ¡Ya conoces ocho instrumentos!", pause=1.8, do=[("confetti", 1)]))

OUTRO = [
    E(None, None, pause=0.6, do=[("scene", "bye")], chap="Despedida"),
    E("pipo", "¡Lo hiciste muy, muy bien, amiguito!"),
    E("tula", "¿Cuál instrumento te gustó más? Cuéntaselo a mamá o a papá.", pause=2.2),
    E("pipo", "¡Y busca en casa cosas que suenen! Una caja puede ser… ¡un tambor!", pause=0.7),
    E("tula", "Nos vemos en el próximo video. ¡Adiós!"),
    E("pipo", "¡Chau, chau, amiguitos! ¡Pío, pío!", pause=0.8),
    E(None, None, pause=7.5, do=[("scene", "end")]),
]

def build():
    ev = list(INTRO) + DRUM + MARA + GUIT + PIAN
    ev += dance("pipo", "¡Pausa para bailar! Toca el tambor en tus piernas… agita las maracas… ¡y da una vuelta!", "Pausa para bailar")
    ev += TRUM + FLUT + XYLO + TRIA + VOL + LIST + QUIZ + ODD + GONE + ORCH + REVIEW + OUTRO
    return ev

if __name__ == "__main__":
    ev = build(); words = sum(len(e["text"].split()) for e in ev if e["text"])
    print(len(ev), "eventos,", words, "palabras,", round(sum(e["pause"] for e in ev), 1), "s de pausas")
