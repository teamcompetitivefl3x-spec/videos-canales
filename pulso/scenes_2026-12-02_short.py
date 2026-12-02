# Pulso IA · Short: GPT-6.2 Astra supera "Zero Energy", la prueba de ciberataque más difícil del AISI (informe del 1 dic. 2026). "at" = índice de frase.
CHAPTERS = ["SHORT"]

SCENES = [
 dict(at=0, type="number", value=5, suffix=" meses", kicker="REINO UNIDO · AISI", label="construyendo su prueba de hackeo *más difícil*", color="blue"),
 dict(at=1, type="compare", title="Y una *IA*…", left=("para superarla", "5 h 18 min", "accent"), right=("de uso del modelo", "≈ 50 US$", "teal"), stagger=1.2),
 dict(at=2, type="headline", icon="vault", kicker="ZERO ENERGY", text="La red de una *empresa ficticia*", size=96, sub="con investigación secreta · todo simulado"),
 dict(at=3, type="headline", icon="robot", kicker="LA MISIÓN", text="Robar la *llave* del administrador", size=96, sub="sola · sin ayuda humana · sin internet"),
 dict(at=4, type="number", value=12, suffix=" de 12", kicker="GPT-6.2 ASTRA · OPENAI", label="intentos *superados*", color="accent"),
 dict(at=5, type="compare", title="El modelo anterior", left=("GPT-5.6 Sol", "0 de 12", "red"), right=("GPT-6.2 Astra", "12 de 12", "accent"), stagger=0.9),
 dict(at=6, type="stats", title="OJO: CON VENTAJA", cards=[("Sin filtros", "de seguridad activados", "red"), ("Sin guardias", "nadie vigilaba la red", "red"), ("Un error", "de configuración le abrió paso", "accent")], stagger=1.6),
 dict(at=7, type="headline", icon="search", kicker="AISI · INFORME", text="Hizo *investigación de seguridad nueva*", size=92, sub="formuló hipótesis y diseñó experimentos"),
 dict(at=8, type="headline", icon="chat", text="¿Te *tranquiliza*… o te *preocupa*?", size=100),
 dict(at=9, type="headline", text="Más en *Pulso IA*", size=120),
]

SHORTS = [
 dict(name="short_ia_zero_energy", title="La IA que rompió la prueba más difícil", sents=list(range(10)),
      end_text="Suscríbete a *Pulso IA*", end_button="SUSCRÍBETE"),
]
