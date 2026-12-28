"""Banda sonora original de 10 s sintetizada desde cero (sin muestras ni licencias). 120 BPM."""
import numpy as np, wave
from pathlib import Path
from scipy.signal import butter, sosfilt, fftconvolve
SR = 48000; N = SR * 10; rng = np.random.default_rng(3)
L = np.zeros((N + SR * 3, 2)); wet = np.zeros_like(L)
def filt(x, f, kind='low', o=2): return sosfilt(butter(o, f, kind, fs=SR, output='sos'), x)
def T(d): return np.arange(int(d * SR)) / SR
def put(x, at, g=1., pan=0., send=0.):
    i = int(at * SR); x = x[:len(L) - i]; s = np.column_stack([x * np.cos((pan + 1) * np.pi / 4), x * np.sin((pan + 1) * np.pi / 4)]) * g
    L[i:i + len(x)] += s; wet[i:i + len(x)] += s * send
hz = lambda m: 440 * 2 ** ((m - 69) / 12)
def kick(g=1.):
    t = T(.45); return g * np.sin(2 * np.pi * (46 * t + 105 * (1 - np.exp(-t * 32)) / 32)) * np.exp(-t * 8)
def boom():
    t = T(2.6); x = np.sin(2 * np.pi * (34 * t + 70 * (1 - np.exp(-t * 9)) / 9)) * np.exp(-t * 1.9)
    return np.tanh(1.8 * x) + filt(rng.standard_normal(len(t)), 900) * np.exp(-t * 9) * .8
def noise_sweep(d, f0, f1, shape):
    t = T(d); x = rng.standard_normal(len(t)); y = np.zeros_like(x); B = 1024
    for i in range(0, len(x), B // 2):                      # paso banda movil con ventanas solapadas
        f = f0 * (f1 / f0) ** (i / len(x)); seg = x[i:i + B] * np.hanning(B)[:len(x[i:i + B])]; F = np.fft.rfft(seg, B); q = np.fft.rfftfreq(B, 1 / SR)
        y[i:i + B] += np.fft.irfft(F * np.exp(-(np.log2((q + 1) / f) / .7) ** 2), B)[:len(y[i:i + B])]
    return y * shape(t / d)
def pad(notes, d, bright):
    t = T(d); x = sum(np.sin(2 * np.pi * hz(n) * k * (1 + dt) * t + rng.random() * 6) / k ** 1.6 for n in notes for k in range(1, 7) for dt in (-.0018, .0021))
    return filt(x, bright) / len(notes) * np.minimum(1, t / .25) * np.minimum(1, (d - t) / .3)
def bell(n, d=1.6):
    t = T(d); return sum(a * np.sin(2 * np.pi * hz(n) * r * t) * np.exp(-t * k) for a, r, k in ((1, 1, 3.5), (.45, 2.0, 5), (.22, 3.01, 8), (.12, 5.4, 14)))
def drop(f):                                                 # gota: tono que sube al cerrarse la burbuja
    t = T(.14); return np.sin(2 * np.pi * np.cumsum(f * (1 + 5 * t)) / SR) * np.exp(-t * 34) * np.minimum(1, t / .002)
# armonia: Re menor -> Si bemol -> Fa -> Do -> Re mayor en el cierre
for at, d, ns, b, g in ((0, 1.7, (38, 50, 57), 500, .20), (1.5, 1.65, (46, 53, 62, 65), 1500, .20), (3, 1.15, (41, 53, 60, 69), 1700, .17), (4, 1.15, (48, 55, 64, 67), 1900, .17),
                        (5, 1.15, (46, 53, 62, 70), 2100, .17), (6, 1.1, (45, 57, 61, 64), 2500, .18), (7, 3.0, (38, 50, 57, 62, 66, 69), 3800, .27)): put(pad(ns, d, b), at, g, 0, .5)
put(noise_sweep(1.5, 250, 5000, lambda u: u ** 2.5), 0, .55, -.2, .3)
put(boom(), 0.02, .30, 0, .3); put(boom(), 1.5, .50, 0, .3)
for i in range(4): put(noise_sweep(.55, 700, 3800, lambda u: np.sin(np.pi * u) ** 2), 2.78 + i, .42, [-.5, .5][i % 2], .3); put(bell([77, 79, 82, 81][i]), 3.16 + i, .11, .25, .8)
for b in np.arange(3, 6.6, .5): put(kick(), b, .55)
for b in np.arange(3.25, 6.5, .25):
    t = T(.05); put(filt(rng.standard_normal(len(t)), 7500, 'high') * np.exp(-t * 90), b, .10 if b % .5 else .05, .3)
for b, n in zip(np.arange(3, 7, .25), (41,) * 4 + (36,) * 4 + (34,) * 4 + (33,) * 4):
    t = T(.22); put(np.tanh(2 * np.sin(2 * np.pi * hz(n) * t)) * np.exp(-t * 11), b, .22)
put(noise_sweep(.95, 300, 9000, lambda u: u ** 3), 6.0, .75, 0, .2)
# impacto y agua
put(boom(), 7.0, .85, 0, .4); put(noise_sweep(1.5, 5200, 700, lambda u: np.minimum(1, u * 40) * np.exp(-u * 5)), 7.0, 1.0, -.25, .5); put(noise_sweep(1.9, 3000, 1500, lambda u: np.minimum(1, u * 25) * np.exp(-u * 4)), 7.03, .7, .35, .5)
for i in range(70): put(drop(rng.uniform(500, 2400)), 7.08 + rng.exponential(.55), rng.uniform(.02, .07), rng.uniform(-.9, .9), .6)
for i in range(9): put(drop(rng.uniform(600, 1500)), rng.uniform(.2, 2.9), .05, rng.uniform(-.8, .8), .9)
for at, n in ((1.15, 86), (2.42, 89), (7.45, 74), (7.62, 78), (7.95, 81), (8.08, 86), (8.75, 90)): put(bell(n, 2.2), at, .13, rng.uniform(-.4, .4), .9)
# sala
t = T(2.2); ir = np.column_stack([filt(rng.standard_normal(len(t)), 5500) * np.exp(-t * 3.2) for _ in range(2)]); ir /= np.sqrt((ir ** 2).sum(0))
rev = np.column_stack([fftconvolve(filt(wet[:, c], 180, 'high'), ir[:, c])[:len(L)] for c in range(2)])
x = (L + rev * .55)[:N]; x = np.column_stack([filt(x[:, c], 28, 'high') for c in range(2)])
x = np.tanh(x / np.abs(x).max() * 2.1); f = np.ones(N); n = int(.55 * SR); f[-n:] = np.cos(np.linspace(0, np.pi / 2, n)) ** 1.5; x *= f[:, None]
x *= .84 / np.abs(x).max()
with wave.open(str(Path(__file__).parent / 'dist/audio.wav'), 'wb') as w: w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes((x * 32767).astype('<i2').tobytes())
