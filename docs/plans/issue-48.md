# Plano — ISSUE #48 (N19): tabulação cruzada

**Objetivo:** cruzar duas variáveis no próprio painel (ex.: semana × município, faixa etária × evolução), com totais e
exportação, sem voltar ao TabNet.

**Ficha:** N19 em `docs/analise/2026-11-analise-e-roadmap.md`. Decisão posterior do grupo: **só no modo local**, porque o
cruzamento de duas variáveis gera células com uma ou duas pessoas. Não muda regra epidemiológica.

## Critérios de aceite

1. Tela nova: uma variável nas linhas, outra nas colunas, contagem de casos com todos os filtros do painel.
2. Além dos campos da ficha: município, semana epidemiológica e faixa etária.
3. Totais por linha, por coluna e geral iguais ao total do painel; se algo ficar de fora, a tela diz.
4. Exportação da tabela mostrada, em CSV como o resumo por município.
5. Rótulos amigáveis, ordem oficial das categorias, "Não informado" por último, ordem estável.
6. Limite de tamanho no servidor, com mensagem clara.
7. No modo publicado: rotas inexistentes, tela fora do menu e link sem efeito.
8. Sem internet, com teclado, leitor de tela e celular.
9. Testes da consulta, do bloqueio e da interface.

## Decisões

- **Uma consulta só:** `consultas.cruzamento(f, linha, coluna)` agrupa pelas duas colunas com o mesmo `Filtro.where()` do
  resto do painel. Campo vazio vira "Não informado" em vez de sumir: por isso nenhuma ficha fica de fora e o total fecha.
- **Identificação das variáveis:** `mun`, `semana`, `faixa` ou o `id` de `/api/variaveis` (o mesmo de "Outras variáveis").
  A tela reaproveita essa rota; não há rota nova de lista. Agravo sem tabela de rótulos (SRAG) fica com as três primeiras.
- **Município** segue o filtro "Contar por" (residência ou notificação) e sai em ordem alfabética, sem contar acentos.
  **Semana** soma os anos do período e inclui a semana 52/53 ou 1 de fichas notificadas no ano vizinho, como o total do
  painel; a tela avisa.
- **Ordem:** a do arquivo oficial do TabNet; código fora da tabela ("Código X") depois; "Não informado" no fim.
- **"1-4" vira "1 a 4"** nos rótulos, na tela e no arquivo: o Excel transformaria "1-4" em 1º de abril.
- **Só entram linhas e colunas com ao menos um caso**, como no TabNet. A tela diz.
- **Limite:** até 100 colunas e 50 mil células. Cabe município × semana de qualquer UF (853 × 54 em Minas Gerais); o
  Brasil inteiro por semana não cabe, e a mensagem sugere filtrar ou trocar a variável. Sem corte silencioso.
- **Sem cache:** a tabela pode ser grande, e o cache guarda só resultados pequenos.
- **Modo publicado:** o `router` não é registrado, como o de `/api/dados/*`, e `telas_ocultas` ganha `tabulacao`.
- **Escolher a mesma variável dos dois lados** troca linhas e colunas de lugar; no servidor é erro.
- **Tabela acessível:** legenda, `scope` nos cabeçalhos, área de rolagem com foco, primeira coluna e cabeçalho fixos.

## Arquivos

| Arquivo | Mudança |
|---|---|
| `sinan/consultas.py` | `cruzamento()` |
| `sinan/api/rotas/tabulacao.py` | novo: `GET /api/tabulacao` e `GET /api/tabulacao/exportar` |
| `sinan/api/rotas/__init__.py`, `sinan/api/app.py`, `sinan/api/rotas/meta.py` | registro só no modo local; tela oculta no publicado |
| `sinan/api/rotas/registros.py` | nome do arquivo exportado vira função, para reaproveitar |
| `web/js/paginas/tabulacao.js`, `web/css/paginas/tabulacao.css` | novos |
| `web/js/nucleo/estado.js`, `web/js/roteador.js`, `web/js/nucleo/icones.js`, `web/css/main.css` | registro da tela, ícone e estilo |
| `web/js/paginas/sobre.js`, `README.md` | explicação |
| `tests/test_tabulacao.py`, `tests/test_tabulacao_navegador.py` | novos |
| `tests/test_publicacao.py` | `telas_ocultas` |

## Tarefas (teste primeiro, falha, implementa, passa, `uv run pytest` + `uv run ruff check .`, commit)

1. **Servidor.** `tests/test_tabulacao.py`, com fichas inventadas: valores das células; totais iguais a
   `consultas.total_registros` com cada filtro e contagem; "Não informado" no fim; ordem oficial; mesma resposta em duas
   chamadas; código desconhecido; limite de colunas e de células; variável inválida ou repetida; nenhum caso; CSV igual à tabela;
   município por notificação; publicado sem as rotas.
2. **Tela.** `tests/test_tabulacao_navegador.py`, no Chrome: escolher variáveis, totais, cabeçalhos, foco, erro do limite,
   exportação, celular sem rolagem lateral da página, publicado fora do menu e do link.
3. **Textos.** "Sobre os dados" (só no modo local) e README.
4. **Conferência** com dados reais: local e publicado, claro e escuro, 1366 px e 390 px.

## Riscos

- Tabela perto do limite (50 mil células) demora um pouco para o navegador desenhar.
- Tabela com muitas colunas não cabe legível no papel; o caminho é o CSV.
- O arquivo exportado traz contagens pequenas: fica no computador de quem usa, como as fichas que o modo local já exporta.

## Fora do escopo

Percentuais, gráficos, mais de duas variáveis, versão publicada, ano como variável e escolha das variáveis no link copiado.
