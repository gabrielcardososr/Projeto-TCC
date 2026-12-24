# Reconhecimento de notas musicais em áudio

![Python](https://img.shields.io/badge/Python-informational?style=flat-square) ![Java](https://img.shields.io/badge/Java-informational?style=flat-square) ![NumPy](https://img.shields.io/badge/NumPy-informational?style=flat-square) ![SciPy](https://img.shields.io/badge/SciPy-informational?style=flat-square)

Protótipo que lê a gravação de uma melodia tocada uma nota por vez (monofônica) e identifica as notas usando a **Transformada Rápida de Fourier (FFT)**. É o primeiro passo para transcrever música em partitura automaticamente.

Trabalho de Conclusão do **Curso Técnico em Informática** (E.E. Profa. Hilda de Souza Ferreira, Campo Grande, MS, 2019). A [monografia](TCC%20-%20Curso%20T%C3%A9cnico.pdf) está em edição revisada, com a interface no navegador, os novos resultados e a comparação com trabalhos semelhantes.

## Testar no navegador

![Página mostrando a nota identificada e a sequência de notas na pauta](docs/interface.png)

Baixe o arquivo [`index.html`](index.html) e abra com dois cliques no Chrome, no Edge ou no Firefox. Não precisa instalar nada. Você pode:

- **gravar** pelo microfone, vendo a nota enquanto toca;
- **enviar um áudio** em WAV, MP3 ou outro formato que o navegador abra.

A página mostra a nota, a frequência, a afinação e a sequência de notas na pauta. O áudio é analisado no próprio navegador e não é enviado para nenhum servidor.

A análise foi reescrita em JavaScript a partir da mesma ideia, a FFT, com um passo a mais: ela verifica se o pico encontrado é um harmônico de uma nota mais grave. Com isso, acerta nota e oitava em 14 das 15 gravações de uma nota só, contra 9 do protótipo original.

## Como funciona o protótipo original

```mermaid
flowchart LR
    A[Áudio WAV] --> B[Python: divide em janelas]
    B --> C[FFT: frequência de maior amplitude]
    C --> D[frequencias.csv]
    D --> E[Java: nota e oitava]
```

1. O Python lê o arquivo WAV, junta os canais e divide o sinal em janelas de tempo.
2. Em cada janela, a FFT mostra qual frequência tem a maior amplitude.
3. As frequências são gravadas em `frequencias.csv`, que liga as duas linguagens.
4. O Java calcula a nota mais próxima de cada frequência, pela distância em semitons até o Lá de 440 Hz, e mostra o nome e a oitava.

## Como executar o protótipo original

Requisitos: Python 3 e Java (JDK) 8 ou superior.

```bash
pip install -r requirements.txt
javac -encoding UTF-8 *.java

python Main.py audios/sol196.wav 0.5
java Main
```

O segundo parâmetro do Python é o tamanho da janela em segundos. Se for omitido, vale 0,5.

Saída do exemplo, uma linha por janela:

| Janela | Frequência | Nota |
|---|---|---|
| 1 | 54 Hz | Lá 2 (início da gravação, antes de a nota se firmar) |
| 2 a 5 | 196 Hz | Sol 4 |

A numeração das oitavas segue a monografia, em que o Lá de 440 Hz é o "Lá 5". Na notação científica, ele é o Lá 4.

## Resultados do protótipo original

O repositório tem 15 gravações de uma nota só, com a nota e a frequência no nome do arquivo. Com janela de 0,5 s, a nota que mais aparece em cada uma foi:

| Resultado | Gravações |
|---|---|
| Nota e oitava corretas | 9 |
| Nota correta, uma oitava acima | 5 |
| Nota errada | 1 |

## Limitações do protótipo original

- **Não gera a partitura.** Ele mostra os nomes das notas; a página do navegador desenha a altura delas na pauta, mas sem as durações.
- **Pode errar a oitava.** Quando um harmônico soa mais forte que a nota fundamental, a FFT aponta o harmônico.
- **Não mede a duração das notas.** Cada linha da saída é uma janela, não uma nota.
- **Resolução depende da janela.** Com 0,5 s, a precisão é de 2 Hz, pouco para separar as notas mais graves.
- **`audios/escala_sol.wav` está incompleto** e não abre nas versões atuais do SciPy.

## Estrutura

| Arquivo | Função |
|---|---|
| `Main.py` | Divide o áudio em janelas e coordena a análise |
| `audio.py` | Lê o arquivo WAV |
| `FrequencyAnalysis.py` | Aplica a FFT e encontra a frequência dominante |
| `WriteFrequency.py` | Grava as frequências em CSV |
| `Main.java` | Inicia o reconhecimento das notas |
| `ReadFrequency.java` | Lê o CSV |
| `NoteFrequency.java` | Converte frequência em nota e oitava |
| `index.html` | Página para gravar ou enviar um áudio e ver as notas |
| `audios/` | Gravações usadas nos testes |
| `testes/` | Programas que repetem os testes da monografia |

Para repetir os testes, é preciso ter também o Node.js:

```
pip install -r requirements.txt librosa
python testes/gera_sinais.py
node testes/interface.js
python testes/resumo.py
```

## Autores

Feito por **Gabriel Cardoso** ([LinkedIn](https://www.linkedin.com/in/gabrielcardososr/) · [portfólio](https://gabrielcardososr.vercel.app)) e **Alexandre Bittencourt Jordão Filho**, com orientação do Prof. Lucas Akayama Vilhagra.
