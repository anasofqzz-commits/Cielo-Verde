"""Música y efectos del video de prueba, generados desde cero (sin derechos de autor).
Un colchón cálido de acordes, notas suaves en los momentos clave y soplos en los cambios de escena."""
import numpy as np, wave, sys

SR = 48000
DUR = 17.5
N = int(SR * DUR)
t = np.arange(N) / SR
mix = np.zeros((N, 2))

def nota(f):  # nombre MIDI -> Hz
    return 440 * 2 ** ((f - 69) / 12)

def env(n, a, r):
    e = np.ones(n)
    na, nr = int(a * SR), int(r * SR)
    e[:na] = np.linspace(0, 1, na) ** 2
    e[-nr:] *= np.linspace(1, 0, nr) ** 2
    return e

def poner(sig, inicio, pan=0.0, vol=1.0):
    i = int(inicio * SR)
    sig = sig[: max(0, N - i)]
    l, r = np.cos((pan + 1) * np.pi / 4), np.sin((pan + 1) * np.pi / 4)
    mix[i:i + len(sig), 0] += sig * l * vol
    mix[i:i + len(sig), 1] += sig * r * vol

# 1. Colchón de acordes (Fmaj9 – Am7 – Dm9 – Bbmaj7 – C6), cambia con cada escena
acordes = [
    (0.0, [53, 57, 60, 64, 67]),
    (2.9, [57, 60, 64, 67, 71]),
    (5.2, [50, 57, 60, 64, 65]),
    (8.9, [46, 53, 57, 62, 65]),
    (12.4, [48, 55, 60, 64, 69]),
    (14.8, [53, 57, 60, 64, 67]),
]
for k, (ini, notas) in enumerate(acordes):
    fin = acordes[k + 1][0] + 0.6 if k + 1 < len(acordes) else DUR
    n = int((fin - ini) * SR)
    tt = np.arange(n) / SR
    s = np.zeros(n)
    for j, m in enumerate(notas):
        f = nota(m)
        for det in (-0.12, 0.12):  # dos voces un poco desafinadas = calidez
            ff = f * 2 ** (det / 12)
            s += (np.sin(2 * np.pi * ff * tt) + 0.25 * np.sin(4 * np.pi * ff * tt + 0.3)) / (j + 2.5)
    lfo = 1 + 0.08 * np.sin(2 * np.pi * 0.25 * tt)
    poner(s * lfo * env(n, 0.5 if k else 1.2, 0.7), ini, pan=0, vol=0.05)

# 2. Bajo suave que respira con cada escena
for ini, notas in acordes:
    n = int(1.6 * SR); tt = np.arange(n) / SR
    f = nota(notas[0] - 12)
    poner(np.sin(2 * np.pi * f * tt) * np.exp(-tt * 1.8) * env(n, 0.02, 0.4), ini, vol=0.16)

# 3. Notas tipo campana (marimba suave) en los momentos clave
def campana(f, dur=1.4):
    n = int(dur * SR); tt = np.arange(n) / SR
    s = np.sin(2 * np.pi * f * tt) + 0.35 * np.sin(2 * np.pi * f * 2.76 * tt) * np.exp(-tt * 6)
    return s * np.exp(-tt * 3.2) * env(n, 0.004, 0.2)

golpes = [  # (segundo, nota, paneo)
    (0.15, 72, -.2), (0.75, 76, .2), (1.5, 79, 0),           # gancho
    (3.3, 84, 0),                                            # "nada."
    (5.75, 72, -.3), (6.07, 74, .3), (6.39, 76, -.3), (6.71, 79, .3),
    (7.03, 81, -.3), (7.35, 79, .3), (7.67, 76, -.3), (7.99, 77, .3),  # productos
    (9.05, 69, 0), (10.75, 72, 0),                           # finca / familia
    (12.75, 76, -.3), (12.95, 79, 0), (13.15, 84, .3),       # sellos
    (15.25, 77, 0), (15.3, 81, 0), (15.35, 84, 0),           # botón
]
for s, m, p in golpes:
    poner(campana(nota(m)), s, pan=p, vol=0.075)

# 4. Soplos (ruido filtrado) en los cambios de escena
rng = np.random.default_rng(7)
def soplo(dur=0.55, sube=True):
    n = int(dur * SR)
    ruido = rng.standard_normal(n)
    # filtro pasa-bajos que se abre: suavizado con ventana variable
    out = np.zeros(n); y = 0.0
    for i in range(n):
        k = i / n if sube else 1 - i / n
        a = 0.02 + 0.25 * k
        y += a * (ruido[i] - y); out[i] = y
    e = np.sin(np.pi * np.arange(n) / n) ** 2
    return out * e

for s in (2.55, 4.85, 8.3, 10.45, 12.05, 14.45):
    poner(soplo(), s - 0.05, pan=0, vol=0.22)

# 5. Final: limitar y normalizar a un volumen cómodo
mix = np.tanh(mix * 1.4) / np.tanh(1.4)
mix /= np.max(np.abs(mix)) + 1e-9
mix *= 0.89
fade = int(1.2 * SR)
mix[-fade:] *= np.linspace(1, 0, fade)[:, None]

out = sys.argv[1] if len(sys.argv) > 1 else 'salida/audio.wav'
with wave.open(out, 'wb') as w:
    w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR)
    w.writeframes((mix * 32767).astype('<i2').tobytes())
print('audio listo', out)
