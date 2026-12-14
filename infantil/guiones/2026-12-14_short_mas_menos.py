# SHORT: "¿Dónde hay MÁS?" — más, menos e igual con Tula y Pipo (2026-12-14)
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
TITLE = ("¿MÁS O", "MENOS?")

def E(who=None, text=None, pause=0.35, do=None):
    return dict(who=who, text=text, pause=pause, do=do or [])

def build():
    ev = [E(None, None, pause=0.3, do=[("scene", "card", "¡MÁS O MENOS!", "orange", ["manzana", "estrella", "pez"])]),
          E("tula", "¡Hola! Hoy jugamos a mirar bien."),
          E("pipo", "¿Dónde hay más? ¿Dónde hay menos?", pause=0.3)]
    # ronda 1: MÁS (manzanas 2 vs 5)
    ev += [E(None, None, pause=0.4, do=[("scene", "more", "manzana", 2, "manzana", 5, "mas", "¿DÓNDE HAY MÁS?", "¡AQUÍ HAY MÁS!", "red")]),
           E("tula", "¿Dónde hay más manzanas?", pause=2.3, do=[("qmark", 1)]),
           E("pipo", "¡Aquí! ¡Hay cinco!", pause=0.4, do=[("qmark", 0), ("reveal", 1)]),
           E("tula", "Cinco es más que dos.", pause=0.6, do=[("sa", 1)])]
    # ronda 2: MENOS (estrellas 1 vs 4)
    ev += [E(None, None, pause=0.4, do=[("scene", "more", "estrella", 1, "estrella", 4, "menos", "¿DÓNDE HAY MENOS?", "¡AQUÍ HAY MENOS!", "multi")]),
           E("pipo", "Ahora, ¿dónde hay menos estrellas?", pause=2.3, do=[("qmark", 1)]),
           E("tula", "¡Aquí! Hay una sola.", pause=0.4, do=[("qmark", 0), ("reveal", 1)]),
           E("pipo", "Uno es menos que cuatro.", pause=0.6, do=[("sa", 1)])]
    # ronda 3: MÁS, más difícil (globos 4 vs 3)
    ev += [E(None, None, pause=0.4, do=[("scene", "more", "globo", 4, "globo", 3, "mas", "¿DÓNDE HAY MÁS?", "¡AQUÍ HAY MÁS!", "multi")]),
           E("tula", "Mira bien… ¿dónde hay más globos?", pause=2.3, do=[("qmark", 1)]),
           E("pipo", "Contemos: uno, dos, tres, cuatro.", pause=0.3, do=[("qmark", 0), ("sa", 1)]),
           E("tula", "¡Aquí hay más! Cuatro es más que tres.", pause=0.6, do=[("reveal", 1)])]
    # ronda 4: IGUAL (peces 3 y 3)
    ev += [E(None, None, pause=0.4, do=[("scene", "more", "pez", 3, "pez", 3, "igual", "¿DÓNDE HAY MÁS?", "¡IGUAL!", None)]),
           E("tula", "¿Y aquí? ¿Dónde hay más peces?", pause=2.3, do=[("qmark", 1)]),
           E("pipo", "¡Tres y tres! ¡Hay igual!", pause=0.5, do=[("qmark", 0), ("sa", 1), ("reveal", 1), ("confetti", 1)])]
    ev += [E(None, None, pause=0.2, do=[("scene", "bye")]),
           E("tula", "¡Muy bien! ¡Sabes mirar muy bien!", pause=0.3, do=[("confetti", 1)]),
           E("pipo", "¡Hasta la próxima, amiguito! ¡Adiós!", pause=1.3)]
    return ev

if __name__ == "__main__":
    ev = build(); print(len(ev), "eventos")
