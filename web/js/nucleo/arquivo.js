/* Nomes dos arquivos que o painel baixa ou salva. Sem import: os testes rodam este arquivo sozinho no node. */

/** Nome do arquivo no cabeçalho ``Content-Disposition`` do servidor (``filename="..."``); sem ele, ``padrao``. */
export function nomeDoAnexo(cabecalho, padrao) {
  const m = /filename="([^"]+)"/.exec(cabecalho || "");
  return m ? m[1] : padrao;
}
