// Passo 2 dos testes da monografia: roda, sem o navegador, a mesma análise do index.html.
const fs = require("fs"), path = require("path");
const pasta = path.join(__dirname, "saida");
const html = fs.readFileSync(path.join(__dirname, "..", "index.html"), "utf8");
const codigo = html.slice(html.indexOf("<script>") + 8, html.indexOf("const $ ="));

function monta(trocas = []) {
  let c = codigo;
  for (const [de, para] of trocas) {
    if (!c.includes(de)) throw new Error("Trecho não encontrado no index.html: " + de);
    c = c.replace(de, para);
  }
  return new Function(c + "; return { analisa, notaPrincipal };")();
}
function le(arquivo) {
  const b = fs.readFileSync(arquivo);
  return new Float32Array(b.buffer.slice(b.byteOffset, b.byteOffset + b.length));
}
function identifica(versao, sinal, taxa) {
  const notas = versao.analisa(sinal, taxa);
  return notas.length ? versao.notaPrincipal(notas) : { numero: -1, frequencia: 0 };
}

const dados = JSON.parse(fs.readFileSync(path.join(pasta, "sinais.json")));
const interfaceWeb = monta();
const semCorrecao = monta([["div <= 5", "div <= 1"]]);
let gasto = 0, audio = 0;

for (const r of dados.notas) {
  const x = le(r.arquivo);
  const t = process.hrtime.bigint();
  const n = identifica(interfaceWeb, x, r.taxa);
  gasto += Number(process.hrtime.bigint() - t) / 1e9;
  audio += x.length / r.taxa;
  r.interface = n.numero;
  r.frequencia = n.frequencia;
  if (r.ruido === null) r.sem_correcao = identifica(semCorrecao, x, r.taxa).numero;
}

dados.janelas_interface = {};
for (const j of Object.keys(dados.janelas)) {
  const v = monta([["JANELA = 0.25", "JANELA = " + j], ["PASSO = 0.125", "PASSO = " + j / 2], ["TAMANHO_FFT = 32768", "TAMANHO_FFT = 65536"]]);
  dados.janelas_interface[j] = {};
  for (const r of dados.notas) {
    if (r.teste === "gravação" && r.ruido === null) dados.janelas_interface[j][r.nome] = identifica(v, le(r.arquivo), r.taxa).numero;
  }
}

// uma nota da melodia é encontrada se houver outra de mesma altura com início a menos de 0,13 s
for (const m of dados.melodias) {
  const achadas = interfaceWeb.analisa(le(m.arquivo), dados.taxa_melodias);
  const usadas = new Set();
  m.diferencas = [];
  m.notas.forEach((n, k) => {
    let melhor = -1, menor = 0.13;
    achadas.forEach((q, j) => {
      const e = Math.abs(q.inicio - k * m.passo);
      if (!usadas.has(j) && q.numero === n && e < menor) { menor = e; melhor = j; }
    });
    if (melhor >= 0) { usadas.add(melhor); m.diferencas.push(achadas[melhor].inicio - k * m.passo); }
  });
  m.quantidade = achadas.length;
}
dados.tempo = { gasto, audio };
fs.writeFileSync(path.join(pasta, "resultados.json"), JSON.stringify(dados));
