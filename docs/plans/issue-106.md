# Plano — ISSUE #106: curva por semana e faixa histórica contam o fim do ano do mesmo jeito

**Objetivo:** na Visão geral, sem intervalo de semanas, a curva e a faixa histórica contam as fichas com a mesma regra. Antes,
a faixa somava fichas que a curva deixava de fora, e o ano parecia mais baixo do que foi.

**Regra única:** em cada ano epidemiológico contam as fichas notificadas do ano anterior (semana 1, em dezembro) até o ano
seguinte, nos arquivos baixados.

## Critérios de aceite

1. Verificado em quais agravos o ano epidemiológico difere do ano do arquivo (tabela no fim).
2. Com o arquivo do ano seguinte baixado, curva e faixa usam a mesma regra.
3. Teste com fichas notificadas em janeiro do ano seguinte (2 no próprio ano e 3 em janeiro: curva 5, faixa 5 a 5).
   Depois da revisão: também a semana 1 notificada em dezembro (5 e 3: 8 e 8 a 8) e as fichas de dois anos depois (15 e 15 a 15).
4. "Sobre os dados" explica a regra e por que a soma da curva pode ser diferente do total de casos.

## Decisões

- **Onde:** `servicos.curva_semanal`, usada por `api_visao` e por `atencao_item`, e `canal_endemico`. O limite do ano seguinte
  é uma opção do filtro (`Filtro.ate_ano_seguinte`), desligada por padrão: `cq.por_semana` não muda para a exportação e os outros.
- **Por que só até o ano seguinte:** é a janela que `anos_epi_cobertos` já usa para dizer que um ano está completo. Um ano antigo
  já recebeu fichas de vários anos depois; o último, não. Contá-las só nos antigos criava uma queda que não existiu.
- **Anos epidêmicos seguem a mesma regra:** o total do ano é a soma das semanas que a faixa usa. Com a regra antiga, um ano podia
  sair da faixa só por ter tido mais tempo para receber fichas (dermatoses ocupacionais: 2019 deixa de ser excluído).
- **"Exige atenção esta semana"** passa a contar os casos da semana com `curva_semanal`, a mesma regra da faixa com que compara.
- **Nenhum ano novo na curva:** o ano seguinte nunca vira linha. E, se o próprio primeiro ou último ano não
  está baixado para a área, não se busca o arquivo vizinho: as poucas fichas que estão nele não podem parecer o ano inteiro.
- **Ano seguinte baixado só em parte das UFs:** as fichas que existem são somadas. É o que a curva já faz nos anos do meio do
  período, e assim um ano tem a mesma linha sozinho ou num período maior. `semanas_encerradas` já não dá esse ano como completo.
  Exceção: se falta o arquivo do próprio último ano em alguma UF, vale a decisão anterior e nada é somado ao ano sozinho; a
  tela avisa que os dados dele não foram baixados para a área.
- **Com intervalo de semanas nada muda** (assunto da #103), nem a escolha dos anos epidêmicos: esse caminho faz a consulta de antes.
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

1. Testes em `tests/test_canal_integracao.py`, com DuckDB de verdade: caso da issue; semana 1 em dezembro, também no ano mais
   antigo da faixa; fichas de dois anos depois; anos epidêmicos; "Exige atenção"; ano igual sozinho ou num período; sem o
   arquivo seguinte; arquivo só em parte das UFs; último ano não baixado; intervalo de semanas igual; site publicado.
2. `servicos.curva_semanal`, `canal_endemico`, `atencao_item` e `api_visao`.
3. "Sobre os dados" e teste do texto.
4. Conferência na tela, claro e escuro, com dados inventados.

## Riscos

- A soma da curva pode deixar de ser igual ao total de casos do período (que é pelo ano de notificação). Já era assim: as
  fichas de semanas do ano anterior nunca entraram na curva. Agora está explicado na tela.
- **Números da faixa já mostrados mudam** (aceito pelo grupo). A tabela seguinte mede quanto.
- Em doenças de evolução lenta, a curva e a faixa deixam de fora as fichas muito tardias: mostram menos casos do que houve, mas
  comparam anos com o mesmo tempo de espera.

## Quanto a faixa muda

Brasil, período 2024, todas as notificações, arquivos de 2016 a 2025. "Mediana" é a soma da mediana das semanas 1 a 52.

| Agravo | Mediana antes | Mediana depois | Mudança |
|---|--:|--:|--:|
| Câncer relacionado ao trabalho | 637 | 306 | −52,0% |
| Pneumoconioses | 199 | 157 | −21,1% |
| LER/DORT (LERD) | 7.213 | 6.430 | −10,9% |
| Transtornos mentais relacionados ao trabalho | 1.925,5 | 1.753,5 | −8,9% |
| Doença de Creutzfeldt-Jakob | 141 | 137 | −2,8% |
| Perda auditiva induzida por ruído | 489 | 480,5 | −1,7% |
| Esquistossomose | 3.124 | 3.099 | −0,8% |
| Leishmaniose visceral | 8.238 | 8.207 | −0,4% |
| Hanseníase | 30.122 | 30.023 | −0,3% |
| Toxoplasmose gestacional | 11.035 | 11.015 | −0,2% |
| Doença de Chagas aguda | 4.220 | 4.220 | 0 |
| Hantavirose | 971 | 971 | 0 |
| Dermatoses ocupacionais | 338 | 352 | +4,1% (2019 volta a contar) |

Os outros agravos não foram medidos. Na curva de 2024 a mudança desta etapa foi de até 3 fichas, na semana 1. Animais
peçonhentos e antirrábico, com mais fichas de dezembro na tabela do fim, devem mudar mais nessa semana, mas não foram medidos.
**Roraima:** dengue, chikungunya e zika não mudam em nenhum período (curva e faixa, sem intervalo e com as semanas 1 a 20 e 40 a 53).

## Fora do escopo

- **Alerta por município** (`alerta_municipios`, #107): tem histórico próprio e continua com a regra antiga. Vale para o mapa e
  para a lista de municípios em "Exige atenção".
- **Semanas 1 sem o arquivo do ano anterior:** podem parecer mais baixas; está em "Sobre os dados".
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
