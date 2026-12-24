# Plano — ISSUE #106: curva por semana e faixa histórica contam o fim do ano do mesmo jeito

**Objetivo:** na Visão geral, sem intervalo de semanas, a curva do último ano do período passa a somar as fichas notificadas
no ano seguinte, como a faixa histórica já faz com os anos anteriores. Hoje o fim do ano parece mais baixo do que foi.

## Critérios de aceite

1. Verificado em quais agravos o ano epidemiológico difere do ano do arquivo (tabela no fim).
2. Com o arquivo do ano seguinte baixado, curva e faixa usam a mesma regra.
3. Teste com fichas notificadas em janeiro do ano seguinte (2 no próprio ano e 3 em janeiro: curva 5, faixa 5 a 5).
4. "Sobre os dados" explica a regra e por que a soma da curva pode ser diferente do total de casos.

## Decisões

- **Onde:** função nova `servicos.curva_semanal`, usada por `api_visao`. Consulta `ano_fim + 1` e fica só com
  `ano_epi <= ano_fim`, como `atencao_item` já faz. `cq.por_semana` não muda: a faixa, a tela "Exige atenção" e a exportação
  a usam com os anos que elas mesmas escolhem.
- **Nenhum ano novo na curva:** o ano seguinte nunca vira linha. E, se o próprio último ano não está baixado para a área,
  nada é somado: as poucas fichas dele que estão no arquivo seguinte não podem parecer o ano inteiro.
- **Ano seguinte baixado só em parte das UFs:** as fichas que existem são somadas. É o que a curva já faz nos anos do meio do
  período, e assim um ano tem a mesma linha sozinho ou num período maior. `semanas_encerradas` já não dá esse ano como completo.
  Exceção: se falta o arquivo do próprio último ano em alguma UF, vale a decisão anterior e nada é somado ao ano sozinho; a
  tela avisa que os dados dele não foram baixados para a área.
- **Com intervalo de semanas nada muda** (assunto da #103): só contam fichas da semana e do ano da notificação.
- **Exportação para Excel** (folha `por_semana`): fica como está. Ela resume as fichas da folha `registros` do mesmo arquivo,
  e as duas têm de bater. `scripts/comparar_canal.py` também não muda: já escolhe os seus anos.
- **Site publicado:** com município ou regional continua sem curva. Sem eles, a curva já era mostrada com números exatos.

## Sem o arquivo do ano seguinte

| Situação | Curva | `semanas_encerradas` | `semanas_incompletas` |
|---|---|---|---|
| Dados do agravo já vão além do último ano (outra UF tem o arquivo) | só o que há | não inclui o ano: semana sem ficha não vira zero | não marca: a data dos dados é de outro ano |
| Último ano é o mais recente, arquivo gerado até janeiro | só o que há | até a semana de referência | marca as últimas 4 semanas, menos quando 31/12 já cai na semana 1 do ano seguinte (2023 e 2024, por exemplo) |
| Último ano é o mais recente, arquivo gerado depois de janeiro | só o que há | até a semana de referência | não marca (ano dado como fechado, #49) |

No terceiro caso, e na exceção do segundo, o fim do ano pode parecer mais baixo que a faixa sem aviso no gráfico, e a tabela
"Ver em tabela" trata essas semanas como completas. "Sobre os dados" passa a dizer que o fim do ano pode parecer mais baixo.
As duas funções são da #103 e da #49 e não mudam aqui.

## Tarefas (teste primeiro)

1. Testes em `tests/test_canal_integracao.py`, com DuckDB de verdade: caso da issue; ano igual sozinho ou num período; sem o
   arquivo seguinte; arquivo só em parte das UFs; último ano não baixado; intervalo de semanas igual; site publicado.
2. `servicos.curva_semanal` e `api_visao`.
3. "Sobre os dados" e teste do texto.
4. Conferência na tela, claro e escuro, com dados inventados.

## Riscos

- A soma da curva pode deixar de ser igual ao total de casos do período (que é pelo ano de notificação). Já era assim: as
  fichas de semanas do ano anterior nunca entraram na curva. Agora está explicado na tela.
- Em agravos de evolução lenta (hanseníase, LER/DORT, pneumoconioses), as fichas do ano seguinte caem no ano todo, não só no
  fim: a curva sobe em várias semanas. É o mesmo que a faixa já fazia.

## Fora do escopo

- **Fichas notificadas dois ou mais anos depois:** entram nos anos antigos da faixa e não na curva do último ano. Pesa em
  poucos agravos (coluna "2 ou mais anos antes"); mudar isso mudaria os números da faixa.
- **Começo do ano:** fichas da semana 1 notificadas em dezembro do ano anterior ficam fora do primeiro ano da curva e do
  primeiro ano da faixa. São poucas (coluna "Do ano seguinte").
- Indicadores, casos por mês e por ano, mapa.

## Verificação: ano epidemiológico x ano do arquivo

Arquivos do Brasil inteiro, baixados do DATASUS (SRAG: OpenDataSUS) em 24/12/2026 para uma pasta temporária e processados com
o código do projeto. As colunas dizem de que ano é a semana epidemiológica das fichas que diferem do ano do arquivo.

| Agravo | Anos | Fichas | Do ano anterior | Do ano seguinte | De 2 ou mais anos antes | Diferem |
|---|---|--:|--:|--:|--:|--:|
| Pneumoconioses (PNEU) | 2023, 2024 | 757 | 111 | 1 | 265 | 377 (49,8%) |
| Câncer relacionado ao trabalho (CANC) | 2023, 2024 | 4.924 | 494 | 0 | 1.514 | 2.008 (40,8%) |
| Doença de Creutzfeldt-Jakob (DCRJ) | 2023, 2024 | 415 | 104 | 0 | 15 | 119 (28,7%) |
| LER/DORT (LER) | 2019 | 7.632 | 1.114 | 3 | 1.031 | 2.148 (28,1%) |
| LER/DORT (LERD) | 2023, 2024 | 27.257 | 3.298 | 15 | 3.447 | 6.760 (24,8%) |
| Perda auditiva induzida por ruído (PAIR) | 2023, 2024 | 1.180 | 152 | 0 | 90 | 242 (20,5%) |
| Transtornos mentais relacionados ao trabalho (MENT) | 2023, 2024 | 9.090 | 987 | 6 | 723 | 1.716 (18,9%) |
| Dermatoses ocupacionais (DERM) | 2023, 2024 | 1.903 | 198 | 1 | 81 | 280 (14,7%) |
| Esquistossomose (ESQU) | 2023, 2024 | 5.891 | 514 | 1 | 157 | 672 (11,4%) |
| Botulismo (BOTU) | 2023, 2024 | 68 | 5 | 0 | 1 | 6 (8,8%) |
| Toxoplasmose congênita (TOXC) | 2023, 2024 | 14.003 | 733 | 10 | 426 | 1.169 (8,3%) |
| Leishmaniose visceral (LEIV) | 2023, 2024 | 16.727 | 1.221 | 7 | 136 | 1.364 (8,2%) |
| Toxoplasmose gestacional (TOXG) | 2023, 2024 | 30.415 | 1.894 | 14 | 89 | 1.997 (6,6%) |
| Hanseníase (HANS) | 2023, 2024 | 59.746 | 2.798 | 23 | 743 | 3.564 (6,0%) |
| Malária (MALA) | 2023, 2024 | 5.831 | 271 | 3 | 19 | 293 (5,0%) |
| Doença de Chagas aguda (CHAG) | 2023, 2024 | 12.773 | 608 | 1 | 1 | 610 (4,8%) |
| Leishmaniose tegumentar americana (LTAN) | 2023, 2024 | 25.583 | 977 | 22 | 213 | 1.212 (4,7%) |
| Intoxicação exógena (IEXO) | 2008 | 33.505 | 1.159 | 0 | 221 | 1.380 (4,1%) |
| Paralisia flácida aguda (PFAN) | 2023, 2024 | 1.188 | 44 | 0 | 1 | 45 (3,8%) |
| Surtos de doenças transmitidas por alimentos (SDTA) | 2023, 2024 | 2.493 | 55 | 0 | 3 | 58 (2,3%) |
| Meningite (MENI) | 2023, 2024 | 52.107 | 994 | 38 | 101 | 1.133 (2,2%) |
| Leptospirose (LEPT) | 2023, 2024 | 48.397 | 886 | 10 | 80 | 976 (2,0%) |
| Febre tifoide (FTIF) | 2023, 2024 | 730 | 14 | 0 | 0 | 14 (1,9%) |
| Rotavírus (ROTA) | 2023, 2024 | 3.465 | 49 | 2 | 4 | 55 (1,6%) |
| Tétano acidental (TETA) | 2023, 2024 | 1.144 | 12 | 1 | 1 | 14 (1,2%) |
| Difteria (DIFT) | 2023, 2024 | 115 | 1 | 0 | 0 | 1 (0,9%) |
| Febre maculosa (FMAC) | 2023, 2024 | 27.904 | 167 | 7 | 57 | 231 (0,8%) |
| Acidente por animais peçonhentos (ANIM) | 2007 | 103.757 | 267 | 392 | 3 | 662 (0,6%) |
| Violência interpessoal/autoprovocada (VIOL) | 2009 | 39.976 | 201 | 0 | 0 | 201 (0,5%) |
| Atendimento antirrábico (ANTR) | 2007 | 512.911 | 773 | 1.534 | 93 | 2.400 (0,5%) |
| Hantavirose (HANT) | 2023, 2024 | 2.282 | 0 | 10 | 0 | 10 (0,4%) |
| Coqueluche (COQU) | 2023, 2024 | 27.531 | 91 | 9 | 18 | 118 (0,4%) |
| Acidente de trabalho com material biológico (ACBI) | 2021 | 68.097 | 152 | 0 | 0 | 152 (0,2%) |
| Tracoma (inquérito) (TRAC) | 2023, 2024 | 3.519 | 0 | 6 | 0 | 6 (0,2%) |
| Tracoma (notificação) (NTRA) | 2023, 2024 | 3.337 | 0 | 3 | 0 | 3 (0,1%) |
| Zika vírus (ZIKA) | 2023, 2024 | 79.315 | 0 | 54 | 0 | 54 (0,1%) |
| Acidente de trabalho grave (ACGR) | 2010 | 44.767 | 23 | 0 | 0 | 23 (0,1%) |
| Esporotricose (ESPO) | 2021, 2022 | 14.719 | 6 | 0 | 0 | 6 (0,0%) |
| Chikungunya (CHIK) | 2020 | 112.481 | 0 | 0 | 0 | 0 |
| Cólera (COLE) | 2024 | 0 | 0 | 0 | 0 | 0 |
| Dengue (DENG) | 2017 | 239.395 | 0 | 0 | 0 | 0 |
| Peste (PEST) | 2023, 2024 | 1 | 0 | 0 | 0 | 0 |
| Raiva humana (RAIV) | 2023, 2024 | 19 | 0 | 0 | 0 | 0 |
| Tétano neonatal (TETN) | 2023, 2024 | 6 | 0 | 0 | 0 | 0 |
| Tuberculose (TUBE) | 2020 | 86.332 | 0 | 0 | 0 | 0 |
| Síndrome respiratória aguda grave (SRAG) | 2019 | 48.941 | 0 | 0 | 0 | 0 |

- **Diferem em 38 dos 46 agravos** do painel. Dengue, chikungunya, tuberculose e SRAG não diferem nos anos vistos: nesses
  arquivos (na dengue, nos de Roraima) há fichas cuja data de notificação é de outro ano, sinal de que a separação por ano segue outra data.
- **Limites:** um ou dois anos por agravo. Os arquivos maiores foram vistos só num ano antigo e menor (dengue, antirrábico,
  animais peçonhentos, violência, intoxicação, acidente de trabalho). **Cólera não foi verificada:** o arquivo de 2024 não tem
  fichas. Peste, raiva e tétano neonatal têm menos de 20 fichas e não permitem concluir.
- Em Roraima (dengue 2018 a 2026, chikungunya e zika 2026) a diferença é zero.
