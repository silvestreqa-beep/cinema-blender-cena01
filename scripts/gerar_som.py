# -*- coding: utf-8 -*-
"""Som da cena01 (30 s, estereo, 48 kHz) sintetizado do zero com NumPy.
Segue o mapa de som em banco-referencias/som/impacto-e-ambiente.md:
0-4 mar calmo | 4-10 sub grave crescente | 10-13,5 whoosh/cortina d'agua |
18 impacto seco + 0.3 s de silencio | 21-26 batimentos | 26-30 respiracao + ping.
Saida: saida/cena01-som.wav
"""
import wave
import numpy as np
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SR = 48000
DUR = 30.0
N = int(SR * DUR)
t = np.arange(N) / SR
rng = np.random.default_rng(42)


def ruido(n=N, seed=None):
    r = np.random.default_rng(seed) if seed is not None else rng
    return r.standard_normal(n)


def banda(x, f_lo, f_hi):
    """Filtro passa-banda por FFT (gaussiano)."""
    X = np.fft.rfft(x)
    f = np.fft.rfftfreq(len(x), 1 / SR)
    centro = (f_lo * f_hi) ** 0.5
    largura = max((f_hi - f_lo) / 2.0, 1.0)
    H = np.exp(-0.5 * ((f - centro) / largura) ** 2)
    H[f < 15] = 0
    return np.fft.irfft(X * H, n=len(x))


def marrom(x):
    X = np.fft.rfft(x)
    f = np.fft.rfftfreq(len(x), 1 / SR)
    H = 1.0 / np.maximum(f, 20) ** 0.9
    H[f < 18] = 0
    y = np.fft.irfft(X * H, n=len(x))
    return y / (np.max(np.abs(y)) + 1e-9)


def env(pontos):
    """Envelope por interpolacao linear: [(tempo_s, valor), ...]."""
    xs, ys = zip(*pontos)
    return np.interp(t, xs, ys)


def seno_glissando(f0, f1, ini, fim, ataque=0.05, cauda=0.2):
    e = np.zeros(N)
    m = (t >= ini) & (t <= fim)
    tm = t[m]
    k = (tm - ini) / max(fim - ini, 1e-6)
    fase = 2 * np.pi * np.cumsum(f0 + (f1 - f0) * k) / SR
    a = np.minimum(1.0, (tm - ini) / ataque) * np.minimum(1.0, np.maximum(0.0, (fim - tm) / cauda))
    e[m] = np.sin(fase) * a
    return e


# ---------------- ambiente: mar + vento ----------------
mar_L = marrom(ruido(seed=1))
mar_R = marrom(ruido(seed=2))
balanco = 0.55 + 0.25 * np.sin(2 * np.pi * 0.11 * t + 0.3) + 0.2 * np.sin(2 * np.pi * 0.07 * t + 1.1)
vento_L = banda(ruido(seed=3), 250, 1300)
vento_R = banda(ruido(seed=4), 250, 1300)
vento_L /= np.max(np.abs(vento_L)) + 1e-9
vento_R /= np.max(np.abs(vento_R)) + 1e-9
mod_vento = 0.5 + 0.5 * np.sin(2 * np.pi * 0.13 * t)

# envelope do ambiente: cai para quase zero por 0.3 s em 18 s (antes do olho abrir)
env_amb = env([(0, 0.30), (4, 0.36), (10, 0.50), (18.0, 0.52), (18.05, 0.035), (18.42, 0.035),
               (18.50, 0.42), (21, 0.38), (26, 0.42), (29.2, 0.42), (30, 0.30)])
L = (mar_L * balanco * 0.85 + vento_L * mod_vento * 0.22) * env_amb
R = (mar_R * balanco * 0.85 + vento_R * mod_vento * 0.22) * env_amb

# ---------------- 4-10 s: sub grave crescendo ----------------
sub = seno_glissando(32, 58, 4.0, 10.0, ataque=1.0, cauda=0.2)
sub *= np.clip((t - 4.0) / 6.0, 0, 1) ** 1.6 * 0.17
L += sub; R += sub

# ---------------- 10-13.5 s: cortina d'agua (whoosh longo) ----------------
m = (t >= 9.8) & (t <= 13.8)
tw = t[m]
k = (tw - 9.8) / 4.0
centro = 1500 * (250 / 1500) ** k
wh = np.zeros(len(tw))
for f_ini, f_fim in ((centro[0], centro[-1]),):
    # passa-banda variavel: mistura de 3 bandas fixas com peso pela frequencia central
    camadas = [(banda(ruido(seed=10 + i), c * 0.6, c * 1.8), c) for i, c in enumerate((300, 700, 1500, 3500))]
    for y, c in camadas:
        yb = y[m]
        yb = yb / (np.max(np.abs(yb)) + 1e-9)
        peso = np.exp(-0.5 * ((np.log2(centro / c)) / 0.6) ** 2)
        wh += yb * peso * 0.4
env_wh = np.minimum(1.0, (tw - 9.8) / 0.25) * np.exp(-(tw - 9.8) / 1.9) * 0.55
whoosh = np.zeros(N); whoosh[m] = wh * env_wh
splash = np.zeros(N)
ms = (t >= 10.0) & (t <= 12.8)
ts = t[ms]
sp = banda(ruido(seed=20), 900, 5000)[ms]
sp = sp / (np.max(np.abs(sp)) + 1e-9)
splash[ms] = sp * np.exp(-(ts - 10.0) / 0.9) * 0.22
L += whoosh * 1.0 + splash * 0.9
R += np.roll(whoosh, 240) * 0.9 + np.roll(splash, 180) * 0.9

# ---------------- 18 s: impacto seco ----------------
imp = np.zeros(N)
mi = (t >= 18.0)
ti = t[mi] - 18.0
imp[mi] = (np.sin(2 * np.pi * 42 * ti) * np.exp(-ti / 0.07) * 0.62
           + np.sin(2 * np.pi * 84 * ti) * np.exp(-ti / 0.045) * 0.3)
click = np.zeros(N)
mc = (t >= 18.0) & (t < 18.04)
click[mc] = rng.standard_normal(mc.sum()) * np.linspace(1, 0, mc.sum()) * 0.35
L += imp + click
R += imp + click

# ---------------- 21-26 s: batimentos ----------------
bat = np.zeros(N)
tb = 21.4
while tb < 25.6:
    for atraso, amp in ((0.0, 1.0), (0.20, 0.65)):
        m2 = t >= tb + atraso
        x = t[m2] - (tb + atraso)
        bat[m2] += np.sin(2 * np.pi * 52 * x) * np.exp(-x / 0.075) * 0.26 * amp
    tb += 0.86
L += bat; R += bat

# ---------------- 26-30 s: respiracao + ping ----------------
resp = np.zeros(N)
mr = (t >= 26.0)
tr = t[mr] - 26.0
ar = banda(ruido(seed=30), 140, 520)[mr]
ar = ar / (np.max(np.abs(ar)) + 1e-9)
env_r = (0.5 - 0.5 * np.cos(2 * np.pi * tr / 2.2)) ** 1.3
resp[mr] = ar * env_r * 0.22
L += resp
R += np.roll(resp, 400)
ping = np.zeros(N)
mp = t >= 28.2
tp = t[mp] - 28.2
ping[mp] = (np.sin(2 * np.pi * 880 * tp) * np.exp(-tp / 0.55) * 0.14
            + np.sin(2 * np.pi * 1320 * tp) * np.exp(-tp / 0.35) * 0.06)
L += ping; R += np.roll(ping, 260)

# ---------------- master ----------------
mix = np.stack([L, R], axis=1)
mix = np.tanh(mix * 1.15)
fade = np.minimum(1.0, t / 0.25) * np.minimum(1.0, (DUR - t) / 0.9)
mix *= fade[:, None]
pico = np.max(np.abs(mix))
mix = mix / pico * 0.89
pcm = (mix * 32767).astype(np.int16)
out = ROOT / "saida" / "cena01-som.wav"
with wave.open(str(out), "wb") as w:
    w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR)
    w.writeframes(pcm.tobytes())
print("SOM OK:", out.relative_to(ROOT), "pico", round(float(pico), 3), "duracao", DUR, "s")
