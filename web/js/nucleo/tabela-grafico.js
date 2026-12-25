/* Tabela com os números de um gráfico do Plotly ("Ver em tabela"), para leitor de tela e para conferir valores.
   Sem nenhum import: tests/test_tabela_grafico_js.py roda este arquivo sozinho no node. */

/** Uma linha por categoria (semana, ano, faixa etária) e uma coluna por série com nome.
    Trace sem ``name`` (o limite invisível da faixa) fica de fora; ``customdata`` vence o eixo (pirâmide, faixa em texto);
    valor que falta vira null, para a tela mostrar "sem dado" e não zero.
    ``limites`` ({nome da série: última categoria completa}) é para contagens que só vêm quando há casos, como as
    semanas: as categorias vão de 1 até o maior limite, e o que falta numa série vale 0 até o limite dela e null depois.
    Série sem limite (faixa histórica, ano sem os arquivos baixados) continua com null onde falta.
    ``inicio`` é a primeira categoria com limites (filtro de semanas: antes dela é fora do recorte, não zero). */
export function dadosDaTabela(traces, { limites = null, inicio = 1 } = {}) {
  const comNome = traces.filter((t) => t.name);
  const eixos = comNome.map((t) => t.orientation === "h" ? { cat: t.y, val: t.x } : { cat: t.x, val: t.y });
  let categorias = [...new Set(eixos.flatMap((e) => e.cat || []))];
  if (categorias.length && categorias.every((c) => typeof c === "number")) {
    categorias.sort((a, b) => a - b);
    if (limites) {
      const ini = Math.min(inicio, categorias[0]), fim = Math.max(categorias.at(-1), ...Object.values(limites));
      categorias = Array.from({ length: fim - ini + 1 }, (_, i) => ini + i);
    }
  }
  const series = comNome.map((t, i) => {
    const { cat = [], val = [] } = eixos[i];
    const valor = new Map(cat.map((c, j) => [c, (t.customdata || val)[j] ?? null]));
    const limite = limites?.[t.name] ?? -Infinity;
    return { nome: t.name, valores: categorias.map((c) => valor.has(c) ? valor.get(c) : c <= limite ? 0 : null) };
  });
  return { categorias, series };
}
