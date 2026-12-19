# Episodio infantil: "¡Las letras S y L con Tula y Pipo!" (largo, 2026-12-19) — letras, palabras y sílabas SA SE SI SO SU / LA LE LI LO LU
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
TITLE = ("¡LAS LETRAS", "S Y L!")
THUMB = {"lines": ("¡LETRAS", "S Y L!"), "objs": ["L_S", "serpiente", "luna", "L_L"], "x": (770, 1370), "y": 600, "sizes": [290, 220, 220, 290]}
NAME = {"S": "ese", "L": "ele", "M": "eme", "P": "pe"}
VOW = ["A", "E", "I", "O", "U"]

def E(who=None, text=None, pause=0.35, do=None, chap=None):
    e = dict(who=who, text=text, pause=pause, do=do or [])
    if chap: e["chap"] = chap
    return e

def other(w): return "tula" if w == "pipo" else "pipo"

INTRO = [
    E(None, None, pause=4.5, do=[("scene", "title")], chap="Hola, Tula y Pipo"),
    E("tula", "¡Hola, amiguitos! Soy Tula, la tortuga.", do=[("scene", "hello")]),
    E("pipo", "¡Y yo soy Pipo, el pajarito! ¡Pío, pío!"),
    E("pipo", "Tula, ¿te acuerdas de la eme y de la pe? ¡Las aprendimos juntos!", pause=0.5),
    E("tula", "¡Claro que sí! Y hoy vamos a conocer dos letras nuevas: la ese… y la ele.", pause=0.6,
      do=[("scene", "card", "¡LAS LETRAS S Y L!", "green", ["L_S", "L_L"])]),
    E("pipo", "La ese, como el sol. ¡Y la ele, como la luna!", pause=0.5),
    E("tula", "Vamos a mirar, escuchar y repetir en voz alta. ¿Estás listo? Di: ¡sí!", pause=2.2),
]

def letter_block(ch, who, first, shape, mouth, snd):
    o = other(who); nm = NAME[ch]
    return [E(None, None, pause=0.8, do=[("scene", "letter", ch)], chap=f"La letra {ch}"),
            E(who, first, pause=0.6),
            E(o, f"Esta es la {nm} grande.", pause=0.4),
            E(who, f"Y esta es la {nm} pequeñita.", pause=0.6, do=[("pop", 2)]),
            E(o, shape, pause=0.6),
            E(who, mouth, pause=1.9 if snd else 0.4, do=snd),
            E(o, f"Ahora tú. Dilo fuerte: ¡{nm}!", pause=2.0),
            E(who, f"¡Otra vez! ¡{nm.capitalize()}, {nm}, {nm}!", pause=2.2)]

def words_block(ch, items, chap):
    ev = []
    for k, (ok, WD, art, syl, fact, asker, extra) in enumerate(items):
        word = art.split(" ", 1)[1]; ans = other(asker)
        ev += [E(None, None, pause=0.6, do=[("scene", "word", ok, WD, ch)], chap=chap if k == 0 else None),
               E(asker, "¿Qué es esto?" if k == 0 else "¿Y esto qué es?", pause=3.0, do=[("qmark", 1)]),
               E(ans, f"¡Es {art}!", pause=0.7, do=[("qmark", 0), ("reveal", 1)]),
               E(asker, f"{word.capitalize()} empieza con {NAME[ch]}. ¡{syl}, {word}!", pause=0.5),
               E(ans, fact, pause=1.9 if extra else 0.6, do=extra),
               E(asker, f"Repite conmigo: ¡{word}!", pause=2.0)]
    return ev

def syl_block(ch, intro_who, chap):
    nm = NAME[ch]; o = other(intro_who)
    ev = [E(None, None, pause=0.8, do=[("scene", "syl", ch, VOW)], chap=chap),
          E(intro_who, f"¡Ahora la {nm} se junta con las vocales! Escucha cómo suenan.", pause=0.6)]
    for k, v in enumerate(VOW):
        w = intro_who if k % 2 == 0 else o; s = (ch + v).lower()
        ev += [E(w, f"{nm.capitalize()} con {v.lower()}… ¡{s}!", pause=0.6, do=[("rpop", k + 1)]),
               E(other(w), f"Repite: ¡{s}!", pause=1.9)]
    allsyl = ", ".join((ch + v).lower() for v in VOW)
    ev += [E(intro_who, f"¡Todas juntas, más rápido! {allsyl[0].upper() + allsyl[1:]}.", pause=2.4),
           E(o, "¡Muy bien! ¡Lo dijiste perfecto!", pause=1.0, do=[("confetti", 1)])]
    return ev

def sylword_block(sy, wd, icon, ch, lines, chap):
    a, b_, c_, d_, e_ = lines   # (quién, texto) x 5
    return [E(None, None, pause=0.6, do=[("scene", "sylword", sy, wd, icon, ch)], chap=chap),
            E(a[0], a[1], pause=0.6, do=[("rpop", 1)]),
            E(b_[0], b_[1], pause=0.6, do=[("rpop", k) for k in range(2, len(sy) + 1)] if len(sy) == 2 else [("rpop", 2)]),
            *([E(b_[0], "Y aquí: ¡" + sy[2].lower() + "!", pause=0.6, do=[("rpop", 3)])] if len(sy) > 2 else []),
            E(c_[0], c_[1], pause=2.2),
            E(d_[0], d_[1], pause=0.8, do=[("reveal", 1)]),
            E(e_[0], e_[1], pause=1.2, do=[("confetti", 1)])]

def dance(intro_who, intro, chap, p=14.0):
    return [E(None, None, pause=0.6, do=[("scene", "dance")], chap=chap), E(intro_who, intro, pause=p, do=[("dancing", 1)])]

# ---------- la S ----------
S_PART = letter_block("S", "tula", "Esta es… ¡la letra ese!", "La ese es curvita, curvita… ¡como una serpiente que se mueve!",
                      "Para decir ese, sonríe y sopla el aire entre los dientes, como la serpiente. ¡Escucha!", [("hiss", 1)])
S_PART += words_block("S", [
    ("sol", "SOL", "el sol", "Sol", "El sol brilla en el cielo y nos da luz y calorcito.", "pipo", []),
    ("serpiente", "SERPIENTE", "una serpiente", "Ser", "La serpiente no tiene patitas. Se arrastra por el suelo y hace así. ¡Escucha!", "tula", [("hiss", 1)]),
    ("sandia", "SANDÍA", "una sandía", "San", "La sandía es verde por fuera, roja por dentro, ¡y muy jugosa!", "pipo", []),
    ],
    "Palabras con S: sol, serpiente, sandía")
S_PART += syl_block("S", "tula", "SA, SE, SI, SO, SU")
S_PART += sylword_block(["SO", "PA"], "SOPA", "sopa", "S", [
    ("pipo", "Mira, aquí hay una sílaba: ¡so!"),
    ("tula", "Y aquí hay otra: ¡pa! La pe, ¡la que ya conocemos!"),
    ("pipo", "Si las juntamos… so… pa… ¿Qué palabra es?"),
    ("tula", "¡Sopa!"),
    ("pipo", "¡Una sopa calentita! Sopla, sopla, que quema. ¡Fuuu!")], "¡SO y PA: SOPA!")
S_PART += [E(None, None, pause=0.8, do=[("scene", "count", 6, "sol")], chap="¡Contamos soles!"),
           E("pipo", "¡Cuántos soles! ¿Los contamos? Usa tu dedito.", pause=0.5)]
for i in range(1, 7):
    S_PART.append(E("tula" if i % 2 else "pipo", WORDS[i].capitalize() + ".", pause=0.6, do=[("pop", i)]))
S_PART.append(E("pipo", "¡Seis soles! Y seis también empieza con ese. ¡Seis, sol, ese!", pause=0.9, do=[("numeral", 6)]))

# ---------- la L ----------
L_PART = letter_block("L", "pipo", "¡Y ahora, otra letra nueva… la ele!", "La ele tiene un palito parado… y un piecito acostado. ¡Parece una sillita!",
                      "Para decir ele, pon la lengua arriba, detrás de los dientes. ¡La, la, la!", [])
L_PART += words_block("L", [
    ("luna", "LUNA", "la luna", "Lu", "La luna sale de noche y nos acompaña cuando vamos a dormir.", "tula", []),
    ("leon", "LEÓN", "un león", "Le", "El león tiene una melena grande y ruge muy fuerte: ¡grrr!", "pipo", []),
    ("limon", "LIMÓN", "un limón", "Li", "El limón es amarillo y muy ácido. ¡Uy, qué cara pones!", "tula", [])],
    "Palabras con L: luna, león, limón")
L_PART += syl_block("L", "pipo", "LA, LE, LI, LO, LU")
L_PART += sylword_block(["LU", "NA"], "LUNA", "luna", "L", [
    ("tula", "Aquí hay una sílaba: ¡lu!"),
    ("pipo", "Y aquí hay otra: ¡na!"),
    ("tula", "Las juntamos… lu… na… ¿Qué palabra es?"),
    ("pipo", "¡Luna!"),
    ("tula", "¡Luna empieza con ele! Buenas noches, luna.")], "¡LU y NA: LUNA!")
L_PART += sylword_block(["PE", "LO", "TA"], "PELOTA", "pelota", "P", [
    ("pipo", "¡Ahora una palabra más larga! Aquí dice: ¡pe!"),
    ("tula", "Aquí dice: ¡lo!"),
    ("pipo", "Pe… lo… ta… ¿Qué palabra es?"),
    ("tula", "¡Pelota! ¡Y tiene la ele escondida en el medio: lo!"),
    ("pipo", "¡Boing, boing! ¡Qué bien lo hiciste!")], "¡PE, LO, TA: PELOTA!")

# ---------- juegos ----------
START = [E(None, None, pause=1.0, do=[("scene", "card", "¿CON QUÉ LETRA EMPIEZA?", "yellow", ["L_S", "L_L"])], chap="Juego: ¿empieza con S o con L?"),
         E("pipo", "¡A jugar! Te muestro un dibujo y tú me dices: ¿empieza con ese o con ele?", pause=0.6),
         E("tula", "¡Escucha bien el primer sonido!", pause=0.6)]
for ok, WD, art, ch, who in (("sol", "SOL", "sol", "S", "tula"), ("leon", "LEÓN", "león", "L", "pipo"),
                             ("loro", "LORO", "loro", "L", "tula"), ("sopa", "SOPA", "sopa", "S", "pipo")):
    START += [E(None, None, pause=0.8, do=[("scene", "vstart", ok, WD, ch, ["S", "L"], "¿CON QUÉ LETRA|EMPIEZA?")]),
              E(who, f"¿Con qué letra empieza {art}? ¿Con ese o con ele?", pause=3.4, do=[("qmark", 1)]),
              E(other(who), f"¡Con la {NAME[ch]}! {(ch + WD[1]).lower().capitalize()}, {art}.", pause=1.0, do=[("qmark", 0), ("reveal", 1)])]
START.append(E("tula", "¡Muy bien! ¡Ya distingues la ese y la ele!", pause=0.6, do=[("confetti", 1)]))

ODD = [E(None, None, pause=1.0, do=[("scene", "card", "¿CUÁL NO VA?", "pink")], chap="Juego: ¿cuál no empieza igual?"),
       E("tula", "¡Uy! Se escondió un dibujo que no empieza con la misma letra. ¿Lo encuentras?", pause=0.6)]
for items, oi, lab, cn, q, a, who in (
        ([("sol", None, 1), ("sandia", None, 1), ("luna", None, 1), ("sombrero", None, 1)], 2, "¡LA LUNA!", "orange",
         "Sol, sandía, luna, sombrero… ¿Cuál no empieza con ese?", "¡La luna! Luna empieza con ele.", "pipo"),
        ([("leon", None, 1), ("limon", None, 1), ("loro", None, 1), ("serpiente", None, 1)], 3, "¡LA SERPIENTE!", "green",
         "León, limón, loro, serpiente… ¿Cuál no empieza con ele?", "¡La serpiente! Serpiente empieza con ese.", "tula")):
    ODD += [E(None, None, pause=0.6, do=[("scene", "odd", items, oi, lab, cn, "¿CUÁL NO EMPIEZA IGUAL?")]),
            E(who, q, pause=3.2, do=[("qmark", 1)]),
            E(other(who), a, pause=1.0, do=[("qmark", 0), ("reveal", 1)])]

SOUND = [E(None, None, pause=1.0, do=[("scene", "card", "¿CÓMO SUENA?", "cyan")], chap="Juego: ¿cómo suena?"),
         E("tula", "¡Ahora, un juego de sílabas! Dos letras se juntan… y tú me dices cómo suenan.", pause=0.6)]
for c_, v, who in (("S", "O", "pipo"), ("L", "A", "tula"), ("S", "I", "pipo"), ("L", "U", "tula")):
    s = (c_ + v).lower()
    SOUND += [E(None, None, pause=0.6, do=[("scene", "sylq", c_, v)]),
              E(who, f"La {NAME[c_]} con la {v.lower()}… ¿cómo suena?", pause=3.2, do=[("qmark", 1)]),
              E(other(who), f"¡{s.capitalize()}! ¡{s.capitalize()}!", pause=1.0, do=[("qmark", 0), ("reveal", 1)])]

FIND = [E(None, None, pause=1.0, do=[("scene", "card", "¡ENCUENTRA LA LETRA!", "orange")], chap="Juego: encuentra la letra"),
        E("pipo", "¡Vamos a buscar letras! Señálala con tu dedito.", pause=0.6)]
for seq, idx, ch, who in ((["L", "S", "M"], 1, "S", "pipo"), (["P", "A", "L"], 2, "L", "tula"),
                          (["S", "L", "O"], 0, "S", "pipo")):
    FIND += [E(None, None, pause=0.6, do=[("scene", "lfind", seq, idx, ch)]),
             E(who, f"¿Dónde está la {NAME[ch]}?", pause=3.4, do=[("qmark", 1)]),
             E(other(who), f"¡Aquí está! ¡La {NAME[ch]}!", pause=1.0, do=[("qmark", 0), ("reveal", 1)])]

GONE = [E(None, None, pause=1.0, do=[("scene", "card", "¿QUÉ FALTA?", "purple")], chap="Juego: ¿qué falta?"),
        E("tula", "¡Un juego de memoria! Mira bien… cierra los ojitos… ¿y qué falta?", pause=0.6)]
for objs, mi, lab, cn, look, q, a, who in (([("loro", None), ("sombrero", None), ("limon", None), ("leon", None)], 2, "¡EL LIMÓN!", "yellow",
                                            "Mira bien: el loro, el sombrero, el limón y el león.", "¿Qué falta?", "¡El limón! Limón, con ele.", "tula"),):
    GONE += [E(None, None, pause=0.5, do=[("scene", "gone", objs, mi, lab, cn)]),
             E(who, look, pause=1.2),
             E(other(who), "¡Cierra los ojitos!", pause=1.6, do=[("sa", 1)]),
             E(who, q, pause=3.0, do=[("sb", 1), ("qmark", 1)]),
             E(other(who), a, pause=1.0, do=[("qmark", 0), ("reveal", 1)])]

REV_IT = [("S", "sol", "SOL"), ("S", "serpiente", "SERPIENTE"), ("S", "sandia", "SANDÍA"), ("L", "luna", "LUNA"), ("L", "leon", "LEÓN")]
REVIEW = [E(None, None, pause=1.0, do=[("scene", "lreview", REV_IT)], chap="Repaso: la S y la L"),
          E("tula", "¡Repasemos! Dilo conmigo.", pause=0.6)]
for i, (ch, ok, wd) in enumerate(REV_IT, 1):
    REVIEW.append(E("tula" if i % 2 else "pipo", f"¡{NAME[ch].capitalize()}, de {wd.lower()}!", pause=1.0, do=[("rpop", i)]))
REVIEW += [E("pipo", "Y ahora las sílabas. Sa, se, si, so, su.", pause=2.4),
           E("tula", "La, le, li, lo, lu.", pause=2.4),
           E("pipo", "¡Bravo! ¡Ya sabes la ese y la ele!", pause=2.0, do=[("confetti", 1)])]

OUTRO = [
    E(None, None, pause=0.6, do=[("scene", "bye")], chap="Despedida"),
    E("tula", "¡Lo hiciste muy, muy bien, amiguito!"),
    E("pipo", "Hoy aprendimos la ese, de sol y de serpiente… ¡y la ele, de luna y de león!", pause=0.6),
    E("tula", "En casa, busca cosas que empiecen con ese o con ele. ¿Cuántas encontraste?", pause=2.2),
    E("tula", "Nos vemos en el próximo video. ¡Adiós!"),
    E("pipo", "¡Chau, chau! ¡Pío, pío!", pause=1.0),
    E(None, None, pause=8.0, do=[("scene", "end")]),
]

def build():
    ev = list(INTRO) + S_PART
    ev += dance("pipo", "¡Ya conocemos la ese! ¡Pausa para bailar! Muévete como una serpiente: para un lado, para el otro… ¡y otra vez!", "Pausa para bailar")
    ev += L_PART + START + ODD
    ev += dance("tula", "¡A bailar otra vez! Canta conmigo con la ele: ¡la, la, la! ¡Y aplaude: la, la, la!", "¡A bailar y cantar: la, la, la!")
    ev += SOUND + FIND + GONE + REVIEW + OUTRO
    return ev

if __name__ == "__main__":
    ev = build(); words = sum(len(e["text"].split()) for e in ev if e["text"])
    print(len(ev), "eventos,", words, "palabras,", round(sum(e["pause"] for e in ev), 1), "s de pausas")
    for e in ev:
        if e["text"]: print(e["who"], "|", e["text"])
