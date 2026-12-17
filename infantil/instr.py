"""Instrumentos musicales (episodio de música): frases, ritmos y orquesta. Lo usan kids_audio.py (sonido) y kids_render.py (animación)
para que cada golpe o nota se vea justo cuando suena. Una nota = (inicio_s, altura_midi, duración_s, fuerza)."""
BPM = 112; BEAT = 60 / BPM; BAR = 4 * BEAT
SCALE = [72, 74, 76, 77, 79, 81, 83, 84]   # do re mi fa sol la si do (barras del xilófono y teclas del piano)
KINDS = ("tambor", "maracas", "guitarra", "piano", "trompeta", "flauta", "xilofono", "triangulom")
def _seq(notes, q=0.3, vel=1.0):   # notes = [(midi|None, n_de_q)...]
    out = []; t = 0.0
    for m, n in notes:
        if m is not None: out.append((round(t, 3), m, n * q, vel))
        t += n * q
    return out
def _hits(ts, vel=1.0): return [(t, 0, 0.3, vel) for t in ts]
def _strum(t, ch, dur, vel=1.0, gap=0.028): return [(round(t + k * gap, 3), m, dur, vel) for k, m in enumerate(ch)]
CH = {"C": [48, 52, 55, 60, 64], "Am": [45, 52, 57, 60, 64], "F": [53, 57, 60, 65], "G": [43, 47, 50, 55, 59, 67]}
PH = {
    "tambor": {"a": _hits([0, 0.45, 0.9, 1.125, 1.35, 1.8]), "b": _hits([0, 0.25, 0.5, 1.0, 1.25, 1.5, 2.0]), "tres": _hits([0, 0.5, 1.0]), "c": _hits([0, 0.5, 1.0, 1.5])},
    "maracas": {"a": _hits([0, 0.22, 0.44, 0.88, 1.1, 1.32, 1.76]), "b": _hits([0.2 * k for k in range(11)])},
    "guitarra": {"a": _strum(0, CH["C"], 1.0) + _strum(0.75, CH["F"], 1.0) + _strum(1.5, CH["C"], 1.4),
                 "b": _seq([(60, 1), (64, 1), (67, 1), (72, 1), (67, 1), (64, 1), (65, 1), (69, 1), (72, 2)], 0.26) + _strum(2.65, CH["C"], 1.4),
                 "una": [(0, 60, 1.5, 1.0)]},
    "piano": {"a": _seq([(72, 1), (76, 1), (79, 1), (76, 1), (77, 1), (74, 1), (72, 2)], 0.3),
              "b": _seq([(72, 1), (74, 1), (76, 1), (77, 1), (79, 1), (81, 1), (83, 1), (84, 3)], 0.24), "c": _seq([(79, 1), (77, 1), (76, 1), (74, 1), (72, 2), (79, 1), (84, 2)], 0.27)},
    "trompeta": {"a": _seq([(67, 1), (67, 1), (72, 2), (76, 1), (72, 1), (79, 3)], 0.24), "b": _seq([(72, 2), (76, 1), (79, 1), (76, 2), (72, 1), (74, 1), (72, 3)], 0.24)},
    "flauta": {"a": _seq([(79, 2), (81, 1), (79, 1), (76, 2), (74, 1), (76, 1), (79, 3)], 0.27), "b": _seq([(84, 1), (83, 1), (81, 1), (79, 2), (76, 1), (77, 1), (79, 3)], 0.27)},
    "xilofono": {"a": _seq([(72, 1), (79, 1), (76, 1), (84, 1), (79, 1), (81, 1), (79, 2)], 0.22), "sube": _seq([(m, 1) for m in SCALE], 0.26),
                 "baja": _seq([(m, 1) for m in SCALE[::-1]], 0.26), **{f"n{i + 1}": [(0.0, m, 1.0, 1.0)] for i, m in enumerate(SCALE)}},
    "triangulom": {"a": _hits([0, 0.8, 1.6]), "una": _hits([0])},
}
TAIL = {"tambor": 0.35, "maracas": 0.25, "guitarra": 1.0, "piano": 0.7, "trompeta": 0.3, "flauta": 0.3, "xilofono": 0.6, "triangulom": 1.3}
def phrase(kind, key): return PH[kind][key]
def dur(kind, key):   # segundos que necesita la frase (para la pausa del guion)
    n = PH[kind][key]; return round(max(t + (d if kind in ("trompeta", "flauta") else 0.25) for t, _, d, _ in n) + TAIL[kind], 2)

# ---------- orquesta: 4 compases originales en do mayor que se repiten ----------
_B = BEAT
def _loop():
    mel = [(0, 76, .5), (.5, 79, .5), (1, 76, 1), (2, 72, 1), (3, 74, 1), (4, 76, 1), (5, 81, .5), (5.5, 79, .5), (6, 76, 2),
           (8, 77, .5), (8.5, 81, .5), (9, 77, 1), (10, 74, 1), (11, 76, 1), (12, 74, 1), (13, 79, 1), (14, 74, 1.5)]
    chords = ["C", "Am", "F", "G"]; roots = [48, 45, 53, 55]; L = {}
    L["tambor"] = [(b * 4 + x, 0, .3, v) for b in range(4) for x, v in ((0, 1), (1, .6), (2, 1), (2.5, .55), (3, .7))]
    L["maracas"] = [(x / 2, 0, .2, 1 if x % 2 else .6) for x in range(32)]
    L["guitarra"] = [(b * 4 + x + k * .05, m, .9, .8) for b, c in enumerate(chords) for x in (1, 3) for k, m in enumerate(CH[c])]
    L["piano"] = [(b * 4 + x * .5, roots[b] + 12 + iv, .6, .8) for b in range(4) for x, iv in enumerate((0, 7, 12, 7, 16 if b != 1 else 15, 7, 12, 7))]
    L["trompeta"] = [(x, m - 12, d * .92, .9) for x, m, d in mel]
    L["flauta"] = [(0, 84, 2, .8), (2, 79, 2, .8), (4, 81, 2, .8), (6, 84, 2, .8), (8, 81, 2, .8), (10, 84, 2, .8), (12, 83, 2, .8), (14, 79, 1.8, .8)]
    L["xilofono"] = [(b * 4 + x * .5, m, .5, .8) for b, ar in enumerate(((72, 76, 79, 84), (72, 76, 81, 84), (72, 77, 81, 84), (74, 79, 83, 79))) for x, m in enumerate(ar + ar[::-1]) if x != 3]
    L["triangulom"] = [(b * 4, 0, 1, .9) for b in range(4)]
    return L
LOOP = _loop()
def orch_notes(kind, t_start, t_in, t_end):
    """Notas absolutas de un instrumento: la orquesta arranca en t_start, él entra en el primer compás desde t_in y todos cierran juntos."""
    import math
    nb = max(1, int((t_end - 1.6 - t_start) / BAR)); fin = t_start + nb * BAR
    b0 = max(0, math.ceil((t_in - t_start - 0.12) / BAR)); out = []
    for b in range(b0, nb):
        for x, m, d, v in LOOP[kind]:
            if int(x // 4) == b % 4: out.append((t_start + b * BAR + (x % 4) * _B, m, d * _B, v))
    last = {"guitarra": [(k * .03, m) for k, m in enumerate(CH["C"])], "piano": [(0, 60), (0, 64), (0, 67), (0, 72)], "trompeta": [(0, 72)], "flauta": [(0, 84)], "xilofono": [(0, 84)]}.get(kind, [(0, 0)])
    if b0 < nb: out += [(fin + x, m, 0.9, 1.0) for x, m in last]
    return out
