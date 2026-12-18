/* Tabela com os números de um gráfico do Plotly ("Ver em tabela"), para leitor de tela e para conferir valores.
   Sem nenhum import: tests/test_tabela_grafico_js.py roda este arquivo sozinho no node. */

/** Uma linha por categoria (semana, ano, faixa etária) e uma coluna por série com nome.
    Trace sem ``name`` (o limite invisível da faixa) fica de fora; ``customdata`` vence o eixo (pirâmide, faixa em texto);
    valor que falta vira null, para a tela mostrar "sem dado" e não zero. */
export function dadosDaTabela(traces) {
  const comNome = traces.filter((t) => t.name);
  const eixos = comNome.map((t) => t.orientation === "h" ? { cat: t.y, val: t.x } : { cat: t.x, val: t.y });
  let categorias = [...new Set(eixos.flatMap((e) => e.cat || []))];
  if (categorias.length && categorias.every((c) => typeof c === "number")) categorias.sort((a, b) => a - b);
  const series = comNome.map((t, i) => {
    const { cat = [], val = [] } = eixos[i];
    const valor = new Map(cat.map((c, j) => [c, (t.customdata || val)[j] ?? null]));
    return { nome: t.name, valores: categorias.map((c) => valor.has(c) ? valor.get(c) : null) };
  });
  return { categorias, series };
}
