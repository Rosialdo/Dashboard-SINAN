# Plano — ISSUE #125: HIV, aids e sífilis no catálogo e no site publicado

**Objetivo:** dar nome, rótulos e regra de contagem aos nove arquivos de HIV, aids e sífilis e liberá-los no site publicado
sem que nenhum total de 1 a 4 casos por município apareça ou possa ser calculado na mesma resposta.

**Decisão (23/12/2026):** esses agravos podem ser publicados, com os totais de 1 a 4 por município como "menos de 5". Aqui o
próprio diagnóstico é sensível: a regra da ISSUE #53 protege só as variáveis sensíveis, não o total. O modo local e os outros
agravos não mudam.

## Critérios de aceite

1. O catálogo mostra os nomes, não as siglas.
2. Um ano fechado comparado com o TabNet, com as diferenças explicadas.
3. No site publicado, nenhum total de 1 a 4 por município no mapa, tabela, gráficos, textos, tabulação ou planilhas, também com
   filtro de período, sexo e idade; a incidência não permite calcular o número.
4. Testes dessas telas e planilhas com fichas inventadas; o modo local continua exato.
5. "Sobre os dados", §7.5, README e CLAUDE.md explicam a regra.
6. A lista de download do servidor **não** muda nesta PR (passo posterior à revisão e ao merge).

## Catálogo

Fontes: dicionários de dados do SINAN (`Docs_TAB_SINAN.zip`, no FTP do DATASUS, pasta `SINAN/DOCS`), formulários do TabNet e os
arquivos de 2022, conferidos em 26/12/2026.

| Sigla | Nome | Confirmação | `.def` | Conta como caso | Evolução |
|---|---|---|---|---|---|
| `AIDA` | Aids em adultos | dicionário "AIDS ADULTO"; 13 anos ou mais no arquivo | `aidsnet.def` | toda ficha | `EVOLUCAO` |
| `AIDC` | Aids em crianças | dicionário "AIDS CRIANÇA"; menores de 13 | `aidscrinet.def` | toda ficha | `EVOLUCAO` |
| `HIVA` | HIV em adultos | dicionário "HIV ADULTO"; critério sempre 901, "HIV+" | `aidsnet.def` | toda ficha | `EVOLUCAO` |
| `HIVC` | HIV em crianças | dicionário "HIV CRIANÇA"; critério sempre 901 | `aidscrinet.def` | toda ficha | `EVOLUCAO` |
| `HIVE` | Crianças expostas ao HIV | dicionário "HIV CRIANÇA EXPOSTA"; CID Z20.6 | `notindivinet.def` | toda ficha (exposição, não infecção) | `EVOLUCAO`, quase sempre vazia |
| `HIVG` | HIV em gestantes | dicionário "GESTANTE HIV"; CID Z21 | `hivgestnet.def` | toda ficha | não tem |
| `SIFA` | Sífilis adquirida | TabNet "Sífilis Adquirida" usa `sifabr22.dbf`; CID A53.9. Não há dicionário próprio | `notindivinet.def` | `CLASSI_FIN` = 1 | `EVOLUCAO` |
| `SIFC` | Sífilis congênita | dicionário "SÍFILIS CONGÊNITA"; CID A50.9 | `sifilisnet.def` | toda ficha | `EVOLUCAO` |
| `SIFG` | Sífilis em gestantes | dicionário "SÍFILIS EM GESTANTE"; CID O98.1 | `gestsifnet.def` | toda ficha (`CLASSI_FIN` vazia nos anos vistos) | não tem |

- `HIVA` e `HIVC` têm as mesmas colunas de `AIDA` e `AIDC` (menos `ORIGEM`), por isso usam os mesmos rótulos. `HIVE` e `SIFA` têm as
  colunas da ficha genérica. O pacote do DATASUS não traz `.def` com nome próprio para nenhuma delas.
- **`AIDA` e `AIDC` misturam três sistemas** (`ORIGEM`: 1 Sinan, 2 SIM, 3 Siscel/Siclom). Em 2022, 45% das fichas de adultos não são do
  Sinan e vêm sem evolução. Nas do Sinan o ano do arquivo é o da notificação; nas outras, o do diagnóstico. A tela avisa.
- **Sífilis congênita:** `EVOLUCAO` 4 é aborto e 5 é natimorto (dicionário), mas o `.def` usa uma tabela que os junta em "Ign/Branco". O
  pacote do DATASUS traz a tabela própria desta ficha (`EVO_SC.CNV`), e o `.def` passa a apontar para ela. Não contam como óbito pelo agravo: são perdas fetais, com categoria própria na ficha.
- **Não confirmado:** os critérios 101, 601 e 902 de aids não estão no dicionário nem no `.cnv`. Aparecem como "Código N". Nos dados, 601
  só ocorre em fichas do SIM e 902 nas do Siscel/Siclom, mas isso não é definição oficial.

## A regra dos totais por município

**Um padrão só por UF.** Para o filtro escolhido (período, sexo, faixa, contagem, residência ou notificação), o servidor calcula os casos de
todos os municípios da UF e passa por `privacidade.cortar`, com o total da UF como número conhecido: 1 a 4 vira "menos de 5" e
os menores restantes viram "não mostrado" até a conta de menos não resolver. Se nem assim protege, nenhum município da UF aparece
("não mostrado", inclusive os zeros). UF de um só município (DF): de 1 a 4 é "menos de 5".

**Um só município com casos.** Os zeros dos outros diriam que o ano, o sexo e a confirmação do estado são todos dele. Nesse caso, nenhum município da UF
aparece, nem os zeros.

**Todo recorte por município só repete esse padrão.** Escolher um município mostra o que o mapa do estado mostra dele. Com vários municípios
ou uma regional, o total só aparece se todos estiverem à mostra no mapa (seria a soma deles). Assim, com os mesmos outros filtros, escolher
município não acrescenta nada ao mapa.

**Município de fora da área, código inexistente ou ignorado.** O padrão só conhece os municípios da UF. Um código fora dele vira "não mostrado", mesmo
que alguma ficha tenha UF e município trocados. As fichas com município ignorado não entram no corte (que soma só os listados) nem aparecem: contá-las
faria a proteção parecer maior do que é.

**O que não dá para proteger não aparece:** distribuições com município ou regional escolhidos, soma por regional, incidência suavizada (o
cálculo de cada município usa os casos de todos) e alerta da semana por município.

## Inventário (modo publicado, estes nove agravos)

| Saída | Sem município | Com município, regional ou DF |
|---|---|---|
| `/api/mapa` → `municipios` (mapa, tabela, dica, painel lateral, ordenação) | padrão da UF; escondidos no fim, em ordem alfabética; sem incidência | só os escolhidos, com o mesmo padrão |
| `/api/mapa` → `regionais`, suavizada, alerta | não saem | não saem |
| cor e legenda do mapa | a tela só recebe os números à mostra; escondido é hachurado | idem |
| `indicadores` (`visao`, `mapa`, `perfil`): casos, notificações, confirmados, incidência | exatos, da UF | só a contagem escolhida, se à mostra; o resto "não mostrado" |
| `indicadores`: variação, última notificação, em aberto, descartados, óbitos, hospitalização | regra da #53 | não saem |
| `/api/visao` → semana, faixa histórica, mês | exatos, da UF | não saem (já era assim) |
| `/api/visao` → ano | exato, da UF | não sai |
| `/api/perfil` (pirâmide, raça/cor e todos os quadros) | exatos; sensíveis pela #53 | não saem |
| `/api/variavel` | idem | nenhuma variável |
| `/api/qualidade` (total e prazos, com contagens) | exatos, da UF | não saem |
| `/api/atencao` | nível e casos da UF; sem a lista de municípios acima | o agravo não entra na lista; a tela diz por quê |
| `/api/exportar?formato=municipios` | mesmo padrão, com o texto na coluna de casos | idem |
| `/api/exportar?formato=regionais` | recusada, com explicação | recusada |
| `/api/registros`, `/api/tabulacao`, `/api/dados`, outras exportações | já recusados | já recusados |
| `/api/meta`, `/api/geo`, `/api/variaveis` | não têm contagem por município | – |

**DF com outra UF.** Se o DF tiver de 1 a 4 casos, o total da área menos as linhas da outra UF o entregaria. O mesmo acontece se só o DF tem casos na área. Nesses casos o recorte inteiro
segue a coluna da direita.

## Variáveis sensíveis próprias

Nestas fichas a regra se inverte: **toda variável é sensível** (corte da #53 no recorte estadual), menos sexo, idade, raça/cor, escolaridade,
zona de residência e classificação final. A varredura dos rótulos achou categoria de exposição, relações sexuais, uso de droga
injetável, transfusão, hemofilia, acidente de trabalho, transmissão vertical, exames de HIV, antirretrovirais, doenças associadas, critério
óbito, desfecho da gravidez, tratamento do parceiro e "Presidiário" na ocupação: quase toda a ficha. Uma lista de exceções curta não
deixa um campo novo escapar.

**Resposta rara esconde o quadro inteiro.** O corte da #53 supõe que a resposta escondida como complemento não sai exata em outro lugar. Sai: 12 homens
com gestante "Não se aplica" aparecem na pirâmide, e o total menos os 12 e menos o que está à mostra entrega o número de 1 a 4. Nestes nove agravos, se
alguma resposta tem de 1 a 4 casos, o quadro sensível não aparece e não sobra número de onde subtrair. `privacidade.cortar` não muda, nem os outros agravos.

**Quadros que repetem outro com agrupamento diferente** entregariam o número pela diferença. No site publicado fica um de cada grupo:

| Fica | Sai |
|---|---|
| forma de infecção resumida (`cathiern.cnv`) | a detalhada e as perguntas de que ela sai: relações sexuais, droga, hemofilia, transfusão, acidente, transmissão vertical |
| critério de confirmação | "Caso identificado pela declaração de óbito" |
| evolução (sífilis congênita) | diagnóstico final e critério "aborto/natimorto" |
| parceiro tratado e tratamento da mãe | esquema e motivo do parceiro (sífilis em gestantes); critérios "parceiro" e "mãe" (sífilis congênita) |
| idade da mãe em faixas; ocupação | idade detalhada; "Ocupação informada?" |

## Tarefas (teste primeiro; pytest, ruff, commit)

1. Catálogo, rótulos de aborto e natimorto: `tests/test_hiv_sifilis.py`.
2. Regra no servidor (`servicos.py`, rotas) e variáveis sensíveis: `tests/test_publicacao_hiv_sifilis.py`, com o teste adversarial.
3. Telas: `kpis.js`, `mapa.js`, `visao.js`, `perfil.js`, `qualidade.js`, `atencao.js` (fora das linhas 12 a 19, da ISSUE #132);
   `tests/test_hiv_sifilis_navegador.py`.
4. Comparação com o TabNet (abaixo).
5. `sobre.js`, §7.5, README, CLAUDE.md.

**Teste adversarial.** (a) Percorre todas as rotas do modo publicado, com cada município, regional e filtro, e procura números de 1 a 4 em
contexto municipal; (b) troca fichas entre dois
municípios escondidos, sem mudar o total da UF: **todas** as respostas têm de sair idênticas. Se qualquer rota, ordem, taxa ou texto
dependesse do número escondido, a resposta mudaria, e quem cruzasse rotas diferentes com os mesmos filtros separaria os dois casos; (c) faz o mesmo
no estado, mudando uma resposta rara de 1 a 4 com os outros quadros iguais.

## Comparação com o TabNet

Ano fechado 2022, por residência, Brasil e Roraima. Sífilis: `CLASSI_FIN` e totais, no TabNet do DATASUS. Aids: tabulação do Ministério, que conta por ano de
**diagnóstico** e junta adultos e crianças; por isso a diferença é medida, não igualada. HIV não tem tabulação pública encontrada. O resultado vai para a PR.

## Riscos que sobram

- Comparar pedidos com filtros diferentes (períodos, sexos, faixas, contagens, UFs) ainda pode levar a um número pequeno; risco já aceito na §7.5.
- "Menos de 5" já diz que há de 1 a 4 casos no município; é o que a decisão prevê.
- Perde-se o perfil e a série por ano dos municípios grandes. Dá para ver o total ano a ano escolhendo um ano de cada vez.
- No arquivo de aids, ano de notificação e de diagnóstico se misturam; a tela avisa.

## Fora do escopo

Lista de download do servidor (depois do merge), HIV dentro da ficha de tuberculose (#123), publicação da soma por regional, retirada de
fichas de outros sistemas em aids.
