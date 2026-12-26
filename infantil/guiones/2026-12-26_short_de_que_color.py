# SHORT: "¿De qué color es?" — adivina el color de cada cosa con Tula y Pipo (2026-12-26)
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
TITLE = ("¿DE QUÉ", "COLOR ES?")

def E(who=None, text=None, pause=0.35, do=None):
    return dict(who=who, text=text, pause=pause, do=do or [])

def other(w): return "tula" if w == "pipo" else "pipo"

# (sprite, color, "¡COLOR!", quién pregunta, pregunta, respuesta)
ROUNDS = [
    ("tomate", "red", "¡ROJO!", "tula", "¿De qué color es el tomate?", "¡Rojo! Rojo como un camión de bomberos."),
    ("banana", "yellow", "¡AMARILLO!", "pipo", "¿Y el plátano? ¿De qué color es?", "¡Amarillo! Amarillo como el sol."),
    ("brocoli", "green", "¡VERDE!", "tula", "¿De qué color es el brócoli?", "¡Verde! Como un arbolito."),
    ("ballena", "blue", "¡AZUL!", "pipo", "¿De qué color es la ballena?", "¡Azul! Azul como el mar."),
    ("uvas", "purple", "¡MORADO!", "tula", "La última. ¿De qué color son las uvas?", "¡Morado! Son de color morado. ¡Qué ricas!"),
]

def build():
    ev = [E(None, None, pause=0.3, do=[("scene", "card", "¡A PINTAR!", "pink", ["tomate", "banana", "brocoli"])]),
          E("tula", "¡Hola! ¡Uy, estas cosas perdieron su color!"),
          E("pipo", "¿Nos ayudas a pintarlas? ¡Di el color!", pause=0.3)]
    for i, (spr, cn, lab, wq, tq, tr) in enumerate(ROUNDS):
        last = i == len(ROUNDS) - 1
        dor = [("qmark", 0), ("reveal", 1)] + ([("confetti", 1)] if last else [])
        ev += [E(None, None, pause=0.4, do=[("scene", "fruit", spr, "color", lab, cn)]),
               E(wq, tq, pause=2.3, do=[("qmark", 1)]),
               E(other(wq), tr, pause=1.3 if last else 0.9, do=dor)]
    ev += [E(None, None, pause=0.2, do=[("scene", "bye")]),
           E("tula", "¡Muy bien! ¡Sabes muchos colores!", pause=0.3, do=[("confetti", 1)]),
           E("pipo", "¿Cuál es tu color favorito? ¡Adiós!", pause=1.3)]
    return ev

if __name__ == "__main__":
    ev = build(); print(len(ev), "eventos")
