# Pulso IA · Short: Microsoft ofrece salida voluntaria a ~60.000 empleados (Fortune 26 oct. 2026; Tom's Hardware; CNBC). "at" = índice de frase.
CHAPTERS = ["SHORT"]

SCENES = [
 dict(at=0, type="number", value=60000, kicker="MICROSOFT · SALIDA VOLUNTARIA", label="empleados recibieron la *oferta*", color="accent"),
 dict(at=0.6, type="headline", icon="human", kicker="POR SU PROPIA VOLUNTAD", text="¿Te quieres *ir*?", size=120, sub="no es un despido: es una oferta"),
 dict(at=1, type="compare", title="De su plantilla mundial", left=("empleados en total", "223.000", "blue"), right=("con la oferta", "≈ 27 %", "accent"), stagger=1.0),
 dict(at=2, type="stats", title="DÓNDE", cards=[("EE. UU. · Canadá", "equipos seleccionados", "accent"), ("India · Reino Unido", "también incluidos", "teal")], stagger=1.4),
 dict(at=2.6, type="headline", icon="clock", kicker="EL PLAZO", text="Vence en la *1.ª semana* de diciembre", size=96),
 dict(at=3, type="number", value=31, suffix=" dic.", kicker="SU ÚLTIMO DÍA", label="quien acepta se va a *fin de año*", color="teal"),
 dict(at=4, type="stats", title="EN EE. UU., COMO MÍNIMO", cards=[("8 semanas", "de sueldo", "accent"), ("Salud", "sigue cubierta", "teal"), ("Acciones", "las sigue recibiendo", "blue")], stagger=1.5),
 dict(at=5, type="headline", icon="search", text="¿Y por qué *ahora*?", size=130),
 dict(at=6, type="headline", icon="bolt", kicker="CENTROS DE DATOS PARA IA", text="Microsoft gasta *fortunas*", size=110),
 dict(at=6.55, type="number", value=41000, prefix="US$ ", suffix=" M", kicker="INVERSIÓN · TRIMESTRE A JUNIO", label="en *un solo trimestre*", color="accent"),
 dict(at=7, type="headline", icon="check", kicker="LA VERSIÓN DE MICROSOFT", text="No es señal de que necesite *menos gente*", size=92, sub="según dijo a GeekWire"),
 dict(at=8, type="number", value=30, prefix="+", suffix=" %", kicker="PLAN PARECIDO · ABRIL 2026", label="de los que podían *aceptaron*", color="red"),
 dict(at=9, type="headline", icon="chat", text="¿Tú *aceptarías*?", size=130),
 dict(at=10, type="headline", text="Más en *Pulso IA*", size=100),
]

SHORTS = [
 dict(name="short_microsoft_salida", title="Microsoft le ofreció irse a 60.000 empleados", sents=list(range(11)),
      end_text="Suscríbete a *Pulso IA*", end_button="SUSCRÍBETE"),
]
