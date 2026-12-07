# Episodio infantil: "¡Las letras M y P con Tula y Pipo!" (largo, 2026-12-07) — letras, palabras y sílabas MA ME MI MO MU / PA PE PI PO PU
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
TITLE = ("¡LAS LETRAS", "M Y P!")
THUMB = {"lines": ("¡LETRAS", "M Y P!"), "objs": ["L_M", "mono", "L_P"], "x": (840, 1380), "y": 650, "size": 300}
NAME = {"M": "eme", "P": "pe"}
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
    E("pipo", "Tula, ¿qué vamos a aprender hoy?"),
    E("tula", "¡Hoy vamos a conocer dos letras nuevas: la eme… y la pe!", pause=0.6,
      do=[("scene", "card", "¡LAS LETRAS M Y P!", "pink", ["L_M", "L_P"])]),
    E("pipo", "¿La pe? ¡Mi nombre empieza con la pe! Pi, po… ¡Pipo!", pause=0.5),
    E("tula", "¡Así es! Ya conocemos las vocales: a, e, i, o, u. Hoy las vamos a juntar con estas letras nuevas.", pause=0.5),
    E("pipo", "Mira, escucha y repite en voz alta. ¿Listo? ¡Vamos!", pause=0.8),
]

def letter_block(ch, who, first, shape, mouth):
    o = other(who); nm = NAME[ch]
    return [E(None, None, pause=0.8, do=[("scene", "letter", ch)], chap=f"La letra {ch}"),
            E(who, first, pause=0.6),
            E(o, f"Esta es la {nm} grande.", pause=0.4),
            E(who, f"Y esta es la {nm} pequeñita.", pause=0.6, do=[("pop", 2)]),
            E(o, shape, pause=0.6),
            E(who, mouth, pause=0.4),
            E(o, f"Ahora tú. Dilo fuerte: ¡{nm}!", pause=2.0),
            E(who, f"¡Otra vez! ¡{nm.capitalize()}, {nm}, {nm}!", pause=2.2)]

def words_block(ch, items, chap):
    ev = []
    for k, (ok, WD, art, syl, fact, asker) in enumerate(items):
        word = art.split(" ", 1)[1]; ans = other(asker)
        ev += [E(None, None, pause=0.6, do=[("scene", "word", ok, WD, ch)], chap=chap if k == 0 else None),
               E(asker, "¿Qué es esto?" if k == 0 else "¿Y esto qué es?", pause=3.0, do=[("qmark", 1)]),
               E(ans, f"¡Es {art}!", pause=0.7, do=[("qmark", 0), ("reveal", 1)]),
               E(asker, f"{word.capitalize()} empieza con {NAME[ch]}. ¡{syl}, {word}!", pause=0.5),
               E(ans, fact, pause=0.6),
               E(asker, f"Repite conmigo: ¡{word}!", pause=2.0)]
    return ev

def syl_block(ch, intro_who, chap):
    nm = NAME[ch]; o = other(intro_who)
    ev = [E(None, None, pause=0.8, do=[("scene", "syl", ch, VOW)], chap=chap),
          E(intro_who, f"¡Ahora la {nm} se va a juntar con las vocales! Escucha cómo suenan.", pause=0.6)]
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
            E(b_[0], b_[1], pause=0.6, do=[("rpop", 2)]),
            E(c_[0], c_[1], pause=2.2),
            E(d_[0], d_[1], pause=0.8, do=[("reveal", 1)]),
            E(e_[0], e_[1], pause=1.2, do=[("confetti", 1)])]

def dance(intro_who, intro, chap):
    return [E(None, None, pause=0.6, do=[("scene", "dance")], chap=chap), E(intro_who, intro, pause=15.0, do=[("dancing", 1)])]

# ---------- la M ----------
M_PART = letter_block("M", "tula", "Esta es… ¡la letra eme!", "La eme tiene dos montañitas. ¡Sube, baja, sube, baja!",
                      "Para decir eme, junta los labios, así.")
M_PART += words_block("M", [
    ("mono", "MONO", "un mono", "Mo", "Al mono le encanta trepar a los árboles y comer bananas.", "pipo"),
    ("manzana", "MANZANA", "una manzana", "Man", "La manzana es una fruta redonda, roja y muy rica.", "tula"),
    ("mariposa", "MARIPOSA", "una mariposa", "Ma", "La mariposa tiene alas de colores y vuela despacito, de flor en flor.", "pipo")],
    "Palabras con M: mono, manzana, mariposa")
M_PART += syl_block("M", "tula", "MA, ME, MI, MO, MU")
M_PART += sylword_block(["MA", "MÁ"], "MAMÁ", "corazon", "M", [
    ("pipo", "Mira, aquí hay una sílaba: ¡ma!"),
    ("tula", "Y aquí hay otra: ¡ma!"),
    ("pipo", "Si las juntamos… ma… ma… ¿Qué palabra es?"),
    ("tula", "¡Mamá!"),
    ("pipo", "¡Mamá empieza con eme! Ahora corre y dale un abrazo bien grande a mamá.")], "¡MA y MA: MAMÁ!")
M_PART += [E(None, None, pause=0.8, do=[("scene", "count", 5, "mariposa")], chap="¡Contamos mariposas!"),
           E("pipo", "¡Mira cuántas mariposas! ¡Cuéntalas conmigo!", pause=0.5)]
for i in range(1, 6):
    M_PART.append(E("pipo", WORDS[i].capitalize() + ".", pause=0.6, do=[("pop", i)]))
M_PART.append(E("tula", "¡Cinco mariposas! Y mariposa empieza con… ¡eme!", pause=0.9, do=[("numeral", 5)]))

# ---------- la P ----------
P_PART = letter_block("P", "pipo", "¡Y ahora mi letra favorita… la pe!", "La pe tiene un palito largo y una pancita redonda.",
                      "Para decir pe, junta los labios y suelta el aire, así.")
P_PART += words_block("P", [
    ("pato", "PATO", "un pato", "Pa", "El pato nada en el agua y dice: ¡cuac, cuac!", "tula"),
    ("pelota", "PELOTA", "una pelota", "Pe", "La pelota es redonda y rebota muy alto. ¡Boing, boing!", "pipo"),
    ("pera", "PERA", "una pera", "Pe", "La pera es una fruta jugosa y dulce.", "tula")],
    "Palabras con P: pato, pelota, pera")
P_PART += syl_block("P", "pipo", "PA, PE, PI, PO, PU")
P_PART += sylword_block(["PA", "PÁ"], "PAPÁ", "corazon", "P", [
    ("tula", "Aquí hay una sílaba: ¡pa!"),
    ("pipo", "Y aquí hay otra: ¡pa!"),
    ("tula", "Las juntamos… pa… pa… ¿Qué palabra es?"),
    ("pipo", "¡Papá!"),
    ("tula", "¡Papá empieza con pe! ¿Le das un abrazo a papá también?")], "¡PA y PA: PAPÁ!")
P_PART += sylword_block(["PI", "PO"], "PIPO", "pipo", "P", [
    ("pipo", "¡Ahora una palabra muy especial! Aquí dice: ¡pi!"),
    ("tula", "Y aquí dice: ¡po!"),
    ("tula", "Pi… po… pi… po… ¿Qué palabra es?"),
    ("pipo", "¡Pipo! ¡Es mi nombre!"),
    ("tula", "¡Pipo empieza con pe! ¡Pío, pío!")], "¡PI y PO: PIPO!")

# ---------- juegos ----------
QUIZ = [E(None, None, pause=1.2, do=[("scene", "quiz_intro")], chap="Juego: ¿cuántos hay?"),
        E("tula", "¡A jugar! Mira bien y dime cuántos hay.", pause=0.8)]
for n, ok, pl, masc, who in ((3, "pato", "patos", True, "pipo"), (4, "pelota", "pelotas", False, "tula"),
                             (2, "mono", "monos", True, "pipo")):
    QUIZ += [E(None, None, pause=0.8, do=[("scene", "quiz", n, ok)]),
             E(who, f"¿Cuántos {pl} hay?" if masc else f"¿Cuántas {pl} hay?", pause=3.6, do=[("qmark", 1), ("popall", 1)]),
             E(other(who), f"¡{WORDS[n].capitalize()}! ¡Hay {WORDS[n]} {pl}!", pause=0.9, do=[("qmark", 0), ("numeral", n)])]

START = [E(None, None, pause=1.0, do=[("scene", "card", "¿CON QUÉ LETRA EMPIEZA?", "yellow", ["L_M", "L_P"])], chap="Juego: ¿empieza con M o con P?"),
         E("pipo", "¡Otro juego! Te muestro un dibujo y tú me dices: ¿empieza con eme o con pe?", pause=0.6),
         E("tula", "¡Escucha bien el primer sonido!", pause=0.6)]
for ok, WD, art, ch, who in (("mono", "MONO", "mono", "M", "tula"), ("pez", "PEZ", "pez", "P", "pipo"),
                             ("mariposa", "MARIPOSA", "mariposa", "M", "tula"), ("perro", "PERRO", "perro", "P", "pipo"),
                             ("manzana", "MANZANA", "manzana", "M", "tula"), ("pelota", "PELOTA", "pelota", "P", "pipo")):
    START += [E(None, None, pause=0.8, do=[("scene", "vstart", ok, WD, ch, ["M", "P"], "¿CON QUÉ LETRA|EMPIEZA?")]),
              E(who, f"¿Con qué letra empieza {art}? ¿Con eme o con pe?", pause=3.4, do=[("qmark", 1)]),
              E(other(who), f"¡Con la {NAME[ch]}! {(ch + WD[1]).lower().capitalize()}, {art}.", pause=1.0, do=[("qmark", 0), ("reveal", 1)])]
START.append(E("tula", "¡Muy bien! ¡Ya distingues la eme y la pe!", pause=0.6, do=[("confetti", 1)]))

SOUND = [E(None, None, pause=1.0, do=[("scene", "card", "¿CÓMO SUENA?", "cyan")], chap="Juego: ¿cómo suena?"),
         E("tula", "¡Ahora, un juego de sílabas! Dos letras se juntan… y tú me dices cómo suenan.", pause=0.6)]
for c_, v, who in (("P", "O", "pipo"), ("M", "I", "tula"), ("P", "A", "pipo"), ("M", "U", "tula"), ("P", "E", "pipo")):
    s = (c_ + v).lower()
    SOUND += [E(None, None, pause=0.6, do=[("scene", "sylq", c_, v)]),
              E(who, f"La {NAME[c_]} con la {v.lower()}… ¿cómo suena?", pause=3.2, do=[("qmark", 1)]),
              E(other(who), f"¡{s.capitalize()}! ¡{s.capitalize()}!", pause=1.0, do=[("qmark", 0), ("reveal", 1)])]

FIND = [E(None, None, pause=1.0, do=[("scene", "card", "¡ENCUENTRA LA LETRA!", "orange")], chap="Juego: encuentra la letra"),
        E("pipo", "¡Vamos a buscar letras! Señálala con tu dedito.", pause=0.6)]
for seq, idx, ch, who in ((["P", "M", "A"], 1, "M", "pipo"), (["M", "O", "P"], 2, "P", "tula"),
                          (["E", "P", "M"], 2, "M", "pipo")):
    FIND += [E(None, None, pause=0.6, do=[("scene", "lfind", seq, idx, ch)]),
             E(who, f"¿Dónde está la {NAME[ch]}?", pause=3.4, do=[("qmark", 1)]),
             E(other(who), f"¡Aquí está! ¡La {NAME[ch]}!", pause=1.0, do=[("qmark", 0), ("reveal", 1)])]

REV_IT = [("M", "mono", "MONO"), ("M", "manzana", "MANZANA"), ("M", "mariposa", "MARIPOSA"), ("P", "pato", "PATO"), ("P", "pelota", "PELOTA")]
REVIEW = [E(None, None, pause=1.0, do=[("scene", "lreview", REV_IT)], chap="Repaso: la M y la P"),
          E("tula", "¡Repasemos! Dilo conmigo.", pause=0.6)]
for i, (ch, ok, wd) in enumerate(REV_IT, 1):
    REVIEW.append(E("tula" if i % 2 else "pipo", f"¡{NAME[ch].capitalize()}, de {wd.lower()}!", pause=1.0, do=[("rpop", i)]))
REVIEW += [E("pipo", "Y ahora las sílabas. Ma, me, mi, mo, mu.", pause=2.4),
           E("tula", "Pa, pe, pi, po, pu.", pause=2.4),
           E("pipo", "¡Bravo! ¡Ya sabes la eme y la pe!", pause=2.0, do=[("confetti", 1)])]

OUTRO = [
    E(None, None, pause=0.6, do=[("scene", "bye")], chap="Despedida"),
    E("tula", "¡Lo hiciste muy, muy bien, amiguito!"),
    E("pipo", "Hoy aprendimos la eme, de mamá… ¡y la pe, de papá y de Pipo!", pause=0.6),
    E("tula", "En casa, busca cosas que empiecen con eme o con pe. ¿Cuántas encontraste?", pause=2.2),
    E("tula", "Nos vemos en el próximo video. ¡Adiós!"),
    E("pipo", "¡Chau, chau! ¡Pío, pío!", pause=1.0),
    E(None, None, pause=8.0, do=[("scene", "end")]),
]

def build():
    ev = list(INTRO) + M_PART
    ev += dance("pipo", "¡Ya conocemos la eme! ¡Hagamos una pausa para bailar! Mueve los brazos como alas de mariposa.", "Pausa para bailar")
    ev += P_PART + QUIZ + START
    ev += dance("tula", "¡Muy bien! ¡A bailar otra vez! Salta como una pelota. ¡Boing, boing!", "¡A bailar otra vez!")
    ev += SOUND + FIND + REVIEW + OUTRO
    return ev

if __name__ == "__main__":
    ev = build(); words = sum(len(e["text"].split()) for e in ev if e["text"])
    print(len(ev), "eventos,", words, "palabras,", round(sum(e["pause"] for e in ev), 1), "s de pausas")
    for e in ev:
        if e["text"]: print(e["who"], "|", e["text"])
