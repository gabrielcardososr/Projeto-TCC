"""Passo 3 dos testes da monografia: mostra as tabelas de resultados."""
import json
import math
import os

d = json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "saida", "resultados.json")))
TECNICAS = ("pico", "interface", "sem_correcao", "autocorrelacao", "yin", "pyin")


def conta(casos, t):
    casos = [r for r in casos if t in r]
    certas = sum(r[t] == r["nota"] for r in casos)
    oitava = sum(r[t] != r["nota"] and r[t] > 0 and (r[t] - r["nota"]) % 12 == 0 for r in casos)
    return f"{certas}/{oitava}/{len(casos) - certas - oitava}" if casos else "-"


print("Corretas / outra oitava / erradas\n")
for ruido in (None, 20, 10, 0, -10):
    casos = [r for r in d["notas"] if r["teste"] == "gravação" and r["ruido"] == ruido]
    print("Ruído", ruido, len(casos), {t: conta(casos, t) for t in TECNICAS})
for timbre in dict.fromkeys(r["nome"] for r in d["notas"] if r["teste"] == "síntese"):
    casos = [r for r in d["notas"] if r["nome"] == timbre]
    print("Timbre", timbre, len(casos), {t: conta(casos, t) for t in TECNICAS})
nota = {r["nome"]: r["nota"] for r in d["notas"]}
for k in ("janelas", "janelas_interface"):
    print(k, {j: sum(v == nota[b] for b, v in m.items()) for j, m in d[k].items()})
for tipo in ("melodia", "repetida"):
    for v in dict.fromkeys(m["valor"] for m in d["melodias"] if m["tipo"] == tipo):
        ms = [m for m in d["melodias"] if m["tipo"] == tipo and m["valor"] == v]
        e = [x for m in ms for x in m["diferencas"]]
        print(tipo, v, "notas", sum(len(m["notas"]) for m in ms), "encontradas", len(e), "mostradas", sum(m["quantidade"] for m in ms),
              "diferença média do início (ms)", round(1000 * sum(e) / len(e)) if e else "-")
for r in d["notas"]:
    if r["teste"] == "gravação" and r["ruido"] is None:
        ideal = 440 * 2 ** ((r["interface"] - 69) / 12)
        print(r["nome"], [r[t] for t in TECNICAS], f"{r['frequencia']:.1f} Hz", f"{1200 * math.log2(r['frequencia'] / ideal):+.0f} cents")
print("Tempo de análise da interface:", {k: round(v, 1) for k, v in d["tempo"].items()})
