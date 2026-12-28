"""Mezcla del lanzamiento de 30 s: locucion sin procesar + musica y efectos que se apartan cuando habla la voz. Master a -14 LUFS."""
import subprocess, re, sintesis
from sintesis import *
D = Path(__file__).parent; N = 30 * SR; L = sintesis.L = np.zeros((SR * 34, 2)); wet = sintesis.wet = np.zeros_like(L)
V = [0, 3.01, 5.14, 10.90, 16.31, 20.63, 25.86, 30.0]; GOLPES = (22.62, 23.16, 24.10); UM = lambda u: np.sin(np.pi * u) ** 2
def leer(f): return np.frombuffer(subprocess.run(['ffmpeg', '-loglevel', 'error', '-i', str(f), '-ar', str(SR), '-ac', '1', '-f', 'f32le', '-'], capture_output=True, check=True).stdout, '<f4').astype(float)
voz = leer(D / 'assets/locucion-30s.mp3'); voz = np.pad(voz, (0, max(0, N - len(voz))))[:N]
# pulso: el numero de corcheas por escena mantiene ~0,30 s y hace caer cada titulo en tiempo fuerte
P = [(i, k, V[i] + (V[i + 1] - V[i]) * k / n) for i, n in enumerate((10, 7, 19, 18, 14, 17)) for k in range(n)] + [(6, k, V[6] + .305 * k) for k in range(9)]
AC = [[((38, 50, 57, 64), 800)], [((46, 53, 62, 65), 1400)], [((41, 53, 60, 69), 1500), ((48, 55, 64, 67), 1800)], [((46, 53, 62, 70), 2000), ((41, 53, 60, 65), 2100)], [((43, 55, 62, 70), 1700), ((45, 57, 60, 64), 2000)], [((46, 53, 62, 69), 2200), ((45, 57, 61, 64), 2800)], [((38, 50, 57, 62, 66, 69), 3600)]]
def acorde(i, t): a = AC[i]; return a[min(len(a) - 1, int((t - V[i]) / (V[i + 1] - V[i]) * len(a) + 1e-6))]
for i, a in enumerate(AC):
    d = (V[i + 1] - V[i]) / len(a)
    for j, (ns_, br) in enumerate(a): put(pad(ns_, d + .15, br), V[i] + j * d, .30 if i == 6 else .24, 0, .5)
ESC = [12, 19, 24, 28, 24, 19]
for i, k, t0 in P:
    r = acorde(i, t0)[0][0]
    if i and k % 2 == 0: put(kick(), t0, (.26, .36, .40, .36, .42, .36)[i - 1])
    if i:
        t = T(.24); put(np.tanh(1.6 * np.sin(2 * np.pi * hz(r - (12 if r > 44 else 0)) * t)) * np.exp(-t * 10), t0, .17)
        for o in (0, .15): t = T(.05); put(filt(rng.standard_normal(len(t)), 7500, 'high') * np.exp(-t * 95), t0 + o, .05 if o else .03, .3, .3)
    t = T(.5); f = hz(r + ESC[k % 6] + (12 if r < 44 else 0)); put((np.sin(2 * np.pi * f * t) + .3 * np.sin(4 * np.pi * f * t)) * np.exp(-t * 9), t0, .06, [-.4, .4][k % 2], .8)
musica = sala(L, wet); L[:] = 0; wet[:] = 0
# --- efectos por escena ---
def soplo(at, d, f0, f1, g, pan=0, forma=UM, s=.4): put(noise_sweep(d, f0, f1, forma), at, g, pan, s)
soplo(.15, 1.9, 400, 6000, .30, -.3); put(boom(), .02, .22, 0, .3)                                   # 1 barrido de luz y destello
for n, g in ((93, .14), (98, .08), (86, .10)): put(bell(n, 2.2), 2.03, g, .15, .9)
for i in range(16): put(drop(rng.uniform(600, 1700)), rng.uniform(.3, 5.4), .07, rng.uniform(-.8, .8), .9)
soplo(3.0, .8, 2400, 500, .35, .2)                                                                   # 2 descenso e iconos
for i, n in enumerate((81, 84, 88, 93)): put(bell(n), 3.51 + .30 * i, .15, -.45 + .3 * i, .9)
for i in range(7): put(drop(500 + 170 * i), 5.02 + .045 * i, .12, -.5 + .15 * i, .7)                 # burbuja
soplo(5.9, 1.9, 260, 420, .30, -.3); soplo(7.30, 1.5, 500, 5200, .62, .1, lambda u: np.sin(np.pi * u ** .55) ** 2)  # 3 neblina y onda
for i in range(22): put(bell(rng.choice([88, 91, 93, 96, 100]), .8), 7.8 + rng.exponential(.9), .030, rng.uniform(-.8, .8), .9)
soplo(10.72, .55, 500, 3600, .5, -.3)                                                                # 4 telas y arco
for i in range(6): soplo(11.9 + .66 * i, .55, 1300, 2300, .20, [-.7, .7][i % 2], s=.3)
soplo(12.8, 1.1, 900, 9000, .28, 0); [put(bell(n, 2.4), 13.05 + .07 * i, .09, -.3 + .3 * i, .9) for i, n in enumerate((82, 86, 89))]
soplo(16.05, .7, 1700, 900, .60, .3, s=.25)                                                          # paso de tela
soplo(17.35, .55, 300, 5000, .5, 0, lambda u: u ** 2.2 * np.minimum(1, (1 - u) * 14)); put(boom(), 17.77, .26, 0, .4)   # 5 macro y onda
t = T(2.4); put(np.sin(2 * np.pi * np.cumsum(180 + 240 * t / 2.4) / SR) * np.sin(np.pi * t / 2.4) ** 2 * (1 + .35 * np.sin(2 * np.pi * 6 * t)), 18.2, .10, 0, .8); soplo(18.2, 2.3, 600, 3200, .34, .2)
for i in range(26): put(drop(rng.uniform(900, 2800)), 18.4 + 1.9 * rng.random(), .045, rng.uniform(-.8, .8), .7)
soplo(20.45, .6, 700, 4800, .5, 0); soplo(21.85, .5, 300, 5000, .5, 0, lambda u: u ** 2.2 * np.minimum(1, (1 - u) * 14))
for i, g in enumerate(GOLPES):                                                                       # 6 tres haces, tres golpes
    t = T(.17); put(np.sin(2 * np.pi * np.cumsum(500 + 2600 * (t / .17) ** 2) / SR) * (t / .17) ** 2, g - .17, .10, (-.6, .6, 0)[i], .5)
    put(boom(), g, .34 + .06 * i, 0, .3); put(bell((81, 85, 88)[i], 1.6), g, .16, (-.4, .4, 0)[i], .9); soplo(g, .7, 6500, 1400, .5, (-.4, .4, 0)[i], lambda u: np.minimum(1, u * 40) * np.exp(-u * 6))
soplo(24.95, .91, 300, 9000, .55, 0, lambda u: u ** 3, .2)                                           # 7 corona de agua
put(boom(), V[6], .70, 0, .4); soplo(V[6], 1.5, 5200, 700, .85, -.25, lambda u: np.minimum(1, u * 40) * np.exp(-u * 5), .5); soplo(V[6] + .03, 1.9, 3000, 1500, .6, .35, lambda u: np.minimum(1, u * 25) * np.exp(-u * 4), .5)
for i in range(60): put(drop(rng.uniform(500, 2400)), V[6] + .08 + rng.exponential(.55), rng.uniform(.02, .07), rng.uniform(-.9, .9), .6)
for at, n in ((26.05, 86), (27.95, 93), (28.50, 74), (28.50, 81), (28.60, 90)): put(bell(n, 2.2), at, .12, rng.uniform(-.4, .4), .9)
fx = sala(L, wet)
norm_ = lambda x, p: x[:N] / np.abs(x[:N]).max() * p
musica, fx = np.tanh(norm_(musica, 1.3)) * .62, np.tanh(norm_(fx, 1.6)) * .62
env = np.sqrt(filt(voz ** 2, 12).clip(0)); act = np.clip((env - .01) / .05, 0, 1)
g = np.zeros(N); y = 0.; a, r = np.exp(-1 / (.03 * SR / 32)), np.exp(-1 / (.28 * SR / 32))
for i in range(0, N, 32): v = act[i]; y = v + (y - v) * (a if v > y else r); g[i:i + 32] = y
f = np.ones(N); n = int(.7 * SR); f[-n:] = np.cos(np.linspace(0, np.pi / 2, n)) ** 1.5
bed = (musica * (10 ** (-9 * g / 20))[:, None] * .92 + fx * (10 ** (-5 * g / 20))[:, None] * .72) * f[:, None]
sal = D / 'dist/audio-30s.wav'
def escribir(x):
    with wave.open(str(sal), 'wb') as w: w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes((np.clip(x, -1, 1) * 32767).astype('<i2').tobytes())
def lufs():
    e = subprocess.run(['ffmpeg', '-hide_banner', '-i', str(sal), '-af', 'ebur128=peak=true', '-f', 'null', '-'], capture_output=True, text=True).stderr.split('Summary')[-1]
    return float(re.search(r'I:\s+(-?[\d.]+)', e)[1]), float(re.search(r'Peak:\s+(-?[\d.]+)', e)[1])
mez = bed + voz[:, None] * .92; G = .7
for _ in range(3): escribir(mez * G); I, pk = lufs(); G *= 10 ** ((-14 - I) / 20)
escribir(mez * G); I, pk = lufs(); act_ = env > .03; rms = lambda q: 20 * np.log10(np.sqrt((q ** 2).mean()))
print(f'{I} LUFS | pico real {pk} dBTP | ganancia de voz {20 * np.log10(G * .92):.2f} dB | voz sobre fondo {rms(voz[act_] * .92) - rms(bed[act_].mean(1)):.1f} dB | pico muestra {np.abs(mez * G).max():.3f}')
