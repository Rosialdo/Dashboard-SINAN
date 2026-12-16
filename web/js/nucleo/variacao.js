/* Texto da variação em relação ao ano anterior, mostrado nos quadros do topo. Sem import: testado no node. */

/** {seta, texto} para a variação ``pct`` (em %); null quando não há variação calculada. */
export function textoVariacao(pct, anoAnterior) {
  if (pct === null || pct === undefined || Number.isNaN(pct)) return null;
  const n = Math.round(pct);
  if (n === 0) return { seta: "", texto: `igual a ${anoAnterior}` };
  const num = new Intl.NumberFormat("pt-BR").format(Math.abs(n));
  return { seta: n > 0 ? "▲" : "▼", texto: `${n > 0 ? "+" : "−"}${num}% em relação a ${anoAnterior}` };
}
