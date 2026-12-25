/* Nomes e textos dos arquivos que o painel baixa ou salva. Sem import: os testes rodam este arquivo sozinho no node. */

/** Nome do arquivo no cabeçalho ``Content-Disposition`` do servidor (``filename="..."``); sem ele, ``padrao``. */
export function nomeDoAnexo(cabecalho, padrao) {
  const m = /filename="([^"]+)"/.exec(cabecalho || "");
  return m ? m[1] : padrao;
}

/** Nome do PNG de um gráfico: título e recorte sem acentos, separados por hífen ("casos-por-semana-...png"). */
export function nomeDaImagem(titulo, recorte) {
  const base = `${titulo} ${recorte}`.normalize("NFD").replace(/\p{M}/gu, "").toLowerCase()
    .replace(/[^a-z0-9]+/g, "-").replace(/^-+|-+$/g, "").slice(0, 120).replace(/-+$/, "");
  return `${base || "grafico"}.png`;
}

/** Quebra ``texto`` em linhas de até ``max`` caracteres, entre palavras (o título do Plotly não quebra sozinho).
 *  Uma palavra maior que ``max`` fica sozinha na linha. */
export function quebrarLinhas(texto, max) {
  const linhas = [];
  for (const palavra of texto.split(/\s+/).filter(Boolean)) {
    const ultima = linhas.at(-1);
    if (ultima !== undefined && ultima.length + 1 + palavra.length <= max) linhas[linhas.length - 1] = `${ultima} ${palavra}`;
    else linhas.push(palavra);
  }
  return linhas;
}
