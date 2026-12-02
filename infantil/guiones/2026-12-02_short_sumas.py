# SHORT: "¿Cuánto es? ¡Sumas fáciles!" — juntar y contar con Tula y Pipo (2026-12-02)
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
TITLE = ("¿CUÁNTO", "ES?")

def E(who=None, text=None, pause=0.35, do=None):
    return dict(who=who, text=text, pause=pause, do=do or [])

# (a, b, objeto, quién empieza, "aquí hay…", "¡llega…!", "¿cuántos…?", respuesta)
ROUNDS = [
    (1, 1, "estrella", "tula", "Aquí hay una estrella.", "¡Y llega una estrella más!", "¿Cuántas estrellas hay ahora?",
     "¡Dos! Uno más uno, son dos."),
    (2, 1, "pez", "pipo", "Aquí nadan dos peces.", "¡Y llega un pececito más!", "¿Cuántos peces hay?",
     "¡Tres! Dos más uno, son tres."),
    (2, 2, "globo", "tula", "Tengo dos globos.", "¡Y yo traigo dos globos más!", "¿Cuántos globos hay ahora?",
     "¡Cuatro! Dos más dos, son cuatro."),
]

def build():
    ev = [E(None, None, pause=0.3, do=[("scene", "card", "¡A SUMAR!", "green", ["estrella", "pez", "globo"])]),
          E("pipo", "¡Hola! ¡Juguemos a sumar!"),
          E("tula", "Sumar es juntar. ¡Cuenta con tu dedito!", pause=0.3)]
    for a, b, obj, who, have, more, q, ans in ROUNDS:
        other = "pipo" if who == "tula" else "tula"
        ev += [E(None, None, pause=0.3, do=[("scene", "sum", a, b, obj)]),
               E(who, have, pause=0.4, do=[("sa", 1)]),
               E(other, more, pause=0.4, do=[("sb", 1)]),
               E(who, q, pause=2.4, do=[("qmark", 1)]),
               E(other, ans, pause=0.8, do=[("qmark", 0), ("sc", 1)])]
    ev += [E(None, None, pause=0.2, do=[("scene", "bye")]),
           E("pipo", "¡Bravo! ¡Ya sabes sumar!", pause=0.3, do=[("confetti", 1)]),
           E("tula", "¡Hasta la próxima, amiguito! ¡Adiós!", pause=1.3)]
    return ev

if __name__ == "__main__":
    ev = build(); print(len(ev), "eventos")
