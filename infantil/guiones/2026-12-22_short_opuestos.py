# SHORT: "¿Qué es lo contrario?" — juego de opuestos con Tula y Pipo (2026-12-22)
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
TITLE = ("¿QUÉ ES LO", "CONTRARIO?")

def E(who=None, text=None, pause=0.35, do=None):
    return dict(who=who, text=text, pause=pause, do=do or [])

def other(w): return "tula" if w == "pipo" else "pipo"

# (clave, A, B, color A, color B, quién nombra A, texto A, pregunta, respuesta)
ROUNDS = [
    ("temp", "CALIENTE", "FRÍO", "red", "cyan", "tula", "Este chocolate está caliente. ¡Sale humito!", "¿Qué es lo contrario de caliente?", "¡Frío! Como el helado."),
    ("vel", "RÁPIDO", "LENTO", "red", "purple", "pipo", "¡El auto va rápido! ¡Brum!", "¿Y lo contrario de rápido?", "¡Lento! Como el caracol."),
    ("puerta", "ABIERTA", "CERRADA", "green", "red", "tula", "La puerta está abierta.", "¿Lo contrario de abierta?", "¡Cerrada! ¡Toc, toc!"),
    ("dia", "DÍA", "NOCHE", "yellow", "purple", "pipo", "Salió el sol. ¡Es de día!", "Esta es difícil. ¿Lo contrario de día?", "¡La noche! Con la luna y las estrellas."),
]

def build():
    ev = [E(None, None, pause=0.3, do=[("scene", "card", "¡LOS OPUESTOS!", "orange", ["sol", "luna"])]),
          E("tula", "¡Hola! Hoy jugamos a los opuestos."),
          E("pipo", "¿Sabes qué es lo contrario? ¡Vamos a ver!", pause=0.3)]
    for i, (key, A, B, ca, cb, wa, ta, tq, tr) in enumerate(ROUNDS):
        wq = other(wa)
        last = i == len(ROUNDS) - 1
        ev += [E(None, None, pause=0.4, do=[("scene", "opp", key, A, B, ca, cb)]),
               E(wa, ta, pause=0.3, do=[("sa", 1)]),
               E(wq, tq, pause=2.4, do=[("qmark", 1)]),
               E(wa, tr, pause=1.3 if last else 1.1, do=[("qmark", 0), ("sb", 1)])]
    ev += [E(None, None, pause=0.2, do=[("scene", "bye")]),
           E("tula", "¡Muy bien! ¡Sabes muchos opuestos!", pause=0.3, do=[("confetti", 1)]),
           E("pipo", "¿Qué otro opuesto conoces tú? ¡Adiós!", pause=1.3)]
    return ev

if __name__ == "__main__":
    ev = build(); print(len(ev), "eventos")
