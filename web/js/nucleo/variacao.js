/* Texto da variação em relação ao ano anterior, mostrado nos quadros do topo. Sem import: testado no node. */

/** {seta, texto} para a variação ``pct`` (em %); null quando não há variação calculada. */
export function textoVariacao(pct, anoAnterior) {
  if (pct === null || pct === undefined || Number.isNaN(pct)) return null;
  const n = Math.sign(pct) * Math.round(Math.abs(pct)); // simétrico: -0,5 vira -1, como 0,5 vira 1
  if (n === 0) return { seta: "", texto: `igual a ${anoAnterior}` };
  const num = new Intl.NumberFormat("pt-BR").format(Math.abs(n));
  return { seta: n > 0 ? "▲" : "▼", texto: `${n > 0 ? "+" : "−"}${num}% em relação a ${anoAnterior}` };
}

/** Dica do mouse: quais semanas foram comparadas e o aviso de atraso (vale também para o ano recém-fechado).
    Com o filtro de semanas (``intervalo``), as semanas são do início dos sintomas e o corte é pela notificação. */
export function dicaVariacao(v) {
  const anos = `de ${v.ano} e de ${v.ano_anterior}`;
  let periodo;
  if (v.intervalo) {
    const ini = v.semana_ini, sem = ini === v.semana ? `da semana epidemiológica ${ini}` : `das semanas epidemiológicas ${ini} a ${v.semana}`;
    const ate = v.semana_corte === 53 ? "" : `, notificadas até a semana ${v.semana_corte}`;
    periodo = `Fichas ${sem} (pelo início dos sintomas)${ate} ${anos}`;
  } else {
    periodo = v.semana === 53 ? `Ano inteiro de ${v.ano} comparado com ${v.ano_anterior}`
      : `Fichas notificadas nas semanas epidemiológicas 1 a ${v.semana} ${anos}`;
  }
  return `${periodo}, só na área dos arquivos baixados. As últimas semanas ainda recebem notificações `
    + "e muitos casos ainda não foram classificados: uma queda pode ser só atraso.";
}
