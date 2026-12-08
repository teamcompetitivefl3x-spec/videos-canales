# SHORT: "¿Qué color sale? ¡Mezcla colores!" — magia de colores con Tula y Pipo (2026-12-08)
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
TITLE = ("¿QUÉ COLOR", "SALE?")

def E(who=None, text=None, pause=0.35, do=None):
    return dict(who=who, text=text, pause=pause, do=do or [])

# (color A, color B, resultado, "NOMBRE", nombre A, nombre B, nombre resultado, quién empieza)
ROUNDS = [
    ("red", "yellow", "orange", "¡NARANJA!", "rojo", "amarillo", "naranja", "tula"),
    ("blue", "yellow", "green", "¡VERDE!", "azul", "amarillo", "verde", "pipo"),
    ("red", "white", "pink", "¡ROSADO!", "rojo", "blanco", "rosado", "tula"),
]

def build():
    ev = [E(None, None, pause=0.3, do=[("scene", "card", "¡MEZCLA COLORES!", "purple", ["M_red", "M_yellow", "M_blue"])]),
          E("pipo", "¡Hola! ¡Hoy hacemos magia con colores!"),
          E("tula", "Juntamos dos colores… ¡y sale uno nuevo!", pause=0.3)]
    for ca, cb, cr, lab, na, nb, nr, who in ROUNDS:
        other = "pipo" if who == "tula" else "tula"
        ev += [E(None, None, pause=0.3, do=[("scene", "mix", ca, cb, cr, lab)]),
               E(who, f"Un poquito de {na}…", pause=0.3, do=[("sa", 1)]),
               E(other, f"…y un poquito de {nb}.", pause=0.3, do=[("sb", 1)]),
               E(who, "¿Qué color sale?", pause=2.4, do=[("qmark", 1)]),
               E(other, f"¡{nr.capitalize()}! ¡{na.capitalize()} y {nb} hacen {nr}!", pause=0.9, do=[("qmark", 0), ("reveal", 1)])]
    ev += [E(None, None, pause=0.2, do=[("scene", "bye")]),
           E("pipo", "¡Bravo! ¡Eres un mago de los colores!", pause=0.3, do=[("confetti", 1)]),
           E("tula", "¡Hasta la próxima, amiguito! ¡Adiós!", pause=1.3)]
    return ev

if __name__ == "__main__":
    ev = build(); print(len(ev), "eventos")
