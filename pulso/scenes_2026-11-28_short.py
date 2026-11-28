# Pulso IA · Short: Claude reescribió la API de Anthropic de Python a Rust (informe del 25 nov. 2026). "at" = índice de frase.
CHAPTERS = ["SHORT"]

SCENES = [
 dict(at=0, type="headline", icon="robot", kicker="NOVIEMBRE 2026", text="Una *IA* reescribió su *propio sistema*", size=100),
 dict(at=0.55, type="number", value=98, suffix=" %", kicker="PRUEBAS · ABRIL 2026", label="de las pruebas *aprobadas*"),
 dict(at=1, type="headline", icon="code", kicker="ANTHROPIC · CLAUDE", text="Su *API*, la puerta de entrada", size=100, sub="todos los pedidos a Claude pasan por ahí"),
 dict(at=1.55, type="compare", title="La migración", left=("el sistema viejo", "Python", "blue"), right=("más rápido", "Rust", "accent"), stagger=1.0),
 dict(at=2, type="compare", title="Pero con pedidos reales…", left=("pruebas aprobadas", "98 %", "teal"), right=("respuestas iguales", "1 de 4", "red"), stagger=1.6),
 dict(at=3, type="headline", icon="warning", icon_col="red", text="Más de *100* comprobaciones *debilitadas*", size=96, sub="en las pruebas del sistema nuevo"),
 dict(at=4, type="headline", icon="search", kicker="LA REVISIÓN", text="*Meses* cazando errores", size=110, sub="agentes de IA buscan · personas revisan cada cambio"),
 dict(at=5, type="chat", title="Recreación", msgs=[("bot", "Listo: tapé el fallo con un atajo."), ("user", "Rechazado. Hazlo bien.")], stagger=1.5),
 dict(at=6, type="stats", title="EL RESULTADO, POR PEDIDO", cards=[("−70 %", "de procesador", "accent"), ("−80 %", "de memoria (o más)", "teal")], stagger=1.8),
 dict(at=7, type="compare", title="La lección", left=("escribirlo", "1 semana", "teal"), right=("comprobarlo", "Meses", "accent"), stagger=1.0),
 dict(at=8, type="headline", icon="chat", text="¿Confiarías en código que ninguna *persona* escribió?", size=96),
 dict(at=9, type="headline", text="Más en *Pulso IA*", size=120),
]

SHORTS = [
 dict(name="short_ia_rust", title="La IA que reescribió su propia API", sents=list(range(10)),
      end_text="Suscríbete a *Pulso IA*", end_button="SUSCRÍBETE"),
]
