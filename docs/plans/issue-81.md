# Plano — ISSUE #81: acertos do período padrão e do material dos agravos e UFs

**Objetivo:** a tela e a API abrirem sempre no mesmo período, o usuário entender por que o painel abre em 6 anos e
conseguir voltar a eles com um clique, e o documento da vigilância ficar sem termos técnicos. Com todos os anos baixados,
nenhum número muda.

## Critérios de aceite

1. Um teste falha se `ANOS_PADRAO` for diferente em `sinan/api/filtros.py` e em `web/js/nucleo/filtros.js`.
2. Sem `ini`, a API usa a regra da tela: o primeiro ano baixado maior que `fim - ANOS_PADRAO`. Sem 2021 e com fim em 2026,
   abre em 2022 (hoje, 2021). Sem ano faltando, nada muda.
3. "Sobre os dados" explica o período inicial.
4. O atalho "Últimos 5 anos" vira "Últimos 6 anos", sem atalho a mais, e volta ao período inicial.
5. Em `docs/analise/2026-12-agravos-e-ufs-principais.md`: "FTP do SINAN" vira "lista de arquivos do DATASUS", "UFs" vira
   "estados", "MB" é explicado e a zika de 2026 aparece como "menos de 1".

## Decisões

- **Quem muda é a API:** a tela sempre manda `ini`, então a mudança só alcança quem chama a API direto.
- **Atalhos contam anos do calendário, como o período inicial.** Hoje pegam os N últimos anos *baixados*: sem 2021,
  "Últimos 6 anos" abriria em 2020, e não no período inicial (2022). Sem ano faltando, dá no mesmo.
- **Favoritos e links** guardam os anos, não o atalho: os antigos continuam valendo.
- **README** não muda: ele não descreve o período inicial nem os atalhos.
- O nome do arquivo do documento fica como está, porque outros documentos apontam para ele.

## Tarefas (teste primeiro; suíte e `uv run ruff check .` antes de cada commit; 2 a 4 num commit só)

1. **API** (`sinan/api/filtros.py`, `tests/test_api.py`): em `test_periodo_padrao_mostra_os_ultimos_6_anos`, casos sem
   2021 (abre em 2022) e com o fim escolhido depois do último ano baixado (começa no primeiro ano, como a tela).
2. **Número igual nos dois lados** (`tests/test_interface.py`): compara o JS, o atalho e o texto de "Sobre os dados" com
   `filtros.ANOS_PADRAO`. O teste do número do JS já nasce passando: conferir que falha trocando o 6 à mão.
3. **Atalho** (`web/js/componentes/filtros.js`, `tests/test_primeira_tela.py`): no navegador, "Todos" e depois "Últimos 6
   anos" volta ao período inicial, também com um ano faltando.
4. **Texto** (`web/js/paginas/sobre.js`), conferido na tela em tema claro e escuro.
5. **Documento da vigilância.**

## Riscos

- `sobre.js` e os testes também mudam nas #103, #106 e #107: aqui entra só um item novo na lista.
- Com um ano faltando, "Últimos 3 anos" passa a mostrar menos anos baixados que hoje; é o que o nome diz.

## Fora do escopo

Mandar o número da API para a tela, mudar quantos anos o servidor guarda, avisar na tela que falta um ano.
