# SHORT: "¿Cuántos quedan? ¡Restas fáciles!" — quitar y contar con Tula y Pipo (2026-12-10)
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
FEM = ["cero", "una", "dos", "tres", "cuatro", "cinco", "seis", "siete", "ocho", "nueve", "diez"]
TITLE = ("¿CUÁNTOS", "QUEDAN?")

def E(who=None, text=None, pause=0.35, do=None):
    return dict(who=who, text=text, pause=pause, do=do or [])

def build():
    ev = [E(None, None, pause=0.3, do=[("scene", "card", "¡RESTAS FÁCILES!", "pink", ["globo", "burbuja", "estrella"])]),
          E("tula", "¡Hola! Hoy jugamos a quitar y contar."),
          E("pipo", "Si algo se va… ¿cuántos quedan?", pause=0.3)]
    # ronda 1: 3 globos, se va 1 -> quedan 2
    ev += [E(None, None, pause=0.3, do=[("scene", "down", 3, "globo", "¡GLOBOS!", "multi")]),
           E("tula", "Hay tres globos.", pause=0.3, do=[("numeral", 3)]),
           E("pipo", "¡Fuuu! ¡Uno se va volando!", pause=0.7, do=[("rpop", 3)]),
           E("tula", "¿Cuántos quedan?", pause=2.3, do=[("qmark", 1)]),
           E("pipo", "¡Dos! Tres menos uno… ¡dos!", pause=0.6, do=[("qmark", 0), ("numeral", 2)])]
    # ronda 2: 5 burbujas, Pipo revienta 2 -> quedan 3
    ev += [E(None, None, pause=0.3, do=[("scene", "down", 5, "burbuja", "¡BURBUJAS!", "multi")]),
           E("pipo", "Mira: cinco burbujas.", pause=0.3, do=[("numeral", 5)]),
           E("pipo", "¡Pop!", pause=0.25, do=[("rpop", 5)]),
           E("pipo", "¡Pop! Reventé dos.", pause=0.4, do=[("rpop", 4)]),
           E("tula", "¿Cuántas quedan?", pause=2.3, do=[("qmark", 1)]),
           E("pipo", "¡Tres! Cinco menos dos… ¡tres!", pause=0.6, do=[("qmark", 0), ("numeral", 3)])]
    # ronda 3: 4 estrellas, se van 3 -> queda 1
    ev += [E(None, None, pause=0.3, do=[("scene", "down", 4, "estrella", "¡ESTRELLAS!")]),
           E("tula", "Ahora hay cuatro estrellas.", pause=0.3, do=[("numeral", 4)]),
           E("pipo", "¡Una!", pause=0.2, do=[("rpop", 4)]),
           E("pipo", "¡Dos!", pause=0.2, do=[("rpop", 3)]),
           E("pipo", "¡Tres estrellas fugaces!", pause=0.6, do=[("rpop", 2)]),
           E("tula", "¿Cuántas quedan?", pause=2.3, do=[("qmark", 1)]),
           E("pipo", "¡Una! Cuatro menos tres… ¡una!", pause=0.6, do=[("qmark", 0), ("numeral", 1)])]
    ev += [E(None, None, pause=0.2, do=[("scene", "bye")]),
           E("tula", "¡Muy bien! ¡Ya sabes restar!", pause=0.3, do=[("confetti", 1)]),
           E("pipo", "¡Hasta la próxima, amiguito! ¡Adiós!", pause=1.3)]
    return ev

if __name__ == "__main__":
    ev = build(); print(len(ev), "eventos")
