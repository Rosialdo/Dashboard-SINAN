# Plano — ISSUE #53: contagens menores que 5 no site publicado

**Objetivo:** no site publicado, sem município escolhido, contagens de 1 a 4 de variáveis sensíveis viram "menos de 5",
sem que dê para descobrir o número pela diferença.

**Decisão (22/12/2026):** o corte vale só no site publicado, só para as variáveis sensíveis (gestação, evolução do
caso, hospitalização, doença relacionada ao trabalho) e só no recorte estadual. O resto continua exato. O modo local não
muda. Com município ou regional escolhidos, essas variáveis continuam sem aparecer. A decisão não libera recorte por
unidade de saúde no site publicado.

## Critérios de aceite

1. Inventário de tudo o que entrega número de variável sensível no site publicado (abaixo), cada caso tratado.
2. O corte é feito no servidor: o valor de 1 a 4 não sai no JSON nem em arquivo, nem por percentual, taxa, letalidade
   ou variação. Zero continua zero.
3. Supressão complementar: outra categoria é escondida quando o total permitiria a conta de menos, também entre quadros
   que repetem o mesmo número. O risco entre pedidos com filtros diferentes fica documentado.
4. A tela diz "menos de 5" ou "não mostrado", explica o motivo e continua legível por leitor de tela.
5. Regra num lugar só, com testes, inclusive um que percorre as rotas do modo publicado.
6. "Sobre os dados", §7.5 e item 29 do roadmap atualizados.

## Inventário (modo publicado, sem município)

| Rota | Número sensível | Tela | Tratamento |
|---|---|---|---|
| `/api/visao`, `/api/mapa`, `/api/perfil` → `indicadores` | óbitos, óbitos em investigação, letalidade, hospitalizados, base da hospitalização | quadros do topo; painel lateral do mapa | corte ligado ao quadro correspondente do perfil |
| idem → `indicadores.variacao.obitos` | razão entre os óbitos de dois anos | quadro de óbitos | **não sai**: com os óbitos do ano na mesma tela, entrega os do ano anterior até a mesma semana |
| `/api/visao` → `ano[].obitos` | óbitos por ano | nenhuma | **não sai** (a tela nunca usou) |
| `/api/perfil` → `evolucao`, `hospitalizado` | quadros | perfil | corte com complemento |
| `/api/perfil` → `criterio` (difteria, paralisia flácida e raiva) | respostas que citam morte | perfil | corte com complemento |
| `/api/variavel` (campos em que `servicos.sensivel` é verdadeiro) | distribuição | outras variáveis | corte com complemento |
| `/api/mapa` → `municipios`, `regionais` | nenhum (óbitos já não saem) | mapa e tabela | sem mudança |
| `/api/exportar?formato=municipios` ou `regionais` | nenhum (óbitos já não saem) | botões de baixar | sem mudança |
| `/api/exportar` (outros), `/api/registros`, `/api/tabulacao`, `/api/dados` | – | – | já recusados (403 ou 404) |
| `/api/visao` → semana, mês, canal; `/api/atencao`; `/api/qualidade` | nenhum: casos, fichas em aberto e prazos não são variáveis sensíveis | – | sem mudança |
| `/api/meta`, `/api/geo`, `/api/variaveis` | nenhum | – | sem mudança |

Uma regional ou vários municípios chegam ao servidor como lista em `mun` e já caem em `Contexto.restrito`: nada
sensível aparece. O inventário achou os mesmos assuntos sob **outros nomes de campo**, fora de `CAMPOS_SENSIVEIS` e por isso
visíveis até por município: hospitalização (`ATE_HOSPIT`, `CS_HOSPITA`, `STHOSPITAL`, `TRA_HOSP`), evolução (`SITUA_9_M`
e `SITUA_12_M` da tuberculose, `CON_AUTOPS` da hantavirose) e trabalho (`REL_TRAB` da violência). Entram na lista.

A revisão da PR (23/12/2026) achou mais campos, também incluídos. Cada nome aparece com um só sentido nas fichas do painel:

| Assunto | Campo | Ficha | Resposta que revela |
|---|---|---|---|
| Hospitalização | `CS_TIPO`, `ATENDIMENT`, `TPATENDE` | cólera, febre tifoide, intoxicação | "Hospitalar" |
| Hospitalização | `REGIME` | acidente grave e doenças do trabalho | "Hospitalar" |
| Hospitalização | `ENC_SAUDE` | violência | "Internação Hosp." |
| Gestação | `CONS_GRAV`, `CONS_ABORT`, `PROC_ABORT` | violência | "Sim" |
| Trabalho | `REL_CAT` | violência | "Sim": houve comunicação de acidente de trabalho |
| Trabalho | `CAT` | só intoxicação | "Sim": o mesmo que `REL_CAT` |
| Trabalho | `LOC_EXPO` | só intoxicação | "Ambiente de trabalho" e "Trajeto do trabalho" |
| Morte | `LAB_CELEBR`, `LAB_MEDULA`, `LAB_INTEST` | paralisia flácida | "Sim": amostra de cérebro, medula ou intestino, colhida na necrópsia |
| Hospitalização | `STVENTILA`, `TRA_MECANI` | só botulismo; só hantavirose | "Sim": ventilação mecânica, feita com a pessoa internada |
| Trabalho | `REL_PATRAO` | só violência | "Sim": o agressor é o patrão ou chefe |
| Trabalho | `VIOL_INFAN` | só violência | "Sim": trabalho infantil |

**Decisão complementar (23/12/2026):** as três últimas linhas (ventilação mecânica, patrão ou chefe e trabalho infantil)
tinham ficado exatas e passam a seguir a regra, numa PR depois da #120. O custo é que esses quadros somem com município
escolhido.

`CAT` também existe nas fichas de acidente e doença do trabalho, onde continua exato: ali todo caso já é do trabalho. Por
isso a regra é por agravo (`servicos.SENSIVEIS_NO_AGRAVO`). `LOC_EXPO` entra porque, na intoxicação, o rótulo oficial de
`DOENCA_TRA` é "Exposição trabalho": os dois campos dizem quase a mesma coisa. O custo é que o quadro do local de exposição
inteiro, com residência e escola, some com município escolhido.

Casos de fronteira:

- `TPUNIHOSP` (dengue), tipo da unidade onde a pessoa foi internada: **sensível**. Só tem resposta para quem foi internado.
- `CIRCUNSTAN` (intoxicação), com "Tentativa de aborto", e `TP_CAUSA` (tétano), com "Abortamento séptico": **sensíveis**,
  porque a resposta diz que a pessoa estava ou esteve grávida. O custo é que o quadro inteiro some com município escolhido.
- `NU_GESTA` (tétano neonatal), número de gestações da mãe: **exato**. O caso é o recém-nascido e toda mãe da ficha esteve
  grávida, então o número não revela uma gestação. O mesmo vale para as consultas de pré-natal e o local do parto.

**Varredura completa (23/12/2026):** foram lidos o rótulo e as respostas de todos os campos com categorias, em todos os
agravos do site publicado. Os que falam de gestação, morte, internação ou trabalho e ficam **exatos**:

| Campo | Ficha | Por que fica exato |
|---|---|---|
| `CAT`, `SIT_TRAB`, `NUTEMPO`, `TPTEMPO`, `MAIS_TRAB`, `TRAB_DOE`, `AFAST_TRAB`, `MUDA_TRAB` | acidente e doenças do trabalho | todo caso já é do trabalho |
| `SIT_TRAB` | intoxicação | é a situação no mercado de trabalho (empregado, aposentado), não a causa |
| `AMBIENTE`, `CON_AMBIEN`, `CS_LOCAL`, `DS_INF_LOC`, `STTRABALHO` | febre maculosa, hantavirose, leptospirose, tétanos, surto por alimentos, botulismo | é o lugar provável da infecção ou da refeição |
| `CONTATO`, `FC_CONTATO`, `ANT_CONT_N`, `ANT_TIPOCO` | febre tifoide, cólera, coqueluche, meningite, difteria | é o lugar do contato com outro doente, inclusive "Hospital" |
| `NU_GESTA`, `NUM_CON_N`, `CS_NASCIDO`, `CS_ATEND_N` | tétano neonatal | gestação e parto da mãe, que toda ficha tem |
| `CON_PROVAV` ("Vertical"), `MAECHAGA`, `VIA_1` a `VIA_3` ("Transplacentária") | Chagas, intoxicação | dizem respeito à mãe do caso, como no tétano neonatal |
| `TPUNINOT`, `INSTITUCIO`, `TP_PRO_PRE` | dengue, tuberculose, doença por alimentos | unidade que notificou, moradia em instituição e local de preparo da comida, não internação |
| `TRA_VASOAT`, `TRA_CPAP` | hantavirose | drogas vasoativas e CPAP/BIPAP: parecidos com a ventilação mecânica, mas não entraram na decisão de 23/12/2026 |
| `ENC_IML`, `CONS_SUIC` | violência | exame no IML também é feito em pessoa viva; tentativa de suicídio não é morte |
| `CONDIC_ANI`, `FIM_ANIMAL` | antirrábico | é o animal |

**Quadros que citam morte (decisão de 23/12/2026): seguem a mesma regra.** São `CRITERIO` (paralisia flácida "Óbito";
difteria "Morte Pós Clínica Compatível" e "Necrópsia"; raiva humana "Óbito c/clín.compat."), `CS_ORIGEM` (tétano neonatal)
e `TP_ORIGEM` (tétano acidental), com "Declaração de Óbito", e `TRATAMENTO` (tuberculose), com "Pós óbito". A busca nos
rótulos oficiais de todos os agravos não achou outros. `servicos.sensivel(agravo, campo)` decide pelas respostas da ficha
de cada agravo, então o critério da dengue, por exemplo, continua exato. O critério também sai em `/api/perfil`
(`criterio`), que segue a regra nos três agravos; nenhum indicador o usa. Ficam de fora `CONDIC_ANI` (antirrábico), que fala
da morte do animal, e `DT_OBITO`, que nenhuma tela lista.

## A regra (`sinan/api/privacidade.py`)

`cortar(linhas) -> linhas | None`, com `linhas = [{"valor", "casos", ...}]`:

- Valor de 1 a 4: `casos: null, oculto: "menos de 5"`.
- Complemento: as menores categorias restantes viram `casos: null, oculto: "não mostrado"`, até que a soma escondida
  (que qualquer um calcula pelo total) seja compatível com **qualquer** valor de 1 a 4 em cada categoria cortada. Esconder
  só a segunda menor nem sempre basta: 1 + 5 = 6 só tem uma solução, e o complemento não passa do menor valor à mostra.
- Se nem escondendo tudo a conta fecha (total pequeno), devolve `None` e o quadro inteiro não aparece.
- Escondidas vão para o fim, em ordem alfabética: a posição na lista não pode revelar o tamanho.

**Indicadores** (`servicos.proteger_indicadores`): óbitos, óbitos em investigação e hospitalizados repetem linhas dos
quadros, mas sempre sobre os confirmados (em investigação: os prováveis), enquanto o quadro segue a contagem escolhida.
Só aparecem se a linha estiver à mostra nos dois quadros (o da contagem escolhida e o da contagem do indicador) e se a
diferença entre eles não for de 1 a 4: com 12 óbitos no quadro e 10 no indicador, sairiam 2. Quando não aparecem,
`indicadores.ocultos` traz o texto. O indicador é "não mostrado" mesmo quando é zero em dois casos:

- o quadro inteiro foi escondido: mostrar só o zero diria que nos outros casos houve óbito;
- os totais das duas contagens diferem de 1 a 4: com 101 notificações, 100 confirmadas e zero óbito entre elas, o "menos
  de 5" do quadro só poderia ser 1.

Um indicador de 1 a 4 ao lado de um quadro que mostra 5 ou mais também é "não mostrado", porque "menos de 5" daria um piso
para ele. Um teste de força bruta confere quadro e indicador juntos. O de hospitalizados segue a regra também quando nenhum
confirmado tem resposta, desde que o quadro do filtro tenha alguma.

## Passos

1. `privacidade.cortar` e testes (0, 1, 4, 5, um pequeno, vários, total pequeno, e força bruta: nenhuma tabela
   publicada admite uma só solução).
2. `processar.e_obito`, `servicos.proteger_indicadores`, `servicos.quadro_sensivel`, rotas, novos campos sensíveis;
   testes das rotas, das exportações e do modo local.
3. Tela: `kpis.js`, `barras.js`, `perfil.js`, `variaveis.js` e `mapa.js` (só o painel lateral); teste no navegador.
4. `sobre.js`, README, §7.5 e item 29.

## Riscos que sobram

- **Pedidos com filtros diferentes.** Quem comparar períodos, sexos, faixas, contagens ou UFs (2023–2024 menos 2023, por
  exemplo) ainda pode chegar a um número pequeno. Fechar isso exigiria guardar e comparar todos os pedidos.
- **Casos raros com a contagem "Notificações".** Na força bruta com três respostas no quadro, 12 de cerca de 12 mil saídas
  (todas com 60 confirmados em 70 fichas) ainda deixam um só valor possível para um "menos de 5" em "Cura", "Não" ou "Não
  informado". Com óbito ou "Sim" isso só apareceu com 20 fichas no total. Fechar esses casos complicaria a regra.
- O DATASUS publica as fichas e o TabNet os números exatos: o corte tira a facilidade, não o acesso.
- Os quadros cortados podem não bater com o TabNet linha a linha; o total continua exato.

## Fora do escopo

Corte em contagens não sensíveis (casos, raça/cor, faixa etária), recorte por unidade no site publicado, contagem semanal
por município (D7), mudança no modo local.
