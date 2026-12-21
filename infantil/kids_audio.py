"""Música infantil original + efectos + mezcla final. Uso: python3 kids_audio.py"""
import json, subprocess, numpy as np, soundfile as sf
from scipy.signal import lfilter, butter, sosfilt, resample_poly
SR = 48000
TL = json.load(open("kids_timeline.json")); EV = TL["events"]; TOTAL = TL["duration"]
N = int((TOTAL + 0.5) * SR); t = np.arange(N) / SR
rng = np.random.default_rng(5)
def midi(n): return 440 * 2 ** ((n - 69) / 12)
def lp(x, fc): a = np.exp(-2 * np.pi * fc / SR); return lfilter([1 - a], [1, -a], x)

# ---------- música: C - G - Am - F a 112 BPM ----------
BPM = 112; beat = 60 / BPM; bar = 4 * beat
prog = [[60, 64, 67], [55, 59, 62], [57, 60, 64], [53, 57, 60]]
bass = [36, 43, 45, 41]
mel = [72, 74, 76, 79, 76, 74, 72, 67, 69, 72, 71, 67, 65, 67, 69, 72]  # motivo pegadizo
music = np.zeros(N)
import script as _SCR
NAV = getattr(_SCR, "MUSIC", None) == "navidad"   # cascabeles y melodía propia con campanitas
if NAV:
    prog = [[60, 64, 67], [57, 60, 64], [53, 57, 60], [55, 59, 62]]; bass = [36, 45, 41, 43]
    mel = [79, 76, 79, 84, 81, 76, 72, 76, 77, 81, 79, 77, 74, 79, 83, 79]
if getattr(_SCR, "MUSIC", None) == "banda":   # fondo del episodio de instrumentos
    prog = [[60, 64, 67], [53, 57, 60], [55, 59, 62], [60, 64, 67]]; bass = [36, 41, 43, 36]
    mel = [67, 72, 76, 72, 69, 72, 77, 76, 74, 71, 67, 74, 72, 76, 79, 72]
def add(x0, sig):
    i0 = int(x0 * SR)
    if i0 >= N: return
    sig = sig[: N - i0]; music[i0: i0 + len(sig)] += sig
def pluck(f, dur=0.5, amp=0.1, dec=0.18):
    tt = np.arange(int(dur * SR)) / SR
    return (np.sin(2 * np.pi * f * tt) + 0.35 * np.sin(4 * np.pi * f * tt) + 0.12 * np.sin(8 * np.pi * f * tt)) * np.exp(-tt / dec) * np.minimum(1, tt / 0.003) * amp
nbars = int(TOTAL / bar) + 2
for b in range(nbars):
    b0 = b * bar; ch = prog[b % 4]
    for q in range(4):
        add(b0 + q * beat, pluck(midi(bass[b % 4] + (12 if q % 2 else 0)), 0.45, 0.20, 0.22))
    for e in range(8):  # acordes en corcheas (marimba)
        if e % 2 == 1:
            for n in ch: add(b0 + e * beat / 2, pluck(midi(n + 12), 0.3, 0.035, 0.09))
    if b % 8 >= 4:  # melodía cada 4 compases
        for k in range(4):
            add(b0 + k * beat, pluck(midi(mel[(b * 4 + k) % 16]), 0.6, 0.075, 0.25))
    for q in (1, 3):  # palmas
        n_ = int(0.09 * SR); tt = np.arange(n_) / SR
        add(b0 + q * beat, sosfilt(butter(2, [900, 4000], "band", fs=SR, output="sos"), rng.normal(0, 1, n_)) * np.exp(-tt / 0.025) * 0.10)
    for e in range(8):  # maraca
        n_ = int(0.05 * SR); tt = np.arange(n_) / SR
        add(b0 + e * beat / 2, sosfilt(butter(2, 5000, "high", fs=SR, output="sos"), rng.normal(0, 1, n_)) * np.exp(-tt / 0.012) * (0.035 if e % 2 else 0.02))
if NAV:
    def jingle(amp):   # cascabel
        n_ = int(0.12 * SR); tt = np.arange(n_) / SR
        return sum(np.sin(2 * np.pi * f * tt + p) for f, p in ((4100, 0), (5230, 1), (6470, 2), (7350, 3))) * np.exp(-tt / 0.035) * amp
    def chime(f, amp):   # campanita
        tt = np.arange(int(1.1 * SR)) / SR
        return (np.sin(2 * np.pi * f * tt) + 0.5 * np.sin(2 * np.pi * 2.76 * f * tt) * np.exp(-tt / 0.12) + 0.25 * np.sin(2 * np.pi * 2 * f * tt)) * np.exp(-tt / 0.35) * amp * np.minimum(1, tt / 0.002)
    for b in range(nbars):
        for e in range(8): add(b * bar + e * beat / 2, jingle(0.022 if e % 2 == 0 else 0.012))
        if b % 8 >= 4:
            for k in range(4): add(b * bar + k * beat, chime(midi(mel[(b * 4 + k) % 16] + 12), 0.05))
fade = int(2 * SR); music[:fade] *= np.linspace(0, 1, fade); music[-fade:] *= np.linspace(1, 0, fade)
music = music / np.abs(music).max() * 0.8

# ---------- efectos ----------
sfx = np.zeros(N)
def at(x0, sig, g=1.0):
    i0 = int(x0 * SR)
    if 0 <= i0 < N: s = sig[: N - i0] * g; sfx[i0: i0 + len(s)] += s
def pop():
    n_ = int(0.12 * SR); tt = np.arange(n_) / SR; f = 500 + 900 * tt / 0.12
    return np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-tt / 0.04) * 0.5
def ding(f0=1318.5):
    n_ = int(0.9 * SR); tt = np.arange(n_) / SR
    return (np.sin(2 * np.pi * f0 * tt) + 0.5 * np.sin(2 * np.pi * f0 * 2.01 * tt)) * np.exp(-tt / 0.3) * 0.35
def tada():
    out = np.zeros(int(1.2 * SR))
    for k, n in enumerate((72, 76, 79, 84)):
        s = pluck(midi(n), 0.8, 0.4, 0.3); i = int(k * 0.09 * SR); out[i:i + len(s)] += s[: len(out) - i]
    return out
def whoosh():
    n_ = int(0.5 * SR); tt = np.arange(n_) / SR
    x = sosfilt(butter(2, [400, 3000], "band", fs=SR, output="sos"), rng.normal(0, 1, n_)) * np.sin(np.pi * tt / 0.5) ** 2
    return x / np.abs(x).max() * 0.25
def rumble():
    n_ = int(2.8 * SR); tt = np.arange(n_) / SR
    x = lp(rng.normal(0, 1, n_), 300) * np.minimum(1, tt / 0.2) * np.exp(-np.maximum(0, tt - 1.2) / 0.8)
    return x / np.abs(x).max() * 0.6
def hiss():   # siseo de serpiente (ruido filtrado con dos "sss")
    n_ = int(1.3 * SR); tt = np.arange(n_) / SR
    x = sosfilt(butter(4, [4500, 9000], "band", fs=SR, output="sos"), rng.normal(0, 1, n_))
    env = np.minimum(1, tt / 0.05) * (0.55 + 0.45 * np.sin(np.pi * np.clip(tt / 0.6, 0, 1))) * np.where(tt < 0.62, 1, 0) + \
          np.minimum(1, np.maximum(0, tt - 0.68) / 0.05) * np.where(tt > 0.68, np.exp(-np.maximum(0, tt - 0.9) / 0.25), 0)
    x = x * env; return x / np.abs(x).max() * 0.5

# ---------- sonidos de vehículos (episodio de transportes) ----------
def _tone(f, dur, amp, drive=2.5):
    tt = np.arange(int(dur * SR)) / SR
    return np.tanh(drive * np.sin(2 * np.pi * f * tt)) * amp, tt
def horn(fs=(415, 523), beeps=2, bl=0.16, gap=0.09, amp=0.22):
    out = np.zeros(int((beeps * (bl + gap)) * SR) + 100)
    for k in range(beeps):
        s = sum(_tone(f, bl, amp)[0] for f in fs); tt = np.arange(len(s)) / SR
        s *= np.minimum(1, tt / 0.01) * np.minimum(1, (bl - tt) / 0.03)
        i = int(k * (bl + gap) * SR); out[i:i + len(s)] += s
    return lp(out, 3500)
def siren(dur=1.9):
    tt = np.arange(int(dur * SR)) / SR
    f = np.where((tt // 0.45) % 2 == 0, 660.0, 880.0); f = lp(f, 25)
    s = np.tanh(2 * np.sin(2 * np.pi * np.cumsum(f) / SR)) * 0.16
    return lp(s * np.minimum(1, tt / 0.05) * np.minimum(1, (dur - tt) / 0.2), 4000)
def whistle(dur=1.2):
    tt = np.arange(int(dur * SR)) / SR; vib = 1 + 0.006 * np.sin(2 * np.pi * 5.5 * tt)
    s = sum(np.sin(2 * np.pi * f * np.cumsum(vib) / SR) for f in (587, 740, 880)) * 0.09
    s += sosfilt(butter(2, [600, 3000], "band", fs=SR, output="sos"), rng.normal(0, 1, len(tt))) * 0.02
    s *= np.minimum(1, tt / 0.06) * np.minimum(1, (dur - tt) / 0.25)
    ch = np.zeros(int(1.0 * SR))
    for k in range(6):
        n_ = int(0.09 * SR); e = np.arange(n_) / SR
        b_ = sosfilt(butter(2, [150, 900], "band", fs=SR, output="sos"), rng.normal(0, 1, n_)) * np.exp(-e / 0.035) * (0.35 if k % 2 == 0 else 0.22)
        i = int(k * 0.16 * SR); ch[i:i + n_] += b_[: len(ch) - i]
    return np.concatenate([s, ch])
def bell():
    out = np.zeros(int(0.9 * SR))
    for k in range(2):
        n_ = int(0.6 * SR); tt = np.arange(n_) / SR
        s = (np.sin(2 * np.pi * 2650 * tt) + 0.6 * np.sin(2 * np.pi * 3720 * tt) + 0.3 * np.sin(2 * np.pi * 5300 * tt)) * np.exp(-tt / 0.18) * 0.22
        i = int(k * 0.22 * SR); out[i:i + n_] += s[: len(out) - i]
    return out
def shiphorn(dur=1.5):
    tt = np.arange(int(dur * SR)) / SR
    s = sum(np.tanh(1.5 * np.sin(2 * np.pi * f * tt)) * a for f, a in ((98, 0.35), (147, 0.22), (196, 0.12)))
    return lp(s * np.minimum(1, tt / 0.15) * np.minimum(1, (dur - tt) / 0.35), 1200) * 0.9
def wind(dur=1.9):
    tt = np.arange(int(dur * SR)) / SR
    x = sosfilt(butter(2, [300, 1400], "band", fs=SR, output="sos"), rng.normal(0, 1, len(tt))) * np.sin(np.pi * tt / dur) ** 2
    return x / np.abs(x).max() * 0.3
def jet(dur=2.0):
    tt = np.arange(int(dur * SR)) / SR
    x = rng.normal(0, 1, len(tt)); lo = sosfilt(butter(2, 900, "low", fs=SR, output="sos"), x); hi = sosfilt(butter(2, [1500, 5000], "band", fs=SR, output="sos"), x)
    env = np.sin(np.pi * tt / dur) ** 1.5; m = np.clip(tt / dur, 0, 1)
    y = (lo * (0.6 + 0.4 * m) + hi * 0.5 * np.sin(np.pi * m)) * env
    return y / np.abs(y).max() * 0.38
def chopper(dur=1.9):
    tt = np.arange(int(dur * SR)) / SR
    x = sosfilt(butter(2, 450, "low", fs=SR, output="sos"), rng.normal(0, 1, len(tt)))
    am = (0.5 + 0.5 * np.sin(2 * np.pi * 12 * tt)) ** 4
    y = x * am * np.minimum(1, tt / 0.15) * np.minimum(1, (dur - tt) / 0.3)
    return y / np.abs(y).max() * 0.55
# ---------- sonidos del tiempo (episodio del clima) ----------
def rain(dur=3.2):
    tt = np.arange(int(dur * SR)) / SR
    x = sosfilt(butter(2, [1200, 7000], "band", fs=SR, output="sos"), rng.normal(0, 1, len(tt))) * 0.10
    for k in range(int(dur * 9)):   # gotitas: plic, ploc
        n_ = int(0.06 * SR); e = np.arange(n_) / SR; f0 = rng.uniform(900, 1900)
        s_ = np.sin(2 * np.pi * np.cumsum(f0 * (1 + 0.8 * e / 0.06)) / SR) * np.exp(-e / 0.012) * rng.uniform(0.12, 0.25)
        i = int(rng.uniform(0, dur - 0.1) * SR); x[i:i + n_] += s_
    env = np.minimum(1, tt / 0.4) * np.minimum(1, (dur - tt) / 0.8)
    return x * env * 0.9
def sparkle():
    out = np.zeros(int(1.6 * SR))
    for k, n in enumerate((88, 91, 95, 100, 96, 93)):
        s_ = pluck(midi(n), 0.7, 0.10, 0.22); i = int(k * 0.13 * SR); out[i:i + len(s_)] += s_[: len(out) - i]
    return out
def thunder():
    n_ = int(3.0 * SR); tt = np.arange(n_) / SR
    x = lp(rng.normal(0, 1, n_), 180) * (np.exp(-tt / 0.9) * np.minimum(1, tt / 0.03)) * (1 + 0.6 * np.sin(2 * np.pi * 3 * tt) ** 2)
    return x / np.abs(x).max() * 0.55
# ---------- sonidos del mar (episodio de animales del mar) ----------
def bubbles(dur=1.4, n=9):
    out = np.zeros(int(dur * SR))
    for k in range(n):
        n_ = int(0.07 * SR); e = np.arange(n_) / SR; f0 = rng.uniform(350, 900)
        s_ = np.sin(2 * np.pi * np.cumsum(f0 * (1 + 2.2 * e / 0.07)) / SR) * np.exp(-e / 0.02) * rng.uniform(0.18, 0.32)
        i = int(rng.uniform(0, dur - 0.1) * SR); out[i:i + n_] += s_
    return out
def dolphin():
    out = np.zeros(int(1.8 * SR))
    for k, (f0, f1) in enumerate(((2400, 3400), (2600, 3800), (2300, 3600))):
        n_ = int(0.22 * SR); e = np.arange(n_) / SR; f = f0 + (f1 - f0) * np.sin(np.pi * e / 0.22)
        s_ = np.sin(2 * np.pi * np.cumsum(f) / SR) * np.sin(np.pi * e / 0.22) * 0.16
        i = int(k * 0.32 * SR); out[i:i + n_] += s_
    for k in range(12):   # clics
        n_ = int(0.006 * SR); i = int((1.05 + k * 0.045) * SR)
        out[i:i + n_] += rng.normal(0, 1, n_) * 0.25
    return sosfilt(butter(2, 900, "high", fs=SR, output="sos"), out)
def clacks(n=3):
    out = np.zeros(int(1.1 * SR))
    for k in range(n):
        n_ = int(0.03 * SR); e = np.arange(n_) / SR
        s_ = sosfilt(butter(2, [1800, 5000], "band", fs=SR, output="sos"), rng.normal(0, 1, n_)) * np.exp(-e / 0.006) * 0.9
        i = int(k * 0.28 * SR); out[i:i + n_] += s_
    return out
def spout():
    n_ = int(1.6 * SR); tt = np.arange(n_) / SR
    x = sosfilt(butter(2, [500, 4000], "band", fs=SR, output="sos"), rng.normal(0, 1, n_)) * np.minimum(1, tt / 0.05) * np.exp(-tt / 0.6)
    return x / np.abs(x).max() * 0.35 + bubbles(1.6, 5)[:n_] * 0.6
def boing():
    n_ = int(0.35 * SR); tt = np.arange(n_) / SR; f = 220 + 380 * tt / 0.35
    return np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-tt / 0.12) * 0.35
SEASFX = {"delfin": dolphin(), "ballena": spout(), "cangrejo": clacks(), "pulpo": np.concatenate([whoosh(), bubbles(1.0, 6)]),
          "caballito": np.concatenate([boing(), boing(), boing()]), "medusa": bubbles(), "pez": bubbles(), "estrellamar": bubbles()}
WXSFX = {"lluvia": rain(), "tormenta": thunder(), "viento": wind(2.6), "nieve": sparkle()}
VSFX = {"auto": horn(), "autobus": horn((233, 294), 2, 0.28, 0.12, 0.26), "bomberos": siren(), "tren": whistle(), "bici": bell(),
        "buque": shiphorn(), "barco": wind(), "avion": jet(), "helicoptero": chopper()}
# ---------- sonidos de Navidad ----------
def bigbell(n=3):   # din, don, din
    out = np.zeros(int((0.55 * n + 1.2) * SR))
    for k in range(n):
        f0 = (784, 622)[k % 2]; tt = np.arange(int(1.6 * SR)) / SR
        s_ = sum(a * np.sin(2 * np.pi * f0 * m * tt) * np.exp(-tt / dc) for m, a, dc in ((1, 1, 0.6), (2.0, 0.6, 0.4), (2.76, 0.4, 0.25), (5.4, 0.2, 0.1))) * 0.2 * np.minimum(1, tt / 0.002)
        i = int(k * 0.55 * SR); out[i:i + len(s_)] += s_[: len(out) - i]
    return out
def drum():
    out = np.zeros(int(1.5 * SR))
    for k, (x0, f0) in enumerate(((0, 130), (0.3, 130), (0.6, 175), (0.75, 175), (0.9, 130))):
        n_ = int(0.35 * SR); e = np.arange(n_) / SR
        s_ = np.sin(2 * np.pi * np.cumsum(f0 * (1 + 0.6 * np.exp(-e / 0.03))) / SR) * np.exp(-e / 0.1) * 0.55; i = int(x0 * SR); out[i:i + n_] += s_
    return out
GIFTSFX = {"pelota": np.concatenate([boing(), boing(), boing()]), "tambor": drum(), "tren": whistle(), "auto": horn()}
def munch():   # tres mordiditas crocantes (escena "eat")
    out = np.zeros(int(1.5 * SR))
    for k in range(3):
        for j, g_ in ((0.0, 1.0), (0.07, 0.6), (0.12, 0.4)):
            n_ = int(0.07 * SR); e = np.arange(n_) / SR
            s_ = sosfilt(butter(2, [700, 4200], "band", fs=SR, output="sos"), rng.normal(0, 1, n_) * (rng.random(n_) > 0.6)) * np.exp(-e / 0.018)
            i = int((k * 0.45 + j) * SR); out[i:i + n_] += s_ / np.abs(s_).max() * 0.42 * g_
    return out
MUNCH = munch()
def bzz(dur=1.6):   # zumbido de abeja
    tt = np.arange(int(dur * SR)) / SR; f = 215 + 22 * np.sin(2 * np.pi * 2.7 * tt) + 9 * np.sin(2 * np.pi * 11 * tt)
    ph = np.cumsum(f) / SR; s = (ph % 1) * 2 - 1
    s = lp(lp(s, 2200), 2200) * (0.75 + 0.25 * np.sin(2 * np.pi * 5.5 * tt))
    env = np.minimum(1, np.minimum(tt / 0.12, (dur - tt) / 0.3)); return s / (np.abs(s).max() + 1e-9) * 0.30 * env
def crick(n=3):   # cri-cri del grillo
    out = np.zeros(int((n * 0.42 + 0.3) * SR)); L_ = int(0.024 * SR); tt = np.arange(L_) / SR
    pulse = np.sin(2 * np.pi * 4300 * tt) * np.sin(np.pi * tt / 0.024) ** 2
    for g in range(n):
        for q in range(4):
            i = int((g * 0.42 + q * 0.04) * SR); out[i:i + L_] += pulse * 0.22
    return out
BUGSFX = {"abeja": bzz(), "grillo": crick(), "mariposa": sparkle(), "luciernaga": sparkle(), "lombriz": boing(), "hormiga": clacks(4), "mariquita": boing(), "caracol": sparkle()}
P, D, T, W, R, HS = pop(), ding(), tada(), whoosh(), rumble(), hiss()
VSFX["cohete"] = R
cur = None
for e in EV:
    for a in e["do"]:
        k = a[0]; s0 = e["start"]
        if k == "scene": cur = a
        if cur is not None and cur[1] == "sea" and k == "sa" and cur[2] in SEASFX:
            at(s0 + 0.05, SEASFX[cur[2]]); continue
        if cur is not None and k == "scene" and a[1] == "sea": at(s0 + 0.2, bubbles(1.0, 6), 0.6)
        if cur is not None and cur[1] == "bug" and k == "sa" and cur[2] in BUGSFX:
            at(s0 + 0.05, BUGSFX[cur[2]]); continue
        if k == "bzz": at(s0 + 0.05, BUGSFX["abeja"]); continue
        if k == "cri": at(s0 + 0.05, BUGSFX["grillo"]); continue
        if cur is not None and cur[1] == "gift" and k == "sa" and cur[3] in GIFTSFX:
            at(s0 + 0.05, GIFTSFX[cur[3]]); continue
        if cur is not None and cur[1] == "eat" and k == "reveal": at(s0 + 0.72, MUNCH)
        if k == "dindon": at((e["end"] if e["text"] else s0) + 0.1, bigbell(a[1])); continue
        if k == "chispas": at(s0 + 0.1, sparkle(), 1.2); continue
        if cur is not None and cur[1] == "wx" and k == "sa" and cur[2] in WXSFX:
            at(s0 + 0.05, WXSFX[cur[2]]); continue
        vs = cur[2] if (cur is not None and cur[1] in ("veh", "animal") and len(cur) > 2 and cur[2] in VSFX) else None
        if vs and ((cur[1] == "veh" and k == "sa") or (cur[1] == "animal" and k == "qmark" and a[1] == 1)):
            at(s0 + 0.1, VSFX[vs]); continue
        if k == "scene": at(s0 - 0.15, W)
        elif k in ("pop", "rpop", "cd", "side"):
            if not (cur is not None and cur[1] == "orch"): at(s0, P)
        elif k in ("numeral", "fill", "sc", "reveal"): at(s0, D)
        elif k in ("confetti",): at(s0, T)
        elif k == "launch": at(s0, R)
        elif k == "trace": at(s0, W, 0.7)
        elif k in ("popall", "sa", "sb"): at(s0, P, 0.8)
        elif k == "hiss": at(e["end"] + 0.15, HS)
    if any(a[0] == "scene" and a[1] in ("title", "end", "hello") for a in e["do"]): at(e["start"] + 0.3, T, 0.8)

# ---------- instrumentos musicales (episodio de música; frases en instr.py) ----------
import instr as INS
_seen = {}
def _note(kind, m, dur_, vel):
    key = (kind, m, round(dur_, 2))
    if key in _seen: return _seen[key] * vel
    rg = np.random.default_rng(m * 7 + len(kind))
    f = midi(m) if m else 0
    if kind == "tambor":
        e = np.arange(int(0.45 * SR)) / SR
        s_ = np.sin(2 * np.pi * np.cumsum(120 * (1 + 0.9 * np.exp(-e / 0.025))) / SR) * np.exp(-e / 0.13) + lp(rg.normal(0, 1, len(e)), 2500) * np.exp(-e / 0.03) * 0.5
        s_ += 0.4 * np.sin(2 * np.pi * np.cumsum(240 * (1 + 0.5 * np.exp(-e / 0.02))) / SR) * np.exp(-e / 0.07); g = 0.62
    elif kind == "maracas":
        e = np.arange(int(0.16 * SR)) / SR
        s_ = sosfilt(butter(2, [3500, 11000], "band", fs=SR, output="sos"), rg.normal(0, 1, len(e))) * np.minimum(1, e / 0.018) * np.exp(-np.maximum(0, e - 0.02) / 0.03); g = 0.62
    elif kind == "guitarra":   # cuerda pulsada (Karplus-Strong)
        n_ = int(max(1.6, dur_ + 0.8) * SR); P_ = max(2, int(round(SR / f - 0.5))); x = np.zeros(n_); x[:P_] = lp(rg.uniform(-1, 1, P_), 4200)
        den = np.zeros(P_ + 2); den[0] = 1; den[P_] = den[P_ + 1] = -0.4985; s_ = lfilter([1], den, x); e = np.arange(n_) / SR
        s_ *= np.minimum(1, (n_ / SR - e) / 0.4); g = 0.24
    elif kind == "piano":
        e = np.arange(int(1.6 * SR)) / SR
        s_ = sum(a * np.sin(2 * np.pi * f * k * (1 + 0.0004 * k * k) * e) * np.exp(-e * (1.6 + 0.9 * k)) for k, a in ((1, 1), (2, .55), (3, .28), (4, .16), (5, .09), (6, .05)))
        s_ *= np.minimum(1, e / 0.003) * np.minimum(1, (1.6 - e) / 0.2); g = 0.27
    elif kind == "trompeta":
        D_ = max(0.16, dur_); e = np.arange(int((D_ + 0.06) * SR)) / SR; env = np.minimum(1, e / 0.035) * np.minimum(1, np.maximum(0, D_ + 0.06 - e) / 0.06) * (0.85 + 0.15 * np.exp(-e / 0.08))
        ph_ = 2 * np.pi * f * np.cumsum(1 + 0.004 * np.sin(2 * np.pi * 5.4 * e) * np.minimum(1, e / 0.3)) / SR
        s_ = sum((env ** (1 + 0.22 * k)) * a * np.sin(k * ph_) for k, a in ((1, .6), (2, .9), (3, 1), (4, .75), (5, .5), (6, .33), (7, .2), (8, .12)) if f * k < 9000); g = 0.30
    elif kind == "flauta":
        D_ = max(0.2, dur_); e = np.arange(int((D_ + 0.1) * SR)) / SR; env = np.minimum(1, e / 0.06) * np.minimum(1, np.maximum(0, D_ + 0.1 - e) / 0.1)
        ph_ = 2 * np.pi * f * np.cumsum(1 + 0.005 * np.sin(2 * np.pi * 5 * e) * np.minimum(1, e / 0.25)) / SR
        s_ = (np.sin(ph_) + 0.18 * np.sin(2 * ph_) + 0.07 * np.sin(3 * ph_)) * env + sosfilt(butter(2, [f * 0.8, min(f * 2.5, 12000)], "band", fs=SR, output="sos"), rg.normal(0, 1, len(e))) * env * 0.05; g = 0.21
    elif kind == "xilofono":
        e = np.arange(int(1.0 * SR)) / SR
        s_ = (np.sin(2 * np.pi * f * e) * np.exp(-e / 0.28) + 0.35 * np.sin(2 * np.pi * 3.93 * f * e) * np.exp(-e / 0.05) + 0.12 * rg.normal(0, 1, len(e)) * np.exp(-e / 0.004)) * np.minimum(1, e / 0.001); g = 0.36
    else:   # triángulo
        e = np.arange(int(2.2 * SR)) / SR
        s_ = sum(a * np.sin(2 * np.pi * q * e + k) * np.exp(-e / dc) for k, (q, a, dc) in enumerate(((2100, .5, .9), (3380, .8, .8), (4870, .7, .6), (6540, .5, .4), (8230, .3, .25)))) * np.minimum(1, e / 0.001); g = 0.36
    _seen[key] = s_ / np.abs(s_).max() * g
    return _seen[key] * vel
def clap_s():
    e = np.arange(int(0.14 * SR)) / SR
    x = sosfilt(butter(2, [900, 3800], "band", fs=SR, output="sos"), np.random.default_rng(3).normal(0, 1, len(e))) * np.exp(-e / 0.03); return x / np.abs(x).max() * 0.42
QUIET = []   # tramos en los que calla la música de fondo para escuchar al instrumento
ospans = []; cur_ = None
for i_, e_ in enumerate(EV):
    for a in e_["do"]:
        s0 = e_["start"]
        if a[0] == "scene":
            if cur_ is not None and cur_["k"] == "orch": cur_["end"] = s0
            cur_ = dict(k=a[1], a=a, rp=[], end=TOTAL)
            if a[1] == "orch": ospans.append(cur_)
        elif a[0] == "play":
            g_ = a[3] if len(a) > 3 else 1.0
            for x, m, dd, v in INS.phrase(a[1], a[2]): at(s0 + x, _note(a[1], m, dd, v), g_)
            QUIET.append((s0 - 0.1, s0 + INS.dur(a[1], a[2]) - 0.1))
        elif a[0] == "beat":
            for x in cur_["a"][3]: at(s0 + x, _note("tambor", 0, 0.3, 1.0))
            QUIET.append((s0 - 0.2, s0 + max(cur_["a"][3]) + 0.5))
        elif a[0] == "turn":
            for x in cur_["a"][3]: at(s0 + x, clap_s())
            QUIET.append((s0 - 0.2, s0 + max(cur_["a"][3]) + 0.5))
        elif a[0] == "rpop" and cur_ is not None and cur_["k"] == "orch": cur_["rp"].append((a[1], s0))
for o in ospans:
    t0_ = min(x for _, x in o["rp"]); buf = np.zeros(N); GN = {"tambor": .75, "maracas": .35, "guitarra": .6, "piano": .65, "trompeta": .6, "flauta": .6, "xilofono": .5, "triangulom": .45}
    for k_, x_in in o["rp"]:
        kd = o["a"][2][k_ - 1]
        for x, m, dd, v in INS.orch_notes(kd, t0_, x_in, o["end"]):
            s_ = _note(kd, m, dd, v) * GN[kd]; i0 = int(x * SR); s_ = s_[: max(0, N - i0)]; buf[i0:i0 + len(s_)] += s_
    gn = np.ones(N)   # la orquesta baja un poco cuando hablan
    for e_ in EV:
        if e_["text"]: gn[int(max(0, e_["start"] - 0.1) * SR): int((e_["end"] + 0.1) * SR)] = 0.38
    sfx += buf * lp(gn, 6); QUIET.append((o["rp"][0][1] - 0.4, o["end"] + 0.1))
if QUIET:
    gm = np.ones(N)
    for x0, x1 in QUIET: gm[int(max(0, x0) * SR): int(x1 * SR)] = 0.0
    music *= np.clip(lp(lp(gm, 2.5), 2.5), 0, 1)

sf.write("kids_music.wav", np.stack([music, music], 1).astype(np.float32), SR)
sf.write("kids_sfx.wav", np.stack([sfx, sfx], 1).astype(np.float32), SR)
fc = ("[0:a]aresample=48000,aformat=channel_layouts=stereo,asplit=2[v1][v2];"
      "[1:a]volume=0.34[m];[m][v1]sidechaincompress=threshold=0.03:ratio=5:attack=40:release=600[md];"
      "[v2][md][2:a]amix=inputs=3:normalize=0:duration=longest,loudnorm=I=-14:TP=-2:LRA=11[a]")
subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", "kids_voz.wav", "-i", "kids_music.wav", "-i", "kids_sfx.wav",
                "-filter_complex", fc, "-map", "[a]", "-t", f"{TOTAL:.3f}", "-ar", "48000", "-c:a", "aac", "-b:a", "192k", "kids_mix.m4a"], check=True)
print("ok", TOTAL)
