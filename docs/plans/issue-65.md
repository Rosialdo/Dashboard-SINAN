# Plano — ISSUE #65: layout da tabela e do painel lateral do mapa em telas de notebook

**Objetivo:** na tela "Mapa e municípios", ver todas as colunas da tabela em 1366 px e os quatro indicadores do painel
lateral bem arrumados. Só aparência: nenhum número, regra, rota ou exportação muda.

**Medido antes (dengue em Roraima, 1366 px):** a tabela pede 1876 px e o quadro tem 994. Além da "Suavizada", citada na
issue, pesam a coluna da semana (593 px, texto do alerta numa linha só) e a "Regional de saúde", mais nova que a issue.
No painel, "Óbitos" fica sozinho na segunda linha e a unidade quebra em três.

## Critérios de aceite

1. Em 1366 px a tabela mostra todas as colunas sem rolagem horizontal; rolagem só em telas realmente estreitas.
2. Com quatro indicadores, o painel lateral fica em 2 × 2, sem item sozinho; com dois ou três, uma linha só.
3. Conferido nos temas claro e escuro e no celular; `@media` no arquivo do elemento.

## Decisões

- **Tabela:** títulos e textos quebram linha e as margens das células diminuem, só em `#tab-mun`; a unidade vai para uma
  segunda linha menor do título, no mesmo texto (o nome lido pelo leitor de tela não muda). A seta da ordenação passa
  para antes da unidade, para não cair numa terceira linha. Onde ainda há rolagem (tablet), a coluna do alerta tem
  largura mínima, para o texto não ficar com uma palavra por linha.
- **Só na tela** (`@media screen`): a impressão já quebra linha e tem margens próprias em `impressao.css`.
- **Painel:** `:has()` escolhe 2 × 2 quando existe o quarto indicador. O JavaScript do painel não muda. Os números de
  uma mesma linha ficam na mesma altura, mesmo quando só um dos nomes quebra.
- **Três indicadores** (total da área e site publicado sem município no filtro; incluído depois da revisão): margens e
  unidade menores, para ela caber em duas linhas, e `subgrid` para os números ficarem na mesma altura sem reservar
  espaço onde o nome cabe em uma linha.
- As classes comuns (`.tabela-wrap`, `th`, `td`, `.botao-ord`) ficam como estão: outras telas usam. `.mini-kpis` só existe
  no mapa.

## Arquivos

| Arquivo | Mudança |
|---|---|
| `web/js/paginas/mapa.js` | unidade do título num `<span>` |
| `web/css/paginas/mapa.css` | regras da tabela e do painel |
| `tests/test_mapa_layout_navegador.py` | testes novos, com fichas inventadas |
| `tests/test_interface.py` | a regra de quebra de linha deixa de ser só do celular |

## Tarefas (teste primeiro; `uv run pytest` e `uv run ruff check .` antes de cada commit)

1. **Testes no navegador**, vistos falhar: largura da tabela em 1366 px e posição dos quatro indicadores. De proteção: dois
   e três indicadores numa linha, nome dos títulos, ordenação e impressão.
2. **Tabela e painel.**
3. **Conferência na tela:** claro e escuro, de 1920 a 320 px, local e publicado, com filtro de sexo e por semanas.

## Riscos

- Linhas mais altas na tabela, porque o texto do alerta passa a ocupar duas ou mais linhas.
- `mapa.js` também pode mudar na #53: a alteração aqui fica em uma linha.

## Fora do escopo

Encurtar o texto do alerta, tirar colunas, mudar a tabela de outras telas.
