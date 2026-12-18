/* Tabela com os números de um gráfico do Plotly ("Ver em tabela"), para leitor de tela e para conferir valores.
   Sem nenhum import: tests/test_tabela_grafico_js.py roda este arquivo sozinho no node. */

/** Uma linha por categoria (semana, ano, faixa etária) e uma coluna por série com nome.
    Trace sem ``name`` (o limite invisível da faixa) fica de fora; ``customdata`` vence o eixo (pirâmide, faixa em texto);
    valor que falta vira null, para a tela mostrar "sem dado" e não zero. Com ``zeros`` (contagens que só vêm
    quando há casos, como as semanas), o que falta até a última categoria da série vale 0 e só o fim fica null. */
export function dadosDaTabela(traces, { zeros = false } = {}) {
  const comNome = traces.filter((t) => t.name);
  const eixos = comNome.map((t) => t.orientation === "h" ? { cat: t.y, val: t.x } : { cat: t.x, val: t.y });
  let categorias = [...new Set(eixos.flatMap((e) => e.cat || []))];
  if (categorias.length && categorias.every((c) => typeof c === "number")) {
    categorias.sort((a, b) => a - b);
    // contagens que só vêm quando há casos: as semanas do meio existem, com zero, mesmo sem outra série que as traga
    // (semanas epidemiológicas: começa na 1, que também pode ter tido zero casos)
    const ini = Math.min(1, categorias[0]);
    if (zeros) categorias = Array.from({ length: categorias.at(-1) - ini + 1 }, (_, i) => ini + i);
  }
  const series = comNome.map((t, i) => {
    const { cat = [], val = [] } = eixos[i];
    const valor = new Map(cat.map((c, j) => [c, (t.customdata || val)[j] ?? null]));
    const ultima = zeros ? Math.max(-1, ...cat.map((c) => categorias.indexOf(c))) : -1;
    return { nome: t.name, valores: categorias.map((c, k) => valor.has(c) ? valor.get(c) : k < ultima ? 0 : null) };
  });
  return { categorias, series };
}
