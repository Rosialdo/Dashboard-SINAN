# Plano — ISSUE #43 (N26): óbitos em investigação e incidência por sexo e idade

**Objetivo:** mostrar os óbitos em investigação e calcular a incidência também com filtro de sexo ou de
faixa etária, sem mostrar óbitos em investigação no recorte por município do site publicado.

**Arquitetura:** a regra do óbito em investigação fica em `sinan/processar.py` (ao lado da regra do
óbito), aplicada na hora da consulta sobre a coluna derivada `evolucao_caso`, que guarda o rótulo
oficial do TabNet; assim ninguém precisa baixar ou reprocessar os dados. A população por município,
sexo e faixa etária vem de um arquivo novo em `referencia/`, gerado por `scripts/gerar_referencias.py`
a partir da fonte oficial do DATASUS, e é carregada no banco de referência do DuckDB ao lado da `pop`.

**Ficha:** N26 em `docs/analise/2026-11-analise-e-roadmap.md` (seção 4.3) e ISSUE #43.

## Regras adotadas

1. **Óbito em investigação:** ficha cuja evolução do caso tem o rótulo oficial “Óbito em investigação”
   (`EVOLUCAO = 4` nas fichas de dengue e chikungunya; `referencia/tabnet/evodeng.cnv`, `evochik.cnv`),
   entre as notificações **não descartadas** (casos prováveis, a mesma base dos boletins de arboviroses:
   o óbito ainda não foi atribuído ao agravo, então não se exige caso confirmado). Não entra nos
   óbitos nem na letalidade (isso já era assim). Para os agravos cuja ficha não tem essa categoria
   (todos menos dengue e chikungunya), o indicador fica vazio (`None`), em vez de um “0” enganoso.
2. **Incidência com sexo ou faixa etária:** casos do sexo/faixa ÷ população do mesmo sexo/faixa ×
   100 mil (pessoas-ano, como a incidência geral). Vale só pela residência. Não é calculada quando o
   filtro inclui sexo “Não informado” (não há população para ele) nem quando algum ano do período não
   tem população por sexo e idade no arquivo.
3. **Faixas:** as idades simples da fonte (0 a 79 e “80 ou mais”) são agrupadas nas mesmas faixas do
   painel (`processar.FAIXAS`, `_LIMITES`).
4. **Site publicado com município escolhido:** `obitos_investigacao` sai como `None`
   (`servicos.sem_sensiveis`), como óbitos e letalidade. Não entra na tabela nem na exportação por município.

## Fonte da população por sexo e idade

DATASUS, “Estudo de estimativas populacionais por município, idade e sexo” (RIPSA/SVS, é a população
do TabNet): `ftp.datasus.gov.br/dissemin/publicos/IBGE/POPSVS/POPSBRaa.zip`, um DBF por ano com
`COD_MUN, ANO, SEXO (1 masculino, 2 feminino), IDADE (0–80), POP`. Conferido: a soma de Boa Vista em
2024 e 2026 é igual à de `referencia/populacao.csv`. Cada ano tem ~3,4 MB (2025: 8,3 MB). Para ficar
abaixo de 50 MB de download, o arquivo cobre **2015 a 2026** (~46 MB), o que inclui os anos baixados hoje
(2018–2026); outros anos se geram mudando `ANOS_SEXO_IDADE` no script. Nenhum número é interpolado.

Arquivo: `referencia/populacao_sexo_idade.csv.gz` (`cod6,ano,sexo,faixa,populacao`, sexo como no painel:
“Masculino”/“Feminino”). Comprimido porque o CSV puro passa de 30 MB; o DuckDB lê `.csv.gz` direto.

## Arquivos

| Arquivo | Mudança |
|---|---|
| `scripts/gerar_referencias.py` | etapa `populacao_sexo_idade` |
| `referencia/populacao_sexo_idade.csv.gz` | novo (gerado) |
| `sinan/config.py` | só acrescenta `ARQ_POPULACAO_SEXO_IDADE` |
| `sinan/processar.py` | `SQL_OBITO_INVESTIGACAO`, `tem_obito_em_investigacao(codigo) -> bool` |
| `sinan/consultas.py` | tabela `pop_si`; `populacao()` usa sexo/faixa; nova `populacao_municipios(f)`; `obitos_investigacao` em `indicadores()` |
| `sinan/api/servicos.py` | `incidencia_disponivel`, `indicadores`, `sem_sensiveis`, `tabela_municipios` |
| `web/js/componentes/kpis.js` | linha “N em investigação” no quadro de óbitos; texto da incidência |
| `web/js/paginas/sobre.js` | definição de óbito em investigação; incidência por sexo/idade; fonte |
| `tests/test_processar.py`, `tests/test_consultas.py`, `tests/test_publicacao.py` | testes |

Não muda a forma do `Filtro` nem o `Filtro.where()` (dona: ISSUE #41). Em `config.py` só acrescenta.

## Tarefas (TDD: teste falhando → código → testes e ruff → commit)

1. **Plano** — este arquivo. Commit.
2. **População por sexo e idade** — etapa `populacao_sexo_idade` no script (baixa os zips, lê com
   `sinan.dbf.iterar_dbf`, agrupa por `cod6`, ano, sexo, faixa; grava o `.csv.gz`); gerar o arquivo;
   `config.ARQ_POPULACAO_SEXO_IDADE`. Teste: Masculino+Feminino de um município e ano = `populacao.csv`;
   todas as faixas presentes; só os anos 2015–2026. Commit.
3. **Óbitos em investigação** — `processar.SQL_OBITO_INVESTIGACAO` e `tem_obito_em_investigacao`;
   coluna em `cq.indicadores`; `servicos.indicadores` põe `None` sem a categoria; `sem_sensiveis` zera.
   Testes: DENG/CHIK têm a categoria, HANS/ZIKA não; contagem num Parquet sintético de DENG (descartado
   não conta, óbito pelo agravo não conta, confirmado e em aberto contam); rota `/api/visao` no modo
   publicado com município → `None`, sem município → número; modo local com município → número;
   exportação por município sem a coluna. Commit.
4. **Incidência por sexo e faixa** — `pop_si` no `_conexao_base`; `cq.populacao` e a nova
   `cq.populacao_municipios(f) -> DataFrame[cod6, populacao, pa]` escolhem a tabela pelo filtro e
   devolvem 0/vazio se faltar algum ano; `incidencia_disponivel` passa a aceitar sexo
   Masculino/Feminino e faixas de `FAIXAS`. Testes: incidência com sexo = casos×1e5/pop do sexo;
   sexo “Ignorado” → `None`; ano sem cobertura → `None`; notificação → `None`; tabela de municípios
   usa a população do grupo. Commit.
5. **Tela** — `kpis.js` (linha no quadro de óbitos, dica, esqueleto e texto da incidência) e
   `sobre.js`. Captura da Visão geral local e publicada com município. Commit.
6. **Verificação final** — `uv run pytest`, `uv run ruff check .`, revisão, push e PR.

## Riscos

- Conflito de texto com a #41 em `consultas.py` (uma linha no `SELECT` de `indicadores`) e com a #40 em
  `config.py` (uma constante): só acréscimos.
- Carregar `pop_si` (~1,6 milhão de linhas) aumenta a abertura do banco de referência em menos de 1 s.
- A estimativa por sexo e idade do DATASUS é revista a cada ano; regenerar com o script.
- Anos fora de 2015–2026 ficam sem incidência por sexo/idade até o arquivo ser regenerado.

## Fora do escopo

- Óbitos em investigação por município, por ano ou em gráfico; variação ano a ano desse indicador.
- Óbito em investigação no SRAG (base do SIVEP, outro módulo).
- Incidência por raça/cor ou por município de notificação (não há população correspondente).
- Padronização da incidência por idade.
