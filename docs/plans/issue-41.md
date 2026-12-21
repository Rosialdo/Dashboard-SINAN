# Plano — ISSUE #41 (N20): filtro por semanas epidemiológicas

**Objetivo:** escolher um intervalo de semanas epidemiológicas (ex.: semanas 1 a 20) além dos anos,
para comparar "até a semana X" como nos boletins.

**Ficha:** N20 em `docs/analise/2026-11-analise-e-roadmap.md`. Modo: local e publicado. Não muda regra
epidemiológica: a semana (`sem_epi`, `ano_epi`) já é calculada em `processar.py`.

## Decisões

- `consultas.Filtro` ganha `sem_ini: int | None = None` e `sem_fim: int | None = None`, **no fim** do
  dataclass (construções posicionais existentes continuam valendo). Os dois juntos ou nenhum.
- `Filtro.where()` (dono da montagem do WHERE comum) acrescenta, com o filtro ativo,
  `sem_epi BETWEEN ? AND ? AND ano_epi = ano` (parâmetros `?`). O `ano_epi = ano` evita contar como
  "semana 1 de 2024" a ficha notificada em 2024 que é da semana 1 de 2025 (virada do ano) e como "semana 52
  de 2024" a da semana 52 de 2023 notificada em janeiro. Assim cada ano conta igual escolhido sozinho ou num
  período, e a variação sobre o ano anterior não muda por abrir o filtro para os dois anos. Como toda
  consulta usa `where()`, visão, curva, mês, ano, mapa, perfil, outras variáveis, tabela, exportação e
  qualidade passam a respeitar o filtro sem mudar cada função.
- API (`sinan/api/filtros.py::contexto`): parâmetros `semini` e `semfim` no **fim** da assinatura,
  inteiros de 1 a 53 (fora disso o FastAPI responde 400 em português). Só um dos dois: o outro vira 1 ou
  53; invertidos: troca; 1 a 53: sem filtro (o ano inteiro).
- **Modo publicado: o filtro de semanas não vale.** Com uma semana só, a tabela do mapa mostraria os casos
  da semana em cada município, o número que a regra D7 esconde, e com município escolhido os indicadores
  dariam a contagem semanal ou mensal que já é ocultada por ser pequena demais. Por isso `contexto()`
  descarta `semini/semfim` quando `app.state.publico` e a interface esconde as semanas quando
  `meta.publico`. Fica como decisão do grupo se vale liberar um intervalo mínimo no publicado.
- O que é sobre a **semana de referência** (a última encerrada) não usa o intervalo para calcular, só para
  saber se a semana está dentro do recorte:
  - canal endêmico: a faixa histórica é calculada sem o filtro de semanas (os anos epidêmicos continuam
    sendo escolhidos pelo total do ano, regra do canal) e só as semanas do intervalo são devolvidas;
  - alerta por município (mapa): semana de referência fora do intervalo devolve sem alerta, com o motivo
    novo `fora_das_semanas` e o texto "a última semana considerada é a semana X de AAAA, fora das semanas
    escolhidas."; dentro, o cálculo é feito sem o filtro de semanas;
  - "Exige atenção": o intervalo de semanas não vale (como anos e contagem): zerado no cálculo de cada
    item (`atencao_item`) e na chave do cache;
  - variação sobre o ano anterior: usa o filtro nos dois anos (mesmas semanas) e a semana informada passa a
    ser no máximo o `sem_fim`. A resposta traz `intervalo` e `semana_corte` (até que semana vai o corte
    pela notificação; 53 é o ano inteiro), e a dica diz "Fichas das semanas epidemiológicas 10 a 15 (pelo
    início dos sintomas), notificadas até a semana 20 de 2024 e de 2023".
- `semanas_encerradas` limita cada ano ao `sem_fim`, e a tabela "Ver em tabela" da curva começa no
  `sem_ini` (opção `inicio` em `dadosDaTabela`), para semana fora do intervalo não aparecer como zero.
- Incidência e população não mudam: com semanas, a incidência é a acumulada no intervalo sobre a
  população do ano (como nos boletins).
- Interface: em "Mais filtros", o grupo "Semanas epidemiológicas" com "Da semana" e "Até a semana" (1 a 53),
  contado no selo de filtros a mais e zerado por "Limpar estes filtros". (No menu "Período", o menu ficava
  alto demais e cobria o botão "Mais filtros" na tela estreita.) O botão do período mostra
  "2024, semanas 1 a 20"; `periodoTexto()` (títulos, imagem, impressão) também. Estado
  `estado.f.semini/semfim` (null = ano inteiro), normalizado em `normalizarFiltros()`, enviado por
  `query()` só quando ativo, e no link da página (`nucleo/link.js`: chaves `semini`, `semfim`). Eixo da
  curva semanal mostra só o intervalo; com uma semana só, as séries viram pontos e a faixa histórica uma
  barra de q1 a q3, e abaixo de 12 semanas o eixo mostra todas. O gráfico por mês avisa que o primeiro e o
  último mês podem estar incompletos.
- Exportação: com semanas, o nome do arquivo ganha `_sem{ini}-{fim}` e o cabeçalho da incidência no CSV
  por município usa o mesmo texto da tela (`por 100 mil hab., média por ano das semanas 1 a 20` com
  vários anos).

## Tarefas (TDD: teste primeiro, falha, implementa, passa, `uv run pytest` + `uv run ruff check .`, commit)

1. **Consultas** — `tests/test_consultas.py`: `where()` com e sem semanas (SQL e parâmetros);
   construção posicional antiga igual; na amostra ACBI 2006, `total_registros` com semanas 1–10 é igual à
   contagem de `sem_epi` 1–10 com `ano_epi` 2006, e `por_semana` só traz semanas 1–10.
   Implementa em `sinan/consultas.py`. Commit.
2. **API** — `tests/test_api.py`: `/api/visao?semini=1&semfim=10` traz só semanas 1–10 e menos
   notificações que sem filtro; `semini=60` responde 400 com `{"erro": ...}`; só `semfim` vira 1..N;
   invertidos trocam; 1..53 = sem filtro (mesmo resultado que sem parâmetro). Serviços: canal endêmico
   recorta às semanas e calcula a faixa sem elas; alerta fora das semanas devolve vazio; atenção ignora
   semanas. Implementa em `sinan/api/filtros.py`, `sinan/api/servicos.py`, `sinan/api/rotas/painel.py`.
   Commit.
3. **Interface** — `tests/test_link_js.py`: ida e volta com `semini/semfim`; valores fora de 1..53 ou não
   numéricos ficam null. `tests/test_tabela_grafico_js.py`: `inicio` corta as semanas anteriores.
   Implementa em `web/js/nucleo/link.js`, `nucleo/estado.js`, `nucleo/filtros.js`,
   `componentes/filtros.js`, `nucleo/tabela-grafico.js`, `componentes/graficos.js`,
   `paginas/visao.js`, `paginas/mapa.js`. Abre a tela no navegador (captura sem janela). Commit.
4. **Documentação** — README/"Sobre os dados" se citarem os filtros. Commit.

## Riscos

- Fichas sem `sem_epi` (sem data válida) saem da contagem quando o filtro está ativo. Esperado.
- Ficha atrasada (semana de 2024 notificada em 2025) continua contando pelo ano de notificação, como hoje;
  com semanas, ela não entra nem em 2024 (o arquivo é de 2025) nem em 2025 (a semana é de 2024). Por isso
  "semanas 1 a 52" pode dar um pouco menos que o ano inteiro além da semana 53. Fica documentado.
- Sobreposição com #40 em `contexto()` e nos dois `filtros.js`, e com #42 que usará estes campos:
  edições aditivas e no fim dos blocos.

## Fora do escopo

- Clicar numa semana do gráfico para filtrar (#42).
- Semanas diferentes por ano, ou intervalo que atravessa a virada (ex.: semana 40 a 10).
