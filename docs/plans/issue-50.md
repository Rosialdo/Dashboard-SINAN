# Plano — ISSUE #50: qualidade e casos em aberto há mais de 60 dias por unidade notificadora

**Objetivo:** na tela "Qualidade dos dados", mostrar de quais unidades vêm os atrasos e as fichas em aberto, para
cobrar o encerramento de quem notificou. **Só no modo local.**

**Base:** `docs/analise/2026-11-comparacao-painel-ses-rr.md`, seções 3 a 6. Não muda regra epidemiológica.

## Critérios de aceite

1. Tabela por unidade: código CNES, município de notificação, notificações, percentual em cada um dos quatro
   prazos e fichas em aberto há mais de 60 dias.
2. Mesmas regras de `cq.qualidade` e `cq.em_aberto_60`; a soma das unidades fecha com os quadros; fichas sem
   unidade numa linha "Não informado"; a tela diz a que período se refere a contagem e por que pode diferir de
   "Exige atenção".
3. Prazo indisponível ou sem ficha avaliável é "–", nunca 0%; todo percentual vem com a base ("2 de 3").
4. Mais fichas em aberto primeiro, com desempate único; exportação.
5. Texto simples: a unidade é onde o caso foi notificado, e por ora só há o código.
6. No publicado o servidor não entrega nada por unidade e a tela não mostra o bloco nem o cita.
7. Todos os filtros valem; celular, teclado e leitor de tela.
8. Testes da consulta, do bloqueio e da interface.

## Decisões

- **Uma regra só.** As expressões SQL dos prazos saem de `cq.qualidade` para `_prazos_sql()` e a condição de
  "em aberto" sai de `cq.em_aberto_60` para `_em_aberto_sql()`. O total e a tabela usam as mesmas, a tabela com
  `GROUP BY`.
- **API:** no modo local, `/api/qualidade` ganha `unidades` (`cq.qualidade_por_unidade`) e
  `anos_sem_classificacao`. No publicado a rota não faz a conta e as chaves não existem. `unidades` é `null` quando os
  arquivos do agravo não trazem `ID_UNIDADE`. A tabela fica fora do cache: com o Brasil inteiro, são muitas linhas.
- **Linha:** unidade + município de notificação. Um código que apareça em dois municípios gera duas linhas, em vez
  de esconder um deles. Sem unidade informada, uma linha só, com o município "–".
- **Período das fichas em aberto:** o período e os filtros da tela, até a data que ela já mostra (a do arquivo do
  DATASUS). "Exige atenção" olha sempre o ano da última semana e o anterior, até a última notificação se ela for mais
  antiga que o arquivo. Seguir os filtros é o que faz a soma fechar com os quadros.
- **Avisos na tela:** "em aberto" (sem classificação final) não é o mesmo que "sem data de encerramento", do quadro;
  com área escolhida pela residência, cada unidade mostra só as fichas de quem mora nela; sem área, avisa que unidades
  de estados não baixados aparecem incompletas; anos sem classificação
  final ficam fora da conta e são citados.
- **Não se aplica:** agravo sem classificação final (`cq.classificacao_disponivel`) mostra "–" e explica; a ordem
  passa a ser a de notificações.
- **Ordem:** em aberto, notificações (decrescentes), código, município. Os títulos reordenam, como na tabela de
  municípios. Valor "–" fica sempre no fim.
- **Muitas unidades:** a tela desenha as 500 primeiras da ordem escolhida e avisa; a exportação leva todas.
- **Exportação:** `formato=unidades` em `/api/exportar`, em Excel (num CSV o Excel tiraria os zeros à
  esquerda do código). A rota já recusa no publicado tudo o que não for
  município ou regional.

## Arquivos

| Arquivo | Mudança |
|---|---|
| `sinan/consultas.py` | `_prazos_sql`, `_ler_prazos`, `_em_aberto_sql`, `qualidade_por_unidade` |
| `sinan/api/servicos.py`, `sinan/api/rotas/painel.py`, `sinan/api/rotas/registros.py` | resposta local e planilha |
| `web/js/paginas/qualidade.js`, `web/css/paginas/qualidade.css`, `web/css/main.css` | bloco e tabela |
| `web/js/paginas/sobre.js`, `README.md` | definição (só no local) e uma frase |
| `tests/test_qualidade_unidade.py`, `tests/test_qualidade_unidade_navegador.py` | testes novos |

## Tarefas (teste primeiro; `uv run pytest` e `uv run ruff check .` antes de cada commit)

1. **Plano.**
2. **Consulta:** soma fecha, unidade em branco, ano sem `CLASSI_FIN`, agravo sem `ID_UNIDADE`, data ausente, filtros,
   desempate.
3. **API e exportação:** resposta local; publicado com e sem município sem a chave e com 403 na planilha.
4. **Tela:** tabela, ordem pelo teclado, "–", base, celular sem rolagem da página, publicado sem o bloco.
5. **Textos e verificação:** "Sobre os dados", README, telas de verdade (local e publicado, claro e escuro, 1366 e
   390 px).

## Riscos

- Tirar as expressões de dentro de `cq.qualidade` pode mudar os quadros: os testes atuais continuam sem alteração.
- Células pequenas por unidade podem identificar pessoas: por isso nada sai no publicado, coberto por teste.
- A tabela é larga: rola dentro do próprio quadro, com o código da unidade fixo à esquerda.

## Fora do escopo

Nome das unidades (item 28), corte "menos de 5", nota ou ranking de qualidade, versão publicada.
