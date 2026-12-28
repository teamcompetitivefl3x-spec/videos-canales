# SHORT: "¿Dónde vive?" — granja, mar o selva: adivina la casa de cada animal con Tula y Pipo (2026-12-28)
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
TITLE = ("¿DÓNDE", "VIVE?")

def E(who=None, text=None, pause=0.35, do=None):
    return dict(who=who, text=text, pause=pause, do=do or [])

def other(w): return "tula" if w == "pipo" else "pipo"

# (sprite, zona 0 granja | 1 mar | 2 selva, "¡EN LA GRANJA!", color, quién pregunta, pregunta, respuesta)
ROUNDS = [
    ("vaca", 0, "¡EN LA GRANJA!", "green", "tula", "¿Dónde vive la vaca?", "¡En la granja! ¡Muuu!"),
    ("pulpo", 1, "¡EN EL MAR!", "blue", "pipo", "¿Y el pulpo? ¿Dónde vive?", "¡En el mar! Nada con sus ocho brazos."),
    ("leon", 2, "¡EN LA SELVA!", "orange", "tula", "¿Dónde vive el león?", "¡En la selva! ¡Grrr!"),
    ("delfin", 1, "¡EN EL MAR!", "cyan", "pipo", "¿Dónde vive el delfín?", "¡En el mar! Salta entre las olas."),
    ("mono", 2, "¡EN LA SELVA!", "orange", "tula", "La última. ¿Dónde vive el mono?", "¡En la selva! Salta de árbol en árbol."),
]

def build():
    ev = [E(None, None, pause=0.3, do=[("scene", "card", "¡A SU CASITA!", "green", ["vaca", "pulpo", "leon"])]),
          E("tula", "¡Hola! Estos animalitos se perdieron."),
          E("pipo", "¿Nos ayudas a llevarlos a su casa?", pause=0.3)]
    for i, (spr, z, lab, cn, wq, tq, tr) in enumerate(ROUNDS):
        last = i == len(ROUNDS) - 1
        dor = [("qmark", 0), ("reveal", 1)] + ([("confetti", 1)] if last else [])
        ev += [E(None, None, pause=0.4, do=[("scene", "home", spr, z, lab, cn)]),
               E(wq, tq, pause=2.3, do=[("qmark", 1)]),
               E(other(wq), tr, pause=1.3 if last else 0.9, do=dor)]
    ev += [E(None, None, pause=0.2, do=[("scene", "card", "¡TODOS EN CASA!", "pink", ["mono", "delfin", "vaca"])]),
           E("tula", "¡Muy bien! ¡Todos llegaron a su casa!", pause=0.3, do=[("confetti", 1)]),
           E("pipo", "¿Y tú, dónde vives? ¡Adiós!", pause=1.3)]
    return ev

if __name__ == "__main__":
    ev = build(); print(len(ev), "eventos")
