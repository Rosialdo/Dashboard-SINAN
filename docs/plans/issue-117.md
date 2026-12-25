# Plano — ISSUE #117: ajustes pequenos sugeridos nas revisões das PRs #111 a #114

**Objetivo:** atender aos sete ajustes da issue. Nenhum muda número do painel nem regra epidemiológica.

**Contexto:** planos `docs/plans/issue-48.md` a `docs/plans/issue-51.md`.

## Critérios de aceite

1. Planilha por unidade: o código sai sempre como texto e sem caracteres de controle. Código malformado não vira
   fórmula nem dá erro 500.
2. Teste do limite das fichas em aberto: 60 dias fica fora, 61 entra.
3. CSV da tabulação: rótulo que começa com `=`, `+`, `-` ou `@` é lido como texto pelo Excel.
4. CSV da tabulação: o arquivo diz que cada semana soma os anos do período.
5. O nome da variável das colunas fica à vista ao rolar a tabela para o lado.
6. Na virada do ano, a tela diz que o fim da linha do ano anterior também pode estar incompleto.
7. A tela de perfil diz que os nomes dos países são os da tabela do TabNet.

## Decisões

- **Planilha:** tirar os caracteres que o formato do Excel não aceita e marcar as células de texto como texto. O nome e o
  município da unidade seguem a mesma regra, porque um código de município desconhecido também aparece como veio.
- **CSV, rótulos:** um apóstrofo na frente (`'= 15`), só no arquivo; a tela mostra o rótulo oficial. Vale para linhas e
  colunas. Existem hoje: `= 15` (leishmaniose), `+` a `++++` (malária) e `=< 9 Anos` (tétano neonatal).
- **CSV, semanas:** o aviso vai no título da primeira coluna, junto do nome da variável. Uma linha solta de aviso
  atrapalharia quem abre o arquivo em outro programa. Vale sempre, como na tela.
- **Nome das colunas:** o texto fica preso ao lado da primeira coluna, cuja largura varia com os rótulos e com a tela;
  por isso a posição vem da largura medida. No papel nada muda.
- **Virada do ano:** a frase só aparece quando o trecho marcado começa na semana 1 e tem menos de 4 semanas, a linha do
  ano anterior está na curva e o filtro de semanas inclui o fim do ano.

## Tarefas (teste primeiro, `uv run pytest` + `uv run ruff check .`, um commit por assunto)

1. Planilha por unidade: `sinan/api/rotas/registros.py`, `tests/test_qualidade_unidade.py`.
2. Limite de 60 e 61 dias: `tests/test_qualidade_unidade.py`. A regra já está certa; conferir que o teste falha se ela mudar.
3. CSV da tabulação, rótulos e aviso: `sinan/api/rotas/tabulacao.py`, `tests/test_tabulacao.py`.
4. Nome das colunas à vista: `web/js/paginas/tabulacao.js`, `web/css/paginas/tabulacao.css`,
   `tests/test_tabulacao_navegador.py`.
5. Virada do ano: `web/js/paginas/visao.js`, `tests/test_semanas_incompletas.py`.
6. Nomes dos países: `web/js/paginas/perfil.js`, `tests/test_recortes_navegador.py`.
7. Conferência na tela, em 1366 px e 390 px, claro e escuro.

## Riscos

- O apóstrofo aparece no Excel e em outros programas que leem o CSV.
- Em doença rara, o arquivo do ano anterior pode já estar fechado quando a frase da virada aparece; por isso ela diz
  "pode estar".

## Fora do escopo

- As outras planilhas e CSVs de "Dados e exportação", a regra que escolhe as semanas incompletas e a troca dos nomes dos
  países por nomes com acento.
