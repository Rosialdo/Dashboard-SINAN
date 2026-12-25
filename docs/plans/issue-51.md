# Plano — ISSUE #51: recortes indígena e de fronteira, só no modo local

**Objetivo:** na tela "Perfil dos casos", mostrar quanto dos casos é de pessoas indígenas e quantos têm provável
infecção fora do Brasil, com as cidades na fronteira indicadas na tabela por município.

**Ficha:** item 27 da seção 7.6 de `docs/analise/2026-11-analise-e-roadmap.md`; origem em
`docs/analise/2026-11-comparacao-painel-ses-rr.md`. Não muda regra epidemiológica.

## Critérios de aceite

1. Casos, base e percentual de pessoas indígenas, no total e por município de residência ou notificação, dizendo
   quantas fichas não têm raça/cor informada e que elas ficam fora da base.
2. Casos com provável infecção fora do Brasil, total e por país, com o nome da tabela oficial. Sem país: "Não
   informado", nunca Brasil.
3. Pacaraima e Bonfim indicadas por texto na tabela por município, pelo código do IBGE.
4. A tela explica por que não há casos em migrantes nem taxa entre indígenas.
5. Agravo sem o campo diz que a informação não existe na ficha, não zero.
6. Só no modo local: o servidor publicado não manda os dados e a tela não mostra o bloco. O quadro Raça/cor não muda.
7. Respeita todos os filtros, com ordem única, no celular, com teclado e leitor de tela.
8. Testes da consulta, do bloqueio e da interface.

## Decisões

- **API:** chave `recortes` em `/api/perfil`, ausente no modo publicado: `indigenas` e `pais_infeccao`, cada uma `null`
  quando nenhum ano do período tem o campo na ficha. Rota nova não é preciso: os filtros e o cache são os mesmos.
- **Base:** só fichas com a resposta. O percentual pode ser maior que o do quadro Raça/cor, que divide por todas; a tela diz.
- **Ano sem o campo** (com outros que têm) sai da conta e é citado na tela.
- **Municípios:** todos os da área, inclusive sem casos, como na tabela do mapa. Ficha sem município vira "Município não
  informado", para a soma fechar. Ordem: indígenas, casos, código.
- **Países:** os `.def` do TabNet apontam `COPAISINF` para `paisnet.dbf`, que não estava no repositório. A tabela tem
  266 países e foi convertida para `referencia/tabnet/paisnet.cnv`, no formato que `ler_cnv` já lê. Origem:
  `PAISNET.DBF` (22/03/2021) dentro de `TAB_SINANNET.zip`, em `ftp.datasus.gov.br/dissemin/publicos/SINAN/AUXILIAR`,
  conferida pelo CRC do zip. `scripts/gerar_referencias.py tabnet` passa a gerar o arquivo.
- **Significado dos códigos, conferido na tabela:** 1 é Brasil; 0 não existe; 489 é "Não Informado". Vazio, 0, 489 e
  código fora da tabela contam como não informado. Nomes repetidos ("MACAU" e "Macau") são somados.
- **Nomes dos países** como na tabela oficial: maiúsculas e sem acento.

## Tarefas (teste primeiro, `uv run pytest` + `uv run ruff check .`, commit)

1. Tabela de países e o passo que a gera.
2. Consultas, cálculo e resposta de `/api/perfil`, com o bloqueio no publicado: `tests/test_recortes.py`.
3. Bloco na tela, com testes no navegador: `tests/test_recortes_navegador.py`.
4. "Sobre os dados" e README.
5. Conferência na tela: local e publicado, claro e escuro, 1366 px e 390 px.

## Riscos

- Município pequeno dá percentual com poucos casos: a tela mostra sempre "x de y" junto.
- País de infecção é muito pouco preenchido: a tela mostra quantas fichas não têm.
- "Raça/cor indígena" vem do TabNet sem acento ("Indigena"): a conta aceita as duas grafias.

## Fora do escopo

- Taxa entre indígenas (falta a população indígena por município) e casos em migrantes (o país de residência não diz
  de onde a pessoa veio).
- Filtro novo na barra, aldeia ou DSEI, versão publicada, destaque na tabela da tela do mapa.
