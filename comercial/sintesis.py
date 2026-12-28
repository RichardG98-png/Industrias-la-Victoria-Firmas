"""Instrumentos y efectos sintetizados desde cero (sin muestras ni licencias)."""
import numpy as np, wave
from pathlib import Path
from scipy.signal import butter, sosfilt, fftconvolve
SR = 48000; rng = np.random.default_rng(3)
L = np.zeros((SR * 20, 2)); wet = np.zeros_like(L)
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
def sala(x, w, mezcla=.55):
    t = T(2.2); ir = np.column_stack([filt(rng.standard_normal(len(t)), 5500) * np.exp(-t * 3.2) for _ in range(2)]); ir /= np.sqrt((ir ** 2).sum(0))
    return x + np.column_stack([fftconvolve(filt(w[:, c], 180, 'high'), ir[:, c])[:len(x)] for c in range(2)]) * mezcla
