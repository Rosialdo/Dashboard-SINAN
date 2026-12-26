# Painel SES-RR × nosso painel: análise para gerentes de UBS

Data: 17/11/2026. Complementa `2026-11-analise-e-roadmap.md`; os itens N12, N13, N14 e N22 citados
aqui são os daquele documento.

**Público-alvo:** gerentes e coordenadores de Unidades Básicas de Saúde (UBS) de Roraima, que precisam
decidir ações no próprio território (busca ativa, bloqueio, remanejamento de equipe, cobrança de
encerramento de casos).

**Como o painel oficial foi lido.** A página <https://vigilancia.saude.rr.gov.br/pagina-monitora-sinan/>
é um site WordPress que só embute relatórios Power BI, então uma leitura simples da página não traz
nenhum dado. O Power BI foi aberto num navegador sem janela, com capturas de tela
(`capturas/ses-rr-*.png`). Foram vistas as duas páginas do painel **SINAN**, a capa de **Arboviroses**
e o painel de **Malária**. **Não foram abertos** os subpainéis de dengue, chikungunya, oropouche e zika
(atrás do botão "Acessar"), nem os de tuberculose e IST/AIDS. Também não foi testado se o Power BI
permite exportar. Nada abaixo sobre essas partes é afirmado.

**Atualização de 23/12/2026:** esses subpainéis foram abertos e o FTP foi conferido. O resultado está na
[seção 7](#7-subpainéis-da-ses-rr-e-oropouche-no-ftp-22-e-23122026).

## Resumo executivo

1. O painel da SES-RR é **estadual e descritivo**. Ele conta notificações por semana, sexo, raça e
   idade, filtra por município e agravo, e é atualizado todo dia ("Atualizado em 17/11/2026 03:12").
2. Para o gerente de UBS faltam quatro coisas: **recorte por unidade**, **taxas e limiares** (saber o
   que está acima do esperado), **indicadores de qualidade da notificação** e uma **lista do que fazer**.
3. Nosso painel já tem taxas de incidência, separação entre confirmados e notificados, textos em
   linguagem simples e mapa. As fraquezas são **dados atrasados** (o FTP do DATASUS sai bem depois da
   base estadual) e **nenhum uso do campo da unidade notificadora** (`ID_UNIDADE`, que já está nos
   nossos Parquet).
4. Há ganho rápido sem nenhuma base nova: indicadores de qualidade por unidade (prazos e completude de
   campos) e **casos em aberto há mais de 60 dias**, todos calculáveis com campos que já temos.
5. O território adscrito real, a lista nominal de pendências e dados em dia dependem de **base estadual
   identificada, e-SUS APS e CNES, com aval do encarregado de dados**. Isso fica fora do modo publicado.

## 1. Diagnóstico do painel atual

**O que existe** (só o que foi visto):

| Painel | Filtros | Visualizações | Observações |
|---|---|---|---|
| SINAN (2010–2026) | Ano (vários anos com CTRL), Município de notificação, Município de residência, Agravo/Doença | Barras de notificações por semana epidemiológica com total (18.562 em 2026); linha por semana para comparar anos; rosca por sexo; barras por raça; pirâmide etária; barras de Classificação final, Critério e Evolução | **49 agravos**, em maiúsculas e com erro de acentuação ("DOENÃA AGUDA PELO V═RUS ZIKA"). A lista mistura agravos de notificação com diagnósticos sindrômicos de IST (candidíase, tricomoníase). Dengue, chikungunya e malária não estão nela. O filtro de município inclui cidades de fora de RR (Manaus, Cuiabá, Maceió…). A página 2 tem duas tabelas soltas "ano / NU_ANO" (2001–2020, total 430.816), que parecem sobra de desenvolvimento |
| Arboviroses (2015–2026) | — | Capa com 4 botões: dengue (com "diagrama de controle"), chikungunya, oropouche ("Novo!") e zika | Subpainéis abertos em 22/12/2026: ver a seção 7 |
| Malária (dados do SIVEP-Malária, não do SINAN) | Abas Município de notificação / **de infecção**; UF, município, ano/mês; botões Confirmados / Descartados / Notificados | Números grandes por espécie (vivax, falciparum, mista); ocupação (agricultura, garimpo…); raça (75,9% indígena); idade; escolaridade; semanas; linha do tempo; **mapa**; tabela por município | É o mais rico. Ter o local de infecção e a ocupação é muito bom para a ação no território |

**Avaliação do ponto de vista do gerente de UBS:**

| Pontos fortes | Pontos fracos |
|---|---|
| Atualização diária a partir da base estadual | **Não há recorte por unidade nem por território**. O menor nível é o município, e Boa Vista concentra quase tudo |
| Série longa e comparação entre anos | **Só contagens**, sem taxa e sem limiar: o gerente não sabe se 30 casos é muito |
| Separa município de notificação e de residência | Classificação final, critério e evolução aparecem como **códigos** ("1", "2", "(Blank)": 13.589), e uma nota manda consultar o dicionário |
| Malária com local de infecção e ocupação | **Nenhum indicador de qualidade**, apesar de o próprio portal ter uma página de PQA-VS |
| Visual limpo e consistente | As últimas semanas caem (179 casos na semana 43, quase nada na 44) **sem aviso de atraso de notificação**, o que dá falsa impressão de queda |
| | Não há alertas nem lista do que fazer. A pirâmide etária publica contagens pequenas (48, 80) sem supressão |

## 2. Comparação com o nosso projeto

| Funcionalidade | Painel SES-RR | Nosso projeto | Lacuna / oportunidade |
|---|---|---|---|
| Fonte e atraso | Base estadual, atualizada todo dia | FTP do DATASUS: arquivos preliminares, com semanas ou meses de atraso | **Maior desvantagem nossa.** Pedir à SES uma exportação agregada periódica |
| Agravos | 49 do SINAN + painéis próprios (arboviroses, malária, oropouche) | Catálogo do FTP: dengue, chikungunya, zika, TB, hanseníase, violência…; malária tem aviso de que vem do SIVEP | Oropouche e malária (SIVEP) não estão no FTP do SINAN (oropouche conferido em 22/12/2026, seção 7) |
| Recorte | Município de notificação e de residência | Município de residência ou de notificação, várias UFs | **`ID_UNIDADE` existe nos nossos Parquet e não é usado** |
| Taxas | Não | Incidência por 100 mil e mapa colorido | Mantemos a vantagem |
| Confirmado × notificado | Só na malária | Sim, com regras por agravo | Mantemos |
| Linguagem | Códigos crus | Rótulos amigáveis ("Não informado") | Mantemos |
| Comparação entre anos | Curva por ano (CTRL) | Curva semanal por ano | Equivalente |
| Limiar / canal endêmico | Só no subpainel de dengue, para o estado inteiro (visto em 22/12/2026, seção 7) | Feito (N12/N13), por estado e por município (no site publicado, o gráfico é só por estado); método aguarda a vigilância | Mantemos a vantagem |
| Qualidade da notificação | Não | Não | **Oportunidade para os dois** |
| Casos em aberto | Não | Não | Dá para fazer com `DT_ENCERRA` e `CLASSI_FIN` |
| Aviso de atraso nas últimas semanas | Não | Não (N14 descartada; link para o InfoDengue) | Basta uma faixa "semanas incompletas" |
| Mapa | Só malária | Sim | Mantemos |
| Exportação | Não verificado | CSV e resumo por município (modo publicado) | — |
| Supressão de contagens pequenas | Não | **Não** | Obrigatória antes de qualquer recorte por unidade |
| Funciona sem internet | Não | Sim (modo local) | Útil em municípios com internet ruim |

## 3. O que adicionar, manter e remover

| Ação | Item | Justificativa |
|---|---|---|
| **Adicionar** | Recorte por **unidade notificadora** (`ID_UNIDADE`) com o nome da unidade | É o único recorte abaixo do município que os dados públicos trazem. **Depende do CNES** para o nome. Limitação: é onde o caso foi notificado, não onde a pessoa mora (o hospital notifica muito) |
| Adicionar (só modo local, depois do aval do encarregado de dados) | Território adscrito de verdade | Precisa de endereço ou bairro (base estadual identificada) e da territorialização do **e-SUS APS**. Não cabe no modo publicado |
| **Adicionar** | Indicadores de qualidade por unidade (prazos e completude, tabela abaixo) | É o que o gerente controla diretamente e é cobrado no PQA-VS |
| **Adicionar** | "Casos em aberto há mais de 60 dias" por unidade (só contagem no modo publicado) | Vira cobrança concreta de encerramento |
| **Adicionar** | Painel "Exige atenção esta semana" | Responde em 5 segundos ao "e daí?" |
| **Adicionar** | Faixa cinza nas últimas 3–4 semanas: "dados ainda incompletos" | Evita ler atraso como queda (o erro visível no painel da SES) |
| **Adicionar** | Supressão: contagens de 1 a 4 aparecem como "< 5"; taxa só com 5 casos ou mais | Exigido pela LGPD; com recorte por unidade, células pequenas viram regra |
| **Adicionar** | Recortes de Roraima: raça indígena (`CS_RACA`), país de residência (`ID_PAIS`, migrantes), local provável de infecção (`COPAISINF`, `COMUNINF`), destaque para as cidades-gêmeas Pacaraima e Bonfim | Os campos existem. Aldeia, DSEI e área de difícil acesso **não estão no SINAN**: precisam do SIASI/SESAI ou de uma lista do IBGE ou da SES |
| **Adicionar** | Agravos prioritários: dengue, chikungunya, zika, TB, hanseníase, sífilis (adquirida, em gestante e congênita), violência | Todos estão no FTP. Violência só no nível do município, por ser sensível |
| Adicionar (outra base) | Oropouche, malária | **Dependem da base estadual ou do SIVEP-Malária**. Até lá, apontar para o painel da SES |
| **Manter** | Incidência, confirmados × notificados, rótulos amigáveis, mapa, modo local sem internet | São nossas vantagens sobre o painel da SES |
| **Manter** | Linha "como ler este número" em cada indicador | Público sem formação em estatística |
| **Remover / não copiar** | Códigos crus e tabelas de depuração (erros vistos no painel da SES) | Confundem o gestor |
| **Remover do caminho principal** | "Outras variáveis" como tela de entrada para o gerente | É útil para técnicos, mas para o gerente vira um menu sem fim. Deixar como tela avançada |
| **Não fazer** | Previsão por unidade (SARIMA, Prophet) e mapa de calor por endereço | Contagens pequenas demais por unidade, e não há coordenadas na base pública |

**Indicadores de qualidade (todos com campos que já temos):**

| Indicador | Cálculo | Em linguagem simples para o gestor |
|---|---|---|
| Notificação no prazo | % com `DT_NOTIFIC − DT_SIN_PRI` ≤ 7 dias | "Quantos casos foram avisados até uma semana depois dos primeiros sintomas" |
| Digitação no prazo | % com `DT_DIGITA − DT_NOTIFIC` ≤ 7 dias | "A ficha foi lançada no sistema em até uma semana?" |
| Investigação no prazo | % com `DT_INVEST − DT_NOTIFIC` ≤ 2 dias (agravos imediatos) | "A equipe foi atrás do caso a tempo?" |
| Encerramento no prazo | % com `DT_ENCERRA − DT_NOTIFIC` ≤ 60 dias | "O caso teve conclusão em até 60 dias?" |
| Em aberto há mais de 60 dias | `CLASSI_FIN` vazio e notificação com mais de 60 dias | "Casos esquecidos que precisam de conclusão" |
| Completude | % preenchido e diferente de "ignorado" em raça, escolaridade, ocupação, gestante (mulheres de 10 a 49 anos), data de sintomas | "Quanto da ficha foi preenchido de verdade" |
| Confirmação por exame | % com `CRITERIO` = laboratorial | "Quantos casos tiveram exame para confirmar" |

Os prazos de 7 e 60 dias são os usuais nos guias do Ministério e no PQA-VS. **A vigilância local
precisa validar os valores de cada agravo.**

## 4. Fluxo de uso proposto

```mermaid
flowchart LR
  A[Entrada: escolhe município e unidade<br/>fica salvo no navegador] --> B[Esta semana:<br/>alertas + pendências]
  B -->|agravo acima do esperado| C[Detalhe do agravo:<br/>canal endêmico, semanas, perfil]
  B -->|casos em aberto, ficha incompleta| D[Qualidade da unidade:<br/>prazos, completude, ranking]
  C --> E{Decisão}
  D --> E
  E -->|busca ativa / bloqueio| F[Relatório de 1 página<br/>imprimir / PDF]
  E -->|cobrar encerramento| G[Contagem por unidade<br/>a lista nominal só no SINAN ou no modo local]
  F --> H[Reunião de equipe]
  G --> H
```

**Tela principal (wireframe):**

```
┌──────────────────────────────────────────────────────────────────────┐
│ Município: [Boa Vista ▾]  Unidade: [UBS X ▾]  Semana: 44/2026         │
│ Dados até 02/11 · últimas 3 semanas ainda incompletas                 │
├──────────────────────────────────────────────────────────────────────┤
│ EXIGE ATENÇÃO ESTA SEMANA                                             │
│ ● Dengue: ACIMA do esperado há 2 semanas (14 casos; esperado até 9) → │
│ ● 12 casos em aberto há mais de 60 dias (8 de sífilis, 4 de TB)     → │
│ ○ Hanseníase: dentro do esperado                                      │
├──────────────────────┬───────────────────────┬───────────────────────┤
│ Casos na semana      │ Notificados no prazo  │ Fichas completas      │
│ 23  (▲ 35% vs 2025)  │ 71%  (meta 80%)       │ 64%  (raça: 52%)      │
├──────────────────────┴───────────────────────┴───────────────────────┤
│ Canal endêmico: dengue, residentes do município                       │
│ ▓▓ faixa esperada ── 2026 ░░ semanas incompletas                      │
├──────────────────────────────────────────────────────────────────────┤
│ Unidades do município (prazo e completude)     [Imprimir relatório]   │
│ UBS X   71% · 64% · 12 em aberto                                      │
│ UBS Y   88% · 81% · < 5 em aberto                                     │
└──────────────────────────────────────────────────────────────────────┘
```

Os números do wireframe são ilustrativos. O alerta usa a **residência no município** (com taxa). As
pendências e a qualidade usam a **unidade notificadora**, porque é ela que preenche a ficha.

## 5. Técnicas de análise de dados

| Objetivo gerencial | Técnica | Dados do SINAN | Visualização | Complexidade |
|---|---|---|---|---|
| "Estamos em surto?" | Canal endêmico por quartis (mediana e quartis de 5 a 7 anos, sem os anos epidêmicos), **no município** | `DT_SIN_PRI`/`SEM_PRI`, `ID_MN_RESI`, `CLASSI_FIN` | Faixas atrás da curva semanal | Baixa (N12; método aguarda a vigilância) |
| Alerta com poucos casos (unidade, agravo raro) | Limiar de Poisson (p < 0,05 sobre a média móvel) ou EARS C2 | Contagem semanal por `ID_UNIDADE` | Ponto vermelho na lista de alertas | Baixa |
| Não ler atraso como queda | Faixa "incompleto"; estimativa do atraso (nowcasting) só para arboviroses, via link do InfoDengue | `DT_SIN_PRI`, `DT_DIGITA` | Hachura nas últimas semanas | Baixa (faixa) / alta (nowcasting) |
| Previsão de curto prazo | SARIMA (statsmodels, licença BSD); Prophet (MIT) | Série semanal municipal com 5 anos ou mais | Cone de previsão | Média. **Só para Boa Vista e só arboviroses**: no resto as contagens são pequenas demais. Baixa prioridade |
| Comparar municípios pequenos | Taxa suavizada (bayesiana empírica) | Casos por município + população (**IBGE**) | Mapa colorido | Baixa a média |
| Aglomerados espaciais | Moran/LISA ou varredura espaço-temporal | Município (só 15) ou coordenadas | Mapa | **Pouco útil com 15 municípios; Kernel não dá sem endereço** (não há coordenadas na base pública). O SaTScan é gratuito, mas não é software livre: não pode entrar no projeto |
| Priorizar unidades | Score de qualidade: média ponderada dos 5 indicadores de qualidade, padronizada de 0 a 100 | `DT_*`, campos de completude, `ID_UNIDADE` | Ranking e semáforo | Baixa |
| Perfil das unidades | Agrupamento (k-means ou hierárquico) por mistura de agravos, idade e qualidade | Agregados por `ID_UNIDADE` | Grupos com descrição em texto | Média; pouco valor para a decisão. Fase 3 |
| Fronteira e migração | Proporção de casos com `ID_PAIS` ≠ Brasil ou infecção no exterior | `ID_PAIS`, `COPAISINF`, `TPAUTOCTO` | Barra empilhada por município | Baixa |
| Saúde indígena | Proporção e taxa entre indígenas | `CS_RACA` (o denominador depende do **IBGE/SESAI**) | Barra e tabela | Baixa (proporção) / média (taxa) |

A população adscrita de cada UBS, necessária para calcular taxas por unidade, vem do **e-SUS
APS/SISAB**. Sem ela, por unidade só dá para mostrar contagens e porcentagens.

## 6. Roadmap priorizado

| | **Esforço baixo** | **Esforço médio/alto** |
|---|---|---|
| **Impacto alto** | Faixa de semanas incompletas · supressão < 5 · qualidade por unidade · casos em aberto há mais de 60 dias · canal endêmico municipal (N12) | Tela "Esta semana" com alertas (N13) · nome das unidades via CNES · exportação agregada da SES |
| **Impacto médio** | Recortes indígena, migrante e de fronteira · relatório imprimível (N22) · taxa suavizada | Score de qualidade com metas · agravos de outras bases (oropouche, SIVEP) |
| **Impacto baixo** | — | Previsão SARIMA/Prophet · agrupamento de unidades · LISA/varredura |

- **Fase 1 (rápido, 2 a 4 semanas):** supressão de contagens pequenas (pré-requisito de tudo que
  recorta por unidade), faixa de semanas incompletas, indicadores de qualidade e casos em aberto por
  unidade notificadora (mostrando o código CNES), recortes indígena, migrante e de fronteira.
- **Fase 2 (médio prazo):** canal endêmico e nível de alerta municipal (N12/N13, depois da resposta da
  vigilância), tela "Esta semana", nomes das unidades via CNES, relatório de uma página (N22), taxa
  suavizada.
- **Fase 3 (avançado, com outras bases):** território adscrito e população da UBS (e-SUS APS), lista
  nominal de pendências só no modo local com aval do encarregado de dados, oropouche e malária,
  previsão para Boa Vista, agrupamento de unidades.

## Pontos em aberto

- ~~Subpainéis de dengue, oropouche, tuberculose e IST/AIDS da SES não foram analisados.~~ **Resolvido** em
  23/12/2026 (ISSUE #55, seção 7).
- ~~Não foi confirmado se oropouche já está no FTP do DATASUS.~~ **Resolvido**: não está (ISSUE #55, seção 7.1).
- A defasagem dos arquivos do DATASUS em relação à base estadual é o maior risco de o gerente preferir
  o painel da SES; vale medir esse atraso e conversar com a SES sobre uma exportação agregada.

## 7. Subpainéis da SES-RR e oropouche no FTP (22 e 23/12/2026)

Os subpainéis e a listagem do FTP foram vistos em 22/12/2026; o painel do Ministério, os dados abertos e as contas
com os nossos dados são de 23/12/2026. Os painéis mudam com frequência, então os números valem para essas datas. O que é
conclusão nossa está marcado como **dedução**.

**Em resumo:** oropouche **não está** no FTP do DATASUS. Os subpainéis da SES têm dados mais novos que os nossos, mas
não têm taxa por município nem aviso de semanas incompletas. O que vale aproveitar é o perfil da tuberculose.

### 7.1 Oropouche está no FTP? Não

| Onde | O que foi olhado | Resultado |
|---|---|---|
| `SINAN/DADOS/FINAIS` e `PRELIM` | Todos os arquivos (754 e 362), sem o filtro do catálogo | Nenhum código de oropouche. As arboviroses são só `DENG`, `CHIK` e `ZIKA` |
| `SINAN/AUXILIAR` e `SINAN/DOCS` (tabelas do TabWin e documentação) | Nomes dos arquivos dentro dos três `.zip` | Nenhum nome com "orop" ou "arbov" |
| `Dados_Abertos` (inclui uma cópia do SINAN em CSV, JSON, XML e Parquet), `ESUSNOTIFICA`, `RESP`, `PCE`, `SIM`, `SIHSUS`, `TABWIN`, `TABDOS`, `TABNET` | Nomes de pastas e arquivos | Nenhum. `ESUSNOTIFICA` só tem doença de Chagas crônica |
| Cópia das tabelas do TabNet no projeto (`referencia/tabnet`) | Conteúdo, por "oropou" e "A93" | Nenhuma ocorrência |

**Repetição em 23/12/2026:** `PRELIM` foi listada de novo, com os mesmos 362 arquivos e nenhum código de oropouche. `FINAIS`
não respondeu em duas tentativas, então os 754 arquivos são só da listagem de 22/12. As outras pastas não foram
listadas de novo.

A listagem salva pelo painel não esconderia o agravo: ela guarda todos os códigos do FTP, mesmo os que o catálogo não
conhece.

**Dentro de outra base:**

- **SINAN.** A [Nota Técnica 6/2024](https://www.gov.br/saude/pt-br/centrais-de-conteudo/publicacoes/notas-tecnicas/2024/nota-tecnica-no-6-2024-cgarb-dedt-svsa-ms)
  do Ministério manda notificar os casos confirmados com o CID A93.8 (outras febres virais) e escrever "OROPOUCHE" na
  observação, porque o A93.0 não estava ativo no SINAN. Não sabemos se isso mudou depois. **Dedução:** essas fichas entram na notificação
  geral, que não tem arquivo próprio no FTP, e por isso não chegam a quem baixa os dados.
- **Óbitos (SIM).** O arquivo de Roraima de 2025 tem 3.374 óbitos e nenhum com CID A93 nas causas. Os de 2024 e 2026
  não foram conferidos: o download não terminou em duas tentativas.
- **Internações (SIHSUS).** Só os nomes dos arquivos foram olhados.

**Onde o dado é público:**

| Fonte | O que oferece | Serve ao painel? |
|---|---|---|
| [Painel do Ministério da Saúde](https://www.gov.br/saude/pt-br/assuntos/saude-de-a-a-z/o/oropouche/painel-epidemiologico) | Exames positivos por semana, idade, sexo e estado, com filtro de município de residência; fonte principal: sistema dos laboratórios públicos (GAL), desde 2023 | Só como link. Não vimos arquivo para baixar, e estava **parado**: última atualização em 27/02/2026. Em 2025 mostra 11.988 casos no Brasil e 1 em Roraima |
| Subpainel da SES-RR | Ver 7.2 | Só como link |
| [Portal de Dados Abertos do SUS](https://dadosabertos.saude.gov.br/dataset?q=oropouche) | A busca por "oropouche" não devolve nenhum conjunto | Não |
| [Arboviroses na saúde indígena (Siasi)](https://dadosabertos.saude.gov.br/dataset/siasi_modulo_morbidades_dados_arboviroses) | "Dengue, zika, chikungunya, febre amarela e outras", só de 2022 | Não: um ano só. Não abrimos o arquivo para ver se "outras" inclui oropouche |

### 7.2 Arboviroses: dengue, chikungunya, zika e oropouche

Os quatro têm quase o mesmo desenho; a diferença é o gráfico semanal do oropouche. Título "2015 a 2026", fonte
"SINAN On-Line", atualizado em 22/12/2026 às 16:20, com notificação mais recente de 21/12/2026.

- **Filtros:** ano de início dos sintomas, município de residência e classificação final.
- **Mostram:** notificados, prováveis, confirmados e descartados; confirmados por idade e sexo, por raça e no mapa;
  casos por semana, com botões para trocar a contagem (no oropouche, só confirmados e descartados, sem botões); tabela
  por município.
- **Não mostram:** incidência por município, óbitos, hospitalização, sorotipo nem aviso de semanas incompletas.

| | Notificados | Prováveis | Confirmados | Descartados | Período na tela |
|---|---|---|---|---|---|
| Dengue | 2.845 | 1.019 | 815 | 1.826 | 2026 |
| Chikungunya | 163 | 39 | 30 | 124 | 2026 |
| Zika | 34 | 5 | 4 | 29 | 2026 |
| Oropouche | 8 | 5 | 1 | 3 | todos os anos |

"Prováveis" é notificados menos descartados nos quatro, **a mesma regra do nosso painel**. Na dengue, porém, o arquivo
do DATASUS não traz os casos descartados. Por isso, no nosso painel, "todas as notificações" de dengue é igual a
"prováveis" e não se compara com os 2.845 notificados da SES.

**Zika 2026: por que temos mais descartados (26/12/2026, ISSUE #124).** O subpainel de zika da SES **não mostra nenhuma
notificação depois da semana 12** (fim de março). O nosso arquivo e outra página da própria SES vão até a semana 47. O erro
não é nosso, e nenhuma conta do painel mudou.

| Zika em Roraima, 2026 | Notificados | Confirmados | Descartados | Última semana de notificação |
|---|---|---|---|---|
| Nosso arquivo de 10/11/2026 | 62 | 4 | 58 | 41 |
| Nosso arquivo de 22/12/2026, baixado de novo | 68 | 4 | 64 | 47 |
| TabNet do DATASUS, lido em 26/12/2026 | 68 | 4 | 64 | 47 |
| SES, [página geral do SINAN](https://vigilancia.saude.rr.gov.br/pagina-monitora-sinan/), atualizada em 14/12/2026 | 71 | 5 | 66 | 47 |
| SES, [subpainel de zika](https://vigilancia.saude.rr.gov.br/pagina-monitora-arboviroses/), atualizado em 25/12/2026 | 34 | 4 | 29 | 12 |

*Fatos:*

- No subpainel de zika, 2026 só tem notificações em janeiro (12), fevereiro (14) e março (8). De abril em diante, nada.
- Na página geral da SES, com zika e 2026 escolhidos, as semanas 13 a 47 têm 37 notificações, **iguais às nossas semana a
  semana**. São as que faltam no subpainel. No nosso arquivo, são 36 descartadas e 1 confirmada.
- O corte não aparece nos outros recortes conferidos. No mesmo dia, o subpainel de chikungunya ia até a semana 50 (163
  notificações; nós, 159 de residentes), e o de zika batia de perto com o nosso arquivo em 2025 (106 e 108) e em 2024 (523 e
  522). Em 22/12, o de dengue ia até a semana 51. Oropouche não foi conferido.
- A data de "notificação mais recente" do subpainel de zika (23/12/2026) é igual à do de chikungunya e não muda com o
  filtro de mês. Ela não é a data da última notificação de zika.
- O nosso processamento não perde nem repete ficha: uma leitura separada do arquivo e o TabNet dão os mesmos 68, 4 e 64. As
  68 são de residentes em Roraima, notificadas em Roraima, com sintomas em 2026.
- As 62 fichas do arquivo de 10/11 continuam no novo, com a mesma classificação. As 6 a mais são de novembro.

*Deduções:*

- **A conta fecha.** Das nossas 68, tirando as 37 depois da semana 12, sobram 31 (3 confirmadas e 28 descartadas). O
  subpainel tem 3 a mais nas semanas 53, 2 e 5: 2 descartadas e 1 confirmada. Uma da semana 11, descartada no nosso arquivo,
  está lá sem classificação. Dá 34, 4 e 29. Com as mesmas 3 a mais, a página geral dá 71, 5 e 66. Nela,
  as barras somam 70 e o total é 71: a que falta deve ser a da semana 53, que o gráfico não mostra.
- **Os 4 confirmados iguais são coincidência.** Um dos nossos é posterior à semana 12, e um dos do subpainel não está no
  arquivo do DATASUS.
- O subpainel conta pela data da **notificação**, embora o filtro diga "início de sintomas": as semanas de zika e de
  chikungunya batem com a nossa semana de notificação e não com a dos sintomas. Não conferimos a dengue.

*Hipótese, não confirmada:* a parte de zika do subpainel parou de ser atualizada no fim de março. A ficha da semana 11 aponta
para isso: está sem classificação ali, e a página geral da SES já não tem nenhuma ficha de zika sem classificação. Só a SES
pode dizer se foi isso ou um filtro.

*Descartado como causa:*

- Município de notificação, ano, arquivo antigo e regra de descarte: pelos fatos acima.
- Fichas repetidas. Dos 8 grupos de mesmo município, idade e sexo (9 no arquivo novo), 4 têm notificações a menos de 15 dias
  uma da outra. Em 2 desses 4, o ano de nascimento é diferente. Pode haver repetição, mas tirar todas as possíveis baixaria
  os 58 descartados só para 48, e a página geral da SES tem mais fichas que nós, não menos.
- Por município, as fichas a mais estão quase todas nos dois com mais notificações, sem um que explique a diferença. Os
  números por município não estão aqui porque são pequenos.

*O que falta saber:* por que o subpainel parou e por que 3 fichas da SES não estão no arquivo do DATASUS. Texto pronto para o
responsável enviar, se quiser avisar a SES-RR:

> No painel de arboviroses, a página de zika mostra 34 notificações em 2026, todas até a semana 12. A página geral do SINAN,
> no mesmo site, mostra 71, até a semana 47. A página de zika deixou de ser atualizada no fim de março ou existe algum
> filtro? Além disso, três notificações de zika do começo de 2026 (semanas 53, 2 e 5) aparecem no painel e não no arquivo
> público do DATASUS. Elas foram enviadas ao Ministério da Saúde?

**Diagrama de controle (só dengue, só o estado inteiro).** Mostra a incidência semanal de 2026, a "mediana – últimos
05 anos" e uma área até o "limite superior". A tela não explica o método nem tem filtro.

![Diagrama de controle da dengue no painel da SES-RR](capturas/ses-rr-diagrama-dengue.png)

**Dedução sobre o método.** Refizemos a conta com os nossos dados (casos prováveis por 100 mil, `QUARTIL.EXC` semana
a semana, sem média móvel). Os valores da SES foram lidos do gráfico, com erro de uns 0,1:

| Semana | Limite da SES | Conta com 2021–2025 | Conta com 2020–2024 |
|---|---|---|---|
| 1 | 0,45 | 0,48 | 3,62 |
| 2 | 0,65 | 0,76 | 3,59 |
| 6 | 0,75 | 0,82 | 6,20 |
| 10 | 1,55 | 1,86 | 2,79 |
| 16 | 2,45 | 2,53 | 1,36 |
| 24 | 4,9 | 4,16 | 3,44 |
| 30 | 1,8 | 1,63 | 1,63 |
| 35 | 2,75 | 3,31 | 3,31 |

As semanas 30 e 35 não ajudam a escolher a série, porque as duas contas dão o mesmo valor. Nas outras, o limite deste
painel acompanha **2021–2025**, com diferenças em algumas semanas. É o contrário do boletim 03/2026, que
ficou mais perto de 2020–2024 (pergunta 6 de [`2026-12-validacao-canal-endemico.md`](2026-12-validacao-canal-endemico.md)).
Vale levar as duas leituras à vigilância. A linha de 2026 bate com a nossa população: na semana 31, os nossos 51 casos dão
6,7 por 100 mil, o valor do gráfico.

**Falhas vistas, para não repetir:**

- O título do diagrama diz "2025", mas a linha é de 2026.
- A linha some na semana 5. Nos nossos dados essa semana tem zero casos: zero virou buraco.
- As últimas semanas caem (52, 19 e 4 notificações nas semanas 49 a 51) sem aviso de dado incompleto.
- A semana 53 aparece em 2026 com 8 notificações de dengue, mas 2026 não tem semana 53. **Dedução:** são sintomas de 1 a
  3 de janeiro de 2026, que pertencem à semana 53 de 2025.
- As idades estão ordenadas pela quantidade de casos, não pela idade.
- O subpainel de oropouche mostra idade, sexo, raça e município de um único caso confirmado. É o tipo de contagem que
  identifica alguém.

### 7.3 Tuberculose

Atualizado em 16/12/2026. Casos de 2001 a 2026, em quatro páginas:

- **Capa:** casos novos (5.926), cura (4.848), abandono (555), óbitos (223) e casos novos por ano.
  Filtros: ano e município de residência.
- **Dados sociodemográficos:** sexo, raça, idade, zona urbana ou rural, estabelecimento que notificou (com nome), se a
  pessoa é estrangeira e de que país. Filtros: ano, município de notificação, modo de entrada e encerramento.
- **Investigação:** baciloscopia, cultura, teste rápido molecular, raio X, forma, tratamento supervisionado, casos por mês
  e tabela por município com casos novos, cura, abandono e óbitos.
- **População vulnerável:** imigrantes, pessoas presas, em situação de rua, profissionais de saúde, aids, drogas, álcool e
  tabagismo.

Problemas vistos: respostas vazias sem nome nos gráficos (cerca de um terço em seis dos oito de população vulnerável);
um gráfico inacabado ("Selecione ou arraste campos…"); totais que mudam de uma página para outra (5.926 e 5.882 casos
novos, 4.848 e 4.388 curas) sem explicação; e cura e abandono só em número, sem a proporção.

### 7.4 IST/aids

Atualizado em 16/12/2026. O portal só tem HIV e aids; **não encontramos painel de sífilis nem de outras IST** na lista de
painéis de 2026. Há duas páginas, adultos e crianças, com anos de 2013 a 2026.

- **Filtros:** aids ou HIV, ano e município de residência.
- **Mostram:** total (adultos em 2026: 262, sendo 89 de aids e 173 de HIV), sexo, idade, raça, escolaridade, município e
  estabelecimento que notificou, com nome. Na página de crianças, raça e escolaridade são as da mãe.
- O gráfico "Notificações por ano" apareceu vazio com 2026 escolhido.
- Há contagens de 1 caso de HIV ou aids por município e por unidade de saúde.

### 7.5 O que temos, o que falta e o que fazer

| Item da SES | No nosso painel | Recomendação | Por quê |
|---|---|---|---|
| Notificados, prováveis, confirmados e descartados: chikungunya e zika | Igual | Manter | A regra é a mesma. Em zika 2026, o subpainel da SES só vai até março (7.2) |
| Notificados, prováveis, confirmados e descartados: dengue | Só prováveis e confirmados. **Lacuna:** faltam os descartados e, por isso, o total de notificados | Manter o aviso que o painel já mostra | O arquivo do DATASUS não inclui os descartados; o painel da SES, feito com a base estadual, inclui |
| Diagrama de controle estadual | Temos, com o método explicado e, no modo local, também por município | **Descartar** a versão da SES | A nossa é mais completa. Usar só para conferência |
| Semana com zero e últimas semanas | Já marcamos as semanas incompletas | Manter | Evita os erros vistos em 7.2 |
| Oropouche | Não temos e não dá para ter pelo FTP | **Adaptar:** link para a SES e para o Ministério | Não há arquivo público que sirva; copiar números de tela não é fonte |
| Tuberculose: cura e abandono | Só no campo de encerramento, sem separar os casos novos | **Adaptar:** proporção entre casos novos encerrados | É o que a gestão acompanha. Excluir anos ainda em tratamento. No site publicado, só no estado: é dado sensível |
| Tuberculose: população vulnerável | Só em "Outras variáveis", campo por campo | **Adaptar:** um quadro único, com "Não informado" à vista | Os campos já estão no arquivo. O de imigrante preenche a lacuna do recorte de migrantes (item 27) para esse agravo. Só no modo local |
| Tuberculose: exames e forma | Só em "Outras variáveis" | **Descartar** por ora | Interessa ao programa, não ao gerente de UBS |
| HIV, aids e sífilis | Os arquivos estão no FTP (HIV e aids: `HIVA`, `AIDA`, `HIVC`, `AIDC`, `HIVE`, `HIVG`; sífilis: `SIFA`, `SIFC`, `SIFG`), mas o catálogo mostra só o código | **Adaptar:** dar nome a eles e conferir as regras de contagem | Hoje a pessoa vê uma sigla. Decidir antes se podem ir ao site publicado |
| Nome do estabelecimento que notificou | Só o código, no modo local | **Adotar** só no modo local | Já é o item 28 |
| Contagem de 1 caso por unidade ou perfil de caso único | Não publicamos por unidade | **Descartar** | Pode identificar a pessoa |

### 7.6 O que não foi verificado

- O conteúdo das versões atuais das tabelas do TabWin no FTP: o download não terminou em duas tentativas. Só os nomes dos
  arquivos e a cópia que está no projeto foram conferidos.
- Oropouche nas internações e nos óbitos de Roraima de 2024 e 2026.
- Uma página "Municípios – Roraima" ligada aos subpainéis de arboviroses: o botão existe, mas não respondeu ao clique.
- Os botões que trocam a contagem do gráfico semanal: testados em zika (os quatro) e em chikungunya ("Notificados") em
  26/12/2026; na dengue, não.
- Se os painéis permitem exportar.
