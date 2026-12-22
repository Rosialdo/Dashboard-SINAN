# Plano — ISSUE #49: faixa de semanas incompletas na curva

**Objetivo:** sombrear na curva semanal da Visão geral as semanas que ainda recebem fichas atrasadas, para ninguém
ler a queda do fim da linha como melhora. Hoje só há uma frase sob o título.

**Origem:** item 25 da seção 7.6 de `docs/analise/2026-11-analise-e-roadmap.md`. Modo: local e publicado. Não muda número,
regra epidemiológica, canal endêmico nem alertas.

## Critérios de aceite

1. Faixa sobre as últimas 4 semanas epidemiológicas até a data de referência dos dados, calculada no servidor.
2. Só no ano epidemiológico da data de referência; sem esse ano no período, sem faixa.
3. Respeita o filtro de semanas, inclusive com uma semana só.
4. Legenda "Semanas incompletas" distinta da "Faixa histórica" por mais do que a cor, no claro, no escuro, na imagem
   exportada e na impressão; texto sob o título e "Ver em tabela" explicam as semanas marcadas.
5. Nada novo no site publicado com município escolhido.

## Decisões

- **Quais são as 4 semanas:** a semana (domingo a sábado) que contém a data de referência, mesmo ainda em curso, e as
  3 anteriores. A data de referência é a de `servicos.data_referencia`: a mais antiga entre a última notificação e a
  data dos arquivos. Exemplo: 05/11/2026 está na semana 44, e a faixa vai da 41 à 44. Semanas depois dela não são
  marcadas: ainda não há dado. (O alerta usa a semana de 7 dias antes; aqui é a da própria data.)
- **Virada do ano:** o eixo vai de 1 a 53 e serve a todos os anos, então marcar o fim do eixo por causa do ano anterior
  seria lido como o fim do ano corrente. Ficam só as semanas do ano epidemiológico da data de referência: em 14/01/2026
  (semana 2) a faixa é 1 a 2. Já 02/01/2026 pertence à semana 53 de 2025, e a faixa é 50 a 53 de 2025. "Sobre os dados"
  diz que as últimas semanas do ano anterior também podem estar incompletas nesses dias.
- **Arquivo não baixado para a área:** a data de referência é do agravo inteiro. Se faltam nas UFs do recorte os
  arquivos de notificação da semana dessa data (`semana_coberta`), não há faixa: ali falta o arquivo, não é atraso.
- **Ano já fechado:** a faixa só aparece se o arquivo do ano da data de referência foi gerado até 31 de janeiro do ano
  seguinte (o fim do ano mais as 4 semanas). Gerado depois, ele já recebeu as fichas atrasadas. Vale para quem só baixou
  um ano antigo e para o agravo raro sem notificação nos anos seguintes. Arquivo sem data no inventário: com faixa.
  Exigir o arquivo do ano seguinte apagaria a faixa em janeiro, quando ele ainda não existe e dezembro está incompleto.
- **Ano escondido na tela:** com a faixa histórica, a curva mostra só o último ano do período. Se a faixa é de outro ano
  (02/01/2026 com período até 2026), ela só aparece com "Mostrar anos anteriores" marcado. Ano sem nenhum caso não
  tem faixa se só há linhas de outros anos na tela, porque o sombreado pareceria ser delas.
- **API:** `/api/visao` ganha `semanas_incompletas`: `{"ano": 2026, "semanas": [41, 42, 43, 44]}` ou `null`; sempre `null`
  no recorte restrito.
- **Desenho:** retângulo do Plotly (`layout.shapes`) de alto a baixo do gráfico, de meia semana antes a meia depois,
  atrás das linhas, com contorno pontilhado; a faixa histórica é cinza, sem contorno, e acompanha os valores. Não é uma
  série, para não virar coluna da tabela nem mexer no eixo. Cor nova em `tema.css` (clara e escura).
- **Imagem exportada:** o retângulo leva nome e `showlegend`, e `salvarImagem` liga a legenda também quando há retângulo
  com legenda (com uma linha só, hoje a imagem sai sem legenda).
  O nome leva o ano, porque a imagem não traz o texto da tela: "Semanas incompletas (2026)".
- **Tabela:** cabe no mecanismo existente (`rotulo`): "44 (incompleta em 2026)". A semana em curso sem casos aparece com
  traço, não com zero.
- **Texto:** com faixa, a frase genérica dá lugar a "Semanas sombreadas (41 a 44 de 2026): …"; sem faixa, a frase fica.

## Arquivos

| Arquivo | Mudança |
|---|---|
| `sinan/api/servicos.py` | `SEMANAS_INCOMPLETAS = 4`, `semanas_incompletas(f, area) -> dict \| None` |
| `sinan/api/rotas/painel.py` | campo `semanas_incompletas` em `/api/visao` |
| `web/js/paginas/visao.js` | retângulo, legenda, texto, tabela |
| `web/js/componentes/graficos.js` | legenda da imagem exportada |
| `web/css/base/tema.css`, `web/css/componentes/graficos.css` | cor e amostra da legenda |
| `web/js/paginas/sobre.js`, `README.md` | a regra em texto simples |
| `tests/test_semanas_incompletas.py` | novo: cálculo, API e tela |

## Tarefas (teste primeiro, falha, implementa, passa, `uv run pytest` + `uv run ruff check .`, commit)

1. **Cálculo e API.** Meio do ano; última semana de domingo a sábado; virada (semanas 1 e 2); semana 53; ano fora do
   período; filtro de semanas que corta, que deixa uma e que não deixa nenhuma; sem dados; ano não baixado na área.
   `/api/visao` local, publicado sem município (igual ao local) e com município (`null`).
2. **Tela.** No navegador de verdade: retângulo na posição certa, legenda, texto e tabela; some fora do ano; uma semana
   só; ano escondido; tema escuro; imagem exportada com a legenda; site publicado com município sem faixa.
3. **Textos.** "Sobre os dados" e README.
4. **Conferência** na tela: local e publicado, claro e escuro, 1366 px e 390 px, imagem exportada e impressão.

## Riscos

- 4 semanas é uma regra fixa: agravos com digitação mais lenta continuam incompletos antes da faixa. O texto diz
  "costumam", e "Sobre os dados" avisa que semanas anteriores também podem mudar.
- Uma data de notificação errada no futuro desloca a data de referência; a data dos arquivos já limita isso.
- O texto maior sob o título pode empurrar a curva: coberto por `test_curva_aparece_na_primeira_tela`.

## Fora do escopo

- Estimar os casos que ainda vão chegar, atraso calculado por agravo, faixa nos gráficos de mês e de ano.
