"""Passo 1 dos testes da monografia: prepara os sinais e aplica as técnicas de comparação.

Uso: python testes/gera_sinais.py   (depois, node testes/interface.js e python testes/resumo.py)
Requer numpy, scipy, matplotlib e librosa.
"""
import collections
import json
import math
import os
import sys
from concurrent.futures import ProcessPoolExecutor

import librosa
import numpy as np

PASTA = os.path.dirname(os.path.abspath(__file__))
RAIZ = os.path.dirname(PASTA)
SAIDA = os.path.join(PASTA, "saida")
sys.path.insert(0, RAIZ)
from audio import Audio  # leitor de WAV do protótipo

# gravações de uma nota só e a nota esperada (numeração MIDI: Lá de 440 Hz = 69)
GRAVACOES = {"mi82": 40, "mi82,5": 40, "la110": 45, "si123,5": 47, "do130,7": 48, "do#138,5": 49, "re147": 50,
             "re#155": 51, "fa#185": 54, "sol196": 55, "sol#207,5": 56, "la220": 57, "la#233": 58, "si247": 59, "mi330": 64}
RUIDOS = (20, 10, 0, -10)   # relação sinal-ruído, em dB
SORTEIOS = 5                # repetições do ruído em cada gravação
JANELAS = (0.05, 0.1, 0.25, 0.5, 1.0)
PRIMEIRA, ULTIMA = 23, 96   # do Si 1 ao Dó 8
F_MIN, F_MAX = 30, 2150
TAXA = 48000

# amplitude de cada harmônico, a partir da fundamental
TIMBRES = {
    "só a fundamental": [1],
    "harmônicos decrescentes": [1, .5, .33, .25, .2, .17, .14, .12],
    "segundo harmônico forte": [.4, 1, .5, .3, .2, .1],
    "fundamental fraca": [.1, .6, 1, .7, .4, .3, .2],
}
ESCALA_DO = [48, 50, 52, 53, 55, 57, 59, 60, 62, 64, 65, 67, 69, 71, 72]
DURACOES = (1.0, 0.5, 0.375, 0.25, 0.1875, 0.125)
PAUSAS = (0, 0.05, 0.1, 0.2, 0.3)


def frequencia(nota):
    return 440 * 2 ** ((nota - 69) / 12)


def numero(freq):
    return 69 + math.floor(12 * math.log2(freq / 440) + .5) if freq > 0 else -1


def mais_comum(notas):
    c = collections.Counter(n for n in notas if PRIMEIRA <= n <= ULTIMA)
    return c.most_common(1)[0][0] if c else -1


def carrega(nome):
    a = Audio(os.path.join(RAIZ, "audios", nome + ".wav"))
    a.load_wav()
    return a.signal.astype(float) / 32768, a.F_sampling


def salva(nome, x):
    caminho = os.path.join(SAIDA, nome + ".f32")
    x.astype("float32").tofile(caminho)
    return caminho


# --- técnicas ---------------------------------------------------------------
def maior_pico(x, taxa, janela=.5):
    """Como no protótipo: janelas sem sobreposição e frequência de maior amplitude."""
    n = int(janela * taxa)
    notas = []
    for i in range(0, max(len(x) - n, 0) + 1, n):
        s = x[i:i + n]
        notas.append(numero(np.argmax(np.abs(np.fft.rfft(s))[:len(s) // 2]) * taxa / len(s)))
    return mais_comum(notas)


def autocorrelacao(x, taxa, janela=.25):
    n = int(janela * taxa)
    trechos = [x[i:i + n] for i in range(0, len(x) - n + 1, n // 2)] or [x]
    vol = np.array([np.sqrt((t ** 2).mean()) for t in trechos])
    notas = []
    for s, v in zip(trechos, vol):
        if v < .1 * vol.max():
            continue
        s = s - s.mean()
        a = np.fft.irfft(np.abs(np.fft.rfft(s, 2 * len(s))) ** 2)[:len(s)]
        k, fim = int(taxa / F_MAX), int(taxa / F_MIN)
        while k < fim and a[k] > 0:  # sai do pico central
            k += 1
        if k >= fim:
            continue
        k += int(np.argmax(a[k:fim]))
        p, q, r = a[k - 1:k + 2]
        curva = p - 2 * q + r
        notas.append(numero(taxa / (k + ((p - r) / (2 * curva) if curva else 0))))
    return mais_comum(notas)


def yin(x, taxa, probabilistico=False, quadro=8192):
    par = dict(fmin=F_MIN, fmax=F_MAX, sr=taxa, frame_length=quadro, hop_length=quadro // 4)
    if probabilistico:
        f, sonoro, _ = librosa.pyin(x, **par)
        f = f[sonoro]
    else:
        f = librosa.yin(x, **par)
        v = librosa.feature.rms(y=x, frame_length=quadro, hop_length=quadro // 4)[0][:len(f)]
        f = f[v >= .1 * v.max()]
    return mais_comum(numero(q) for q in f)


def tecnicas(x, taxa):
    return {"pico": maior_pico(x, taxa), "autocorrelacao": autocorrelacao(x, taxa),
            "yin": yin(x, taxa), "pyin": yin(x, taxa, True)}


# --- sinais -----------------------------------------------------------------
def gravacao(a):
    nome, ruido, k = a
    x, taxa = carrega(nome)
    if ruido is not None:
        g = np.random.default_rng([k, ruido + 50, GRAVACOES[nome], len(x)])
        x = x + g.normal(size=len(x)) * np.sqrt((x ** 2).mean() / 10 ** (ruido / 10))
    return dict(teste="gravação", nome=nome, ruido=ruido, taxa=taxa, nota=GRAVACOES[nome],
                arquivo=salva(f"{nome}_{ruido}_{k}", x), **tecnicas(x, taxa))


def sintetiza(nota, amplitudes, duracao):
    t = np.arange(int(duracao * TAXA)) / TAXA
    f = frequencia(nota)
    x = sum(a * np.sin(2 * np.pi * f * (h + 1) * t + h) for h, a in enumerate(amplitudes) if f * (h + 1) < TAXA / 2)
    return x * np.exp(-1.5 * t)


def nota_sintetica(a):
    nota, timbre = a
    x = sintetiza(nota, TIMBRES[timbre], 1.5)
    x *= .3 / np.abs(x).max()
    return dict(teste="síntese", nome=timbre, ruido=None, taxa=TAXA, nota=nota,
                arquivo=salva(f"sintese_{nota}_{list(TIMBRES).index(timbre)}", x), **tecnicas(x, TAXA))


def nota_curta(nota, duracao):
    x = sintetiza(nota, TIMBRES["harmônicos decrescentes"], duracao)
    r = int(.005 * TAXA)  # evita estalos na emenda
    x[:r] *= np.linspace(0, 1, r)
    x[-r:] *= np.linspace(1, 0, r)
    return x


def melodias():
    r = []
    for d in DURACOES:
        for k in range(10):
            g = np.random.default_rng([k, int(d * 1e4)])
            i, notas = 7, [ESCALA_DO[7]]
            while len(notas) < 20:
                j = i + int(g.choice([-3, -2, -1, 1, 2, 3]))
                if 0 <= j < len(ESCALA_DO):
                    i = j
                    notas.append(ESCALA_DO[i])
            x = np.concatenate([nota_curta(n, d) for n in notas]) * .15
            r.append(dict(tipo="melodia", valor=d, passo=d, notas=notas, arquivo=salva(f"melodia_{d}_{k}", x)))
    for p in PAUSAS:
        for k in range(10):
            n = ESCALA_DO[k + 2]
            x = np.concatenate([np.concatenate([nota_curta(n, .5), np.zeros(int(p * TAXA))]) for _ in range(4)]) * .15
            r.append(dict(tipo="repetida", valor=p, passo=.5 + p, notas=[n] * 4, arquivo=salva(f"repetida_{p}_{k}", x)))
    return r


if __name__ == "__main__":
    os.makedirs(SAIDA, exist_ok=True)
    casos = [(b, None, 0) for b in GRAVACOES] + [(b, r, k) for b in GRAVACOES for r in RUIDOS for k in range(SORTEIOS)]
    sinteses = [(n, t) for n in range(PRIMEIRA, ULTIMA + 1) for t in TIMBRES]
    with ProcessPoolExecutor() as e:
        notas = list(e.map(gravacao, casos, chunksize=4)) + list(e.map(nota_sintetica, sinteses, chunksize=8))
    janelas = {j: {b: maior_pico(*carrega(b), j) for b in GRAVACOES} for j in JANELAS}
    with open(os.path.join(SAIDA, "sinais.json"), "w") as f:
        json.dump(dict(notas=notas, janelas=janelas, taxa_melodias=TAXA, melodias=melodias()), f)
