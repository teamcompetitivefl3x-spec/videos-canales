# SHORT: "¿Qué come?" — adivina la comida de cada animal con Tula y Pipo (2026-12-16)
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
TITLE = ("¿QUÉ", "COME?")

def E(who=None, text=None, pause=0.35, do=None):
    return dict(who=who, text=text, pause=pause, do=do or [])

def build():
    ev = [E(None, None, pause=0.3, do=[("scene", "card", "¿QUIÉN TIENE HAMBRE?", "orange", ["mono", "conejo", "vaca", "perro"])]),
          E("tula", "¡Hola! Los animales tienen hambre."),
          E("pipo", "¿Nos ayudas a darles de comer?", pause=0.3)]
    # ronda 1: mono -> plátano
    ev += [E(None, None, pause=0.5, do=[("scene", "eat", "mono", ["pelota", "banana", "zapato"], 1, "¿QUÉ COME EL MONO?", "¡PLÁTANO!", "yellow")]),
           E("tula", "¿Qué come el mono?", pause=2.3, do=[("qmark", 1)]),
           E("pipo", "¡El plátano! ¡Ñam, ñam, ñam!", pause=0.9, do=[("qmark", 0), ("reveal", 1)])]
    # ronda 2: conejo -> zanahoria
    ev += [E(None, None, pause=0.5, do=[("scene", "eat", "conejo", ["zanahoria", "gorro", "regalo"], 0, "¿QUÉ COME EL CONEJO?", "¡ZANAHORIA!", "orange")]),
           E("pipo", "¿Y qué come el conejo?", pause=2.3, do=[("qmark", 1)]),
           E("tula", "¡La zanahoria! ¡Qué rica!", pause=0.9, do=[("qmark", 0), ("reveal", 1)])]
    # ronda 3: vaca -> pasto
    ev += [E(None, None, pause=0.5, do=[("scene", "eat", "vaca", ["guante", "auto", "pasto"], 2, "¿QUÉ COME LA VACA?", "¡PASTO!", "green")]),
           E("tula", "¿Qué come la vaca?", pause=2.3, do=[("qmark", 1)]),
           E("pipo", "¡Pasto verde! ¡Muuu!", pause=1.2, do=[("qmark", 0), ("reveal", 1)])]
    # ronda 4: perro -> hueso (las tres se pueden comer, hay que pensar)
    ev += [E(None, None, pause=0.5, do=[("scene", "eat", "perro", ["pasto", "hueso", "zanahoria"], 1, "¿QUÉ QUIERE EL PERRO?", "¡EL HUESO!", "pink")]),
           E("pipo", "Esta es difícil. ¿Qué quiere el perro?", pause=2.3, do=[("qmark", 1)]),
           E("tula", "¡El hueso! ¡Muy bien!", pause=1.4, do=[("qmark", 0), ("reveal", 1), ("confetti", 1)])]
    ev += [E(None, None, pause=0.2, do=[("scene", "card", "¡GRACIAS!", "pink", ["perro", "vaca", "conejo", "mono"])]),
           E("tula", "¡Todos comieron! ¡Gracias por ayudar!", pause=0.3, do=[("confetti", 1)]),
           E("pipo", "¿Y tú, qué comiste hoy? ¡Adiós!", pause=1.3)]
    return ev

if __name__ == "__main__":
    ev = build(); print(len(ev), "eventos")
