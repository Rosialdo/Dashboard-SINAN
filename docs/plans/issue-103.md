# Plano — ISSUE #103: ajustes do filtro por semanas epidemiológicas

**Objetivo:** acertar quatro pontos menores do filtro de semanas (PR #99) e conferir a curva de uma semana só.
Sem intervalo de semanas, nenhum número muda.

## Critérios de aceite

1. Decisão sobre o aviso na tela para a diferença entre "semanas 1 a 52" e o ano inteiro.
2. Com intervalo, a faixa histórica conta as fichas pela mesma regra da curva; os anos epidêmicos continuam
   escolhidos pelo total do ano inteiro.
3. Com intervalo, "Ver em tabela" mostra 0, e não "–", na semana sem caso de um ano cujo arquivo foi baixado.
4. A aba `por_municipio` do Excel diz a unidade da incidência.
5. Conferidas a curva de uma semana só no tema escuro e a dica do mouse sobre a barra da faixa histórica.

## Decisões

- **Aviso (item 1): sim, confirmado pelo grupo.** Um aviso azul, no mesmo lugar e com o mesmo "fechar" dos outros
  (`componentes/alertas.js`), só com intervalo ativo. Não aparece em "Exige atenção esta semana", que não usa o
  intervalo, nem no site publicado, que não tem o filtro de semanas. Texto: "Com semanas escolhidas, o total pode ser
  menor que o do ano inteiro, mesmo de 1 a 52: ficam de fora a semana 53, quando existe, e, em várias doenças,
  casos da virada do ano. Entenda em “Sobre os dados”." O filtro compara a semana com o ano do arquivo do DATASUS: na
  dengue, ele já é o da semana epidemiológica, e de 1 a 52 só sai a semana 53.
- **Faixa (item 2):** segunda consulta, só com intervalo, com `sem_ini=1, sem_fim=53` (é o que liga `ano_epi = ano`).
  Não usa o próprio intervalo porque a semana 53 copia a faixa da 52: com "53 a 53" faltaria a 52. O total que escolhe
  os anos epidêmicos e a exigência do arquivo do ano seguinte ficam como estão.
- **Tabela (item 3):** com intervalo, ano coberto é o ano de notificação baixado. No ano da semana de referência, basta
  o arquivo desse ano, em vez de `semana_coberta`: na virada (semana 53 com dias em janeiro, ou semana 1 com dias em
  dezembro), as fichas do outro arquivo não entram na conta. O limite continua sendo a semana de referência.
  Arquivo gerado antes de o próprio ano acabar vale só até a última semana encerrada nele (a mais antiga entre a data
  do arquivo e a última notificação desse ano, como em `data_referencia`); depois dela, "–", para não dar zero falso.
  Continua "–" a semana 53 quando a última notificação é do fim de dezembro, porque a referência ainda é a 52.
- **Excel (item 4), confirmado pelo grupo:** só as duas colunas de incidência mudam de nome, com o mesmo texto do CSV. As outras ficam, para não
  quebrar planilhas que já as usam. Nada no projeto lê essas colunas do Excel.

## Arquivos

| Arquivo | Mudança |
|---|---|
| `sinan/api/servicos.py` | `canal_endemico` e `semanas_encerradas`, só com intervalo |
| `sinan/consultas.py` | `ultima_notificacao` aceita um ano |
| `sinan/api/rotas/registros.py` | nomes das colunas na aba `por_municipio` |
| `web/js/componentes/alertas.js`, `web/js/roteador.js` | aviso; `htmlAlertas` recebe a tela |
| `web/js/paginas/sobre.js` | parágrafo do filtro de semanas |
| `tests/` | `test_canal_integracao.py`, `test_servicos_canal.py`, `test_api.py`, `test_semanas_incompletas.py` |

## Tarefas (teste primeiro; `uv run pytest` e `uv run ruff check .` antes de cada commit)

1. **Faixa**, com Parquet de vários anos: fichas da semana 1 notificadas em dezembro saem da faixa com intervalo e ficam
   sem ele; ano epidêmico só pelo total do ano continua fora, e ano atípico só no intervalo continua dentro; "53 a 53"
   usa a semana 52.
2. **Semanas encerradas:** último ano baixado e ano com o seguinte faltando entram com intervalo; ano sem arquivo não
   entra; na virada, basta o arquivo do ano; sem intervalo, resultado igual ao de hoje.
3. **Excel:** nomes das colunas com e sem intervalo, com um e com vários anos.
4. **Aviso e "Sobre os dados":** aparece com intervalo, some sem ele, não aparece em "Exige atenção".
5. **Conferência na tela:** claro e escuro, computador e celular, uma semana só e a dica sobre a barra.

## Riscos

- Quem tem fórmula ou macro apontando para `incidencia` na planilha precisa trocar o nome.
- Os títulos mudam também sem intervalo ("por 100 mil hab./ano"), porque a issue pede a unidade; os números não.
- Uma consulta a mais na Visão geral, só com intervalo; o resultado fica no cache.
- A #106 mexe no caminho sem intervalo de `canal_endemico`: a mudança aqui fica dentro do `if` do intervalo.

## Fora do escopo

Mudar a regra `ano_epi = ano`; a curva e a faixa sem intervalo (#106); o alerta por município (#107); o filtro no site
publicado, onde ele não existe; o sombreado das semanas incompletas, que segue exigindo os dois arquivos na virada.
