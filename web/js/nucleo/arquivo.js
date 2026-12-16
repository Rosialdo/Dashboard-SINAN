/* Nomes dos arquivos que o painel baixa ou salva. Sem import: os testes rodam este arquivo sozinho no node. */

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
