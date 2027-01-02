# SHORT: "¿Quién hace este sonido?" — adivina el animal por su sonido con Tula y Pipo (2027-01-02)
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
TITLE = ("¿QUIÉN HACE", "ESTE SONIDO?")

def E(who=None, text=None, pause=0.35, do=None):
    return dict(who=who, text=text, pause=pause, do=do or [])

def other(w): return "tula" if w == "pipo" else "pipo"

# (animal, sonido en pantalla, nombre, quién hace el sonido, sonido dicho, pregunta, respuesta)
ROUNDS = [
    ("perro", "¡GUAU!", "PERRO", "tula", "¡Guau, guau!", "¿Quién hace guau?", "¡El perro!"),
    ("gato", "¡MIAU!", "GATO", "pipo", "¡Miau, miau!", "¿Y quién hace miau?", "¡El gato!"),
    ("pato", "¡CUAC!", "PATO", "tula", "¡Cuac, cuac!", "¿Quién hace cuac?", "¡El pato!"),
    ("oveja", "¡BEEE!", "OVEJA", "pipo", "¡Beee, beee!", "¿Quién hace beee?", "¡La oveja!"),
    ("rana", "¡CROAC!", "RANA", "tula", "¡Croac, croac!", "La última. ¿Quién hace croac?", "¡La rana! ¡Salta, salta!"),
]

def build():
    ev = [E(None, None, pause=0.3, do=[("scene", "card", "¡ESCUCHA BIEN!", "green", ["sil:perro", "sil:gato", "sil:pato"])]),
          E("tula", "¡Hola! Escucha el sonido."),
          E("pipo", "¿Adivinas qué animal es?", pause=0.3)]
    for i, (ak, snd, name, wq, said, tq, tr) in enumerate(ROUNDS):
        last = i == len(ROUNDS) - 1
        dor = [("qmark", 0), ("reveal", 1)] + ([("confetti", 1)] if last else [])
        ev += [E(None, None, pause=0.35, do=[("scene", "animal", ak, snd, name)]),
               E(wq, said, pause=0.2, do=[("qmark", 1)]),
               E(other(wq), tq, pause=2.2),
               E(wq, tr, pause=1.3 if last else 0.8, do=dor)]
    ev += [E(None, None, pause=0.2, do=[("scene", "card", "¡MUY BIEN!", "pink", ["perro", "gato", "oveja"])]),
           E("tula", "¡Adivinaste todos!", pause=0.3, do=[("confetti", 1)]),
           E("pipo", "¿Qué sonido hace tu animal favorito? ¡Adiós!", pause=1.3)]
    return ev

if __name__ == "__main__":
    ev = build(); print(len(ev), "eventos")
