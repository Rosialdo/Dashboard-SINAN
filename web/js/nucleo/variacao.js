/* Texto da variação em relação ao ano anterior, mostrado nos quadros do topo. Sem import: testado no node. */

/** {seta, texto} para a variação ``pct`` (em %); null quando não há variação calculada. */
export function textoVariacao(pct, anoAnterior) {
  if (pct === null || pct === undefined || Number.isNaN(pct)) return null;
  const n = Math.sign(pct) * Math.round(Math.abs(pct)); // simétrico: -0,5 vira -1, como 0,5 vira 1
  if (n === 0) return { seta: "", texto: `igual a ${anoAnterior}` };
  const num = new Intl.NumberFormat("pt-BR").format(Math.abs(n));
  return { seta: n > 0 ? "▲" : "▼", texto: `${n > 0 ? "+" : "−"}${num}% em relação a ${anoAnterior}` };
}

/** Dica do mouse: quais semanas foram comparadas e o aviso de atraso (vale também para o ano recém-fechado). */
export function dicaVariacao(v) {
  const ini = v.semana_ini ?? 1;
  const periodo = v.semana === 53 && ini === 1
    ? `Ano inteiro de ${v.ano} comparado com ${v.ano_anterior}`
    : `Fichas notificadas nas semanas epidemiológicas ${ini} a ${v.semana} de ${v.ano} e de ${v.ano_anterior}`;
  return `${periodo}, só na área dos arquivos baixados. As últimas semanas ainda recebem notificações `
    + "e muitos casos ainda não foram classificados: uma queda pode ser só atraso.";
}
