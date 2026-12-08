# Pulso IA · Short: despidos atribuidos a la IA en EE. UU., noviembre 2026 (Challenger, Gray & Christmas, informe del 3 dic. 2026;
# vía CFO Dive, TheStreet, StockAnalysis, The National Desk). "at" = índice de frase.
CHAPTERS = ["SHORT"]

SCENES = [
 dict(at=0, type="number", value=20992, kicker="EE. UU. · NOVIEMBRE 2026", label="despidos en los que las empresas *culparon a la IA*", color="accent"),
 dict(at=1, type="bars", title="Despidos atribuidos a la *IA*", items=[("octubre", 1265, "blue", "1.265"), ("noviembre", 20992, "accent", "20.992")]),
 dict(at=2, type="number", value=16, prefix="×", kicker="EN UN SOLO MES", label="veces *más*", color="red"),
 dict(at=3, type="headline", icon="search", kicker="LA FUENTE", text="*Challenger*, Gray & Christmas", size=92, sub="cuenta cada mes los despidos anunciados en EE. UU."),
 dict(at=4, type="number", value=28, suffix=" %", kicker="DESPIDOS DE NOVIEMBRE", label="se atribuyeron a la *IA*", color="accent"),
 dict(at=5, type="compare", title="Despidos por IA · enero a noviembre", left=("2025", "54.694", "blue"), right=("2026", "142.393", "accent"), stagger=1.0),
 dict(at=5.6, type="number", value=160, prefix="+", suffix=" %", kicker="EN UN AÑO", label="más despidos *por IA*", color="red"),
 dict(at=6, type="headline", icon="warning", text="Ojo con la *letra chica*", size=110),
 dict(at=7, type="quote", text="Puede haber otras razones, pero si se *menciona*, lo contamos como *IA*.", author="Andy Challenger a CFO Dive (traducción)", size=66),
 dict(at=8, type="headline", icon="chart_down", kicker="CAUSA N.º 1 EN 2026", text="La *economía*", size=130, sub="todavía por delante de la IA"),
 dict(at=9, type="headline", icon="robot", text="¿Te quita el trabajo… o es la *excusa perfecta*?", size=96),
 dict(at=10, type="headline", text="Más en *Pulso IA*", size=120),
]

SHORTS = [
 dict(name="short_despidos_ia", title="¿La IA te quita el trabajo?", sents=list(range(11)),
      end_text="Suscríbete a *Pulso IA*", end_button="SUSCRÍBETE"),
]
