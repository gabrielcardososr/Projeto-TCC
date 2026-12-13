# Transcrição automática de partituras monofônicas

![Python](https://img.shields.io/badge/Python-informational?style=flat-square) ![Java](https://img.shields.io/badge/Java-informational?style=flat-square) ![NumPy](https://img.shields.io/badge/NumPy-informational?style=flat-square) ![SciPy](https://img.shields.io/badge/SciPy-informational?style=flat-square)

Trabalho de Conclusão do **Curso Técnico em Informática** (E.E. Profa. Hilda de Souza Ferreira, 2019).

## Sobre
Protótipo que recebe a gravação de uma melodia de uma nota por vez (monofônica), identifica a frequência de cada nota com **Transformada Rápida de Fourier (FFT)** e gera a escrita musical correspondente, automatizando parte da transcrição de partituras.

## Estrutura
- `audio.py`: leitura do arquivo WAV
- `FrequencyAnalysis.py`: análise de frequência com FFT
- `WriteFrequency.py` / `NoteFrequency.java`: conversão de frequência em nota
- `audios/`: gravações usadas nos testes
- `TCC - Curso Técnico.pdf`: monografia com a ideia e os resultados

## Como executar
```bash
pip install numpy scipy matplotlib
python Main.py audios/escala_sol.wav
```

---

Feito por **Gabriel Cardoso** · [LinkedIn](https://www.linkedin.com/in/gabriel-cardoso-b970a71a2)

