# SHORT: "¿Cómo suena?" — junta las letras (sílabas) con Tula y Pipo (2026-12-20)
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
TITLE = ("¡JUNTA LAS", "LETRAS!")
NAME = {"M": "eme", "P": "pe", "S": "ese", "L": "ele"}

def E(who=None, text=None, pause=0.35, do=None):
    return dict(who=who, text=text, pause=pause, do=do or [])

def other(w): return "pipo" if w == "tula" else "tula"

def build():
    ev = [E(None, None, pause=0.3, do=[("scene", "card", "¿CÓMO SUENA?", "cyan", ["L_M", "L_A"])]),
          E("tula", "¡Hola! Hoy jugamos a juntar letras."),
          E("pipo", "Dos letras se juntan… ¡y tú dices cómo suenan!", pause=0.3)]
    for c_, v, ej, who in (("M", "A", "Ma, de mamá.", "tula"), ("P", "E", "Pe, de pelota.", "pipo"), ("S", "O", "So, de sopa.", "tula")):
        s = (c_ + v).lower().capitalize()
        ev += [E(None, None, pause=0.5, do=[("scene", "sylq", c_, v)]),
               E(who, f"La {NAME[c_]} con la {v.lower()}… ¿cómo suena?", pause=2.4, do=[("qmark", 1)]),
               E(other(who), f"¡{s}! {ej}", pause=0.9, do=[("qmark", 0), ("reveal", 1)])]
    # palabra final: PA + TO = PATO
    ev += [E(None, None, pause=0.5, do=[("scene", "sylword", ["PA", "TO"], "PATO", "pato", "P")]),
           E("pipo", "¡Ahora una palabra! Pa…", pause=0.4, do=[("rpop", 1)]),
           E("pipo", "to…", pause=0.4, do=[("rpop", 2)]),
           E("tula", "Pa, to… ¿qué dice?", pause=2.2),
           E("pipo", "¡Pato! ¡Cuac, cuac!", pause=1.0, do=[("reveal", 1), ("confetti", 1)])]
    ev += [E(None, None, pause=0.2, do=[("scene", "card", "¡MUY BIEN!", "pink", ["pato", "sopa", "pelota"])]),
           E("tula", "¡Muy bien! ¡Ya sabes juntar letras!", pause=0.3, do=[("confetti", 1)]),
           E("pipo", "¿Qué palabra sabes tú? ¡Adiós!", pause=1.3)]
    return ev

if __name__ == "__main__":
    ev = build(); print(len(ev), "eventos")
