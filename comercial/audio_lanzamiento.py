"""Mezcla de la version de lanzamiento: locucion intacta + musica y efectos que se apartan cuando habla la voz."""
import subprocess
from sintesis import *
D = Path(__file__).parent; N = int(round(424 / 30 * SR))
V = [0, 2.92, 5.04, 6.37, 7.64, 8.88, 10.43, 14.14]
voz = np.frombuffer(subprocess.run(['ffmpeg', '-loglevel', 'error', '-i', str(D / 'assets/locucion.mp3'), '-ar', str(SR), '-ac', '1', '-f', 'f32le', '-'], capture_output=True, check=True).stdout, '<f4').astype(float)
voz = np.pad(voz, (0, max(0, N - len(voz))))[:N]
# corcheas: el pulso (~0.31 s) se ajusta por escena para que cada frase caiga en tiempo fuerte
P = [V[i] + (V[i + 1] - V[i]) * k / n for i, n in enumerate((9, 7, 4, 4, 4, 5)) for k in range(n)]; P += list(np.arange(V[6], 13.9, .31)); FU = set(np.round(V[:7], 3))
AC = [((38, 50, 57, 64), 900), ((46, 53, 62, 65), 1500), ((41, 53, 60, 69), 1800), ((48, 55, 64, 67), 2000), ((46, 53, 62, 70), 2200), ((45, 57, 61, 64), 2600), ((38, 50, 57, 62, 66, 69), 3600)]
for i, (ns, br) in enumerate(AC): put(pad(ns, V[i + 1] - V[i] + .12, br), V[i], .24 if i < 6 else .30, 0, .5)
ESC = [12, 19, 24, 28, 24, 19]
for q, t0 in enumerate(P):
    i = max(j for j in range(7) if V[j] <= t0 + 1e-6); k = sum(1 for z in P if V[i] <= z < t0 - 1e-6); r = AC[i][0][0]
    if i >= 1 and i < 6 and k % 2 == 0: put(kick(), t0, .42 if i > 1 else .28)
    if i == 6 and k % 2 == 0 and t0 < 13.2: put(kick(), t0, .34)
    if i >= 1:
        t = T(.24); put(np.tanh(1.6 * np.sin(2 * np.pi * hz(r - (12 if r > 44 else 0)) * t)) * np.exp(-t * 10), t0, .17)
        for o in (0, .155): t = T(.05); put(filt(rng.standard_normal(len(t)), 7500, 'high') * np.exp(-t * 95), t0 + o, .055 if o else .035, .3, .3)
    if t0 < 13.5: t = T(.5); n = r + ESC[k % 6] + (12 if r < 44 else 0); put((np.sin(2 * np.pi * hz(n) * t) + .3 * np.sin(4 * np.pi * hz(n) * t)) * np.exp(-t * 9), t0, .06, [-.4, .4][k % 2], .8)
E0 = sala(L, wet); musica = E0.copy(); L[:] = 0; wet[:] = 0
# efectos
for i in range(1, 6): put(noise_sweep(.62, 600, 4200, lambda u: np.sin(np.pi * u ** .8) ** 2), V[i] - .33, .55, [-.5, .5][i % 2], .35)
put(noise_sweep(.95, 300, 9000, lambda u: u ** 3), V[6] - .95, .55, 0, .2)
put(boom(), .02, .28, 0, .3); put(boom(), V[1], .30, 0, .3); put(boom(), V[6], .70, 0, .4)
put(noise_sweep(1.5, 5200, 700, lambda u: np.minimum(1, u * 40) * np.exp(-u * 5)), V[6], .85, -.25, .5); put(noise_sweep(1.9, 3000, 1500, lambda u: np.minimum(1, u * 25) * np.exp(-u * 4)), V[6] + .03, .6, .35, .5)
for i, n in enumerate((81, 84, 86, 88)): put(bell(n), V[2 + i] + .16, .13, .25, .9); put(bell(n + 7, .9), V[2 + i] + .24, .06, -.25, .9)
for at, n in ((2.05, 86), (4.1, 89), (11.0, 81), (11.55, 86), (13.12, 74), (13.12, 81), (13.24, 90)): put(bell(n, 2.2), at, .12, rng.uniform(-.4, .4), .9)
for i in range(16): put(drop(rng.uniform(600, 1700)), rng.uniform(.15, 10.2), .07, rng.uniform(-.8, .8), .9)
for i in range(60): put(drop(rng.uniform(500, 2400)), V[6] + .08 + rng.exponential(.55), rng.uniform(.02, .07), rng.uniform(-.9, .9), .6)
fx = sala(L, wet)
norm_ = lambda x, p: x[:N] / np.abs(x[:N]).max() * p
musica, fx = np.tanh(norm_(musica, 1.3)) * .62, np.tanh(norm_(fx, 1.5)) * .62
# atenuacion automatica: la musica baja ~9 dB y los efectos ~5 dB mientras hay voz
env = np.sqrt(filt(voz ** 2, 12).clip(0)); act = np.clip((env - .01) / .05, 0, 1)
g = np.zeros(N); y = 0.; a, r = np.exp(-1 / (.03 * SR / 32)), np.exp(-1 / (.28 * SR / 32))
for i in range(0, N, 32): v = act[i]; y = v + (y - v) * (a if v > y else r); g[i:i + 32] = y
f = np.ones(N); n = int(.6 * SR); f[-n:] = np.cos(np.linspace(0, np.pi / 2, n)) ** 1.5
bed = (musica * (10 ** (-9 * g / 20))[:, None] * .92 + fx * (10 ** (-5 * g / 20))[:, None] * .72) * f[:, None]
mez = bed + voz[:, None] * .92; pk = np.abs(mez).max(); G = min(1, .86 / pk); mez *= G
act_ = env > .03; rms = lambda q: 20 * np.log10(np.sqrt((q ** 2).mean()))
print('ganancia global %.2f dB | voz sobre fondo mientras habla: %.1f dB' % (20 * np.log10(G * .92), rms(voz[act_] * .92) - rms(bed[act_].mean(1))))
with wave.open(str(D / 'dist/audio-lanzamiento.wav'), 'wb') as w: w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes((mez * 32767).astype('<i2').tobytes())
