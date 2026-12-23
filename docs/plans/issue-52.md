# Plano — ISSUE #52: nome das unidades pelo CNES

**Objetivo:** na tabela por unidade notificadora (tela "Qualidade dos dados") e na planilha, mostrar o nome da unidade
junto do código CNES. **Só no modo local.**

**Base:** item 28 da §7.6 de `docs/analise/2026-11-analise-e-roadmap.md`; tabela entregue pela ISSUE #50
(`docs/plans/issue-50.md`).

## Critérios de aceite

1. Tabela e planilha mostram o nome, com o código CNES visível.
2. Código sem nome conhecido continua na tabela e na planilha, com o código e "Nome não disponível".
3. Fonte oficial e pública, com data e forma de atualizar documentadas. Só código e nome da unidade: nenhum
   campo de profissional, CPF, telefone ou responsável. O nome da unidade pode conter o de uma pessoa (ver Decisões).
4. Funciona sem internet depois da instalação.
5. O modo publicado não mostra nem entrega nada por unidade, com teste.
6. O nome entra só na hora de mostrar; ninguém baixa os dados de novo.

## Fonte

| Opção (consultada em 22/12/2026) | Tamanho | Avaliação |
|---|---|---|
| **Dados abertos do Ministério da Saúde: `cnes_estabelecimentos_csv.zip`** | 57 MB | **Escolhida.** Um arquivo só, o Brasil todo, atualizado todo dia, inclui as unidades desativadas |
| FTP do DATASUS: `CNES/200508_/Auxiliar/TAB_CNES.zip` | 128 MB | maior, no formato do tabulador |
| FTP do DATASUS: `CNES/200508_/Dados/ST` | por UF e mês | os arquivos mensais são por estado e trazem só o que existia no mês |
| API `apidadosabertos.saude.gov.br/cnes` | uma consulta por vez | exige internet durante o uso |

## Decisões

- **Tabela versionada, e não download junto com os dados.** Reduzida a código e nome, a tabela do Brasil inteiro tem
  190 mil unidades e 2,3 MB compactada, menor que `populacao_sexo_idade.csv.gz`. Baixar junto com os
  dados custaria 57 MB por computador, mais um ponto de falha, e obrigaria quem já tem os dados a baixar de novo.
- **Menos nomes de pessoas (regra revista na revisão da PR).** No cadastro, o "nome da unidade" de autônomos,
  consultórios, clínicas, laboratórios e serviços de exames particulares muitas vezes é o da pessoa que atende. Saem da tabela: natureza jurídica de
  pessoa física (4xxx), empresário individual (2135), nomes com 11 dígitos seguidos (CPF) e, quando a unidade não é
  pública (1xxx) nem sem fins lucrativos (3xxx), consultório isolado (tipo 22), clínica (36) e apoio a diagnóstico e
  terapia (39). A primeira versão tirava o tipo 22 inteiro, inclusive o público, e deixava os tipos 36 e 39: eram
  319.183 unidades, agora são 189.906. **O corte reduz, mas não zera:** ainda pode sobrar nome de pessoa em nome de
  unidade, e a tela, o README e o roadmap dizem isso.
- **Tabela ausente ou estragada:** a tela e a planilha seguem com os códigos e "Nome não disponível".
- **Município não vai na tabela.** A tela já mostra o município da unidade que está na ficha.
- **Unidades desativadas ficam** (28 mil): fichas antigas apontam para elas. Têm nome 188 dos 197 códigos dos dados de
  Roraima (4.791 das 4.844 fichas; eram 195 antes do corte novo) e 95 dos 98 da amostra de 2006.
- **Nomes que mudaram:** o cadastro só guarda o nome atual, que vale para todos os anos. A tela avisa.
- **Leitura sob demanda.** `cq.nomes_unidades(codigos)` lê o arquivo com o DuckDB e devolve só os códigos pedidos.
  Não entra no cache nem nas tabelas criadas ao abrir, então o publicado nunca lê o arquivo.
- **Tela:** nome em cima e "CNES 0000000" embaixo, na mesma primeira coluna fixa. O título ordena pelo nome, com os
  sem nome no fim.
- **Planilha:** coluna "Nome da unidade" logo depois do código.

## Arquivos

| Arquivo | Mudança |
|---|---|
| `scripts/gerar_referencias.py` | etapa `unidades` (fora do padrão, por causa do download) |
| `referencia/unidades_cnes.csv.gz` | tabela nova: `cnes`, `nome` |
| `sinan/config.py`, `sinan/consultas.py`, `sinan/api/servicos.py`, `sinan/api/rotas/registros.py` | consulta, resposta local e planilha |
| `web/js/paginas/qualidade.js`, `web/css/paginas/qualidade.css`, `web/js/paginas/sobre.js`, `README.md` | tela, fonte e data |
| `tests/test_unidades_cnes.py`, `tests/test_qualidade_unidade.py`, `tests/test_qualidade_unidade_navegador.py` | testes |

## Tarefas (teste primeiro; `uv run pytest` e `uv run ruff check .` antes de cada commit)

1. **Tabela:** `tabela_unidades(df)` tira pessoas físicas, consultórios, clínicas, laboratórios e serviços de exames particulares, CPF e nomes vazios, completa o código com zeros;
   teste do arquivo versionado (só duas colunas, código único com 7 dígitos, nenhum texto que o Excel leria como fórmula).
2. **Consulta, API e planilha:** `nome` em cada linha, `null` sem nome; publicado sem nada e sem ler o arquivo.
3. **Tela:** nome e código, "Nome não disponível", ordem pelo nome, celular.
4. **Textos e verificação:** "Sobre os dados", README, roadmap; telas em claro e escuro, 1366 e 390 px.

## Riscos

- O endereço do arquivo pode mudar: só afeta quem regenera a tabela, não o uso do painel.
- Unidade aberta depois da data da tabela aparece sem nome até a próxima atualização.
- O corte por tipo de cadastro não garante que nenhuma unidade tenha nome de pessoa; são nomes de estabelecimento
  publicados pelo Ministério, e só no modo local.

## Fora do escopo

Busca pelo nome, filtro por unidade, tipo ou endereço da unidade, histórico de nomes, versão publicada.
