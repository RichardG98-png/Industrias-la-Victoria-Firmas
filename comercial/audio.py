"""Banda sonora de la version de 10 s (120 BPM)."""
from sintesis import *
N = SR * 10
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
x = sala(L, wet)[:N]; x = np.column_stack([filt(x[:, c], 28, 'high') for c in range(2)])
x = np.tanh(x / np.abs(x).max() * 2.1); f = np.ones(N); n = int(.55 * SR); f[-n:] = np.cos(np.linspace(0, np.pi / 2, n)) ** 1.5; x *= f[:, None]
x *= .84 / np.abs(x).max()
with wave.open(str(Path(__file__).parent / 'dist/audio.wav'), 'wb') as w: w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes((x * 32767).astype('<i2').tobytes())
