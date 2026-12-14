# Validação do canal endêmico: material para a vigilância (#30)

**Situação:** método provisório (decisões D1 a D6 da
[#30](https://github.com/Rosialdo/Dashboard-SINAN/issues/30#issuecomment-7119437797)), em uso no painel e
**pendente de validação pela Vigilância Epidemiológica local**. Este documento reúne o que a vigilância
precisa para validar o método: o que o painel faz hoje, as perguntas em aberto e a comparação com a faixa
publicada.

## 1. O que o painel faz hoje

| Decisão | O que o painel faz | Onde está | Situação |
|---|---|---|---|
| D1: método | 1º quartil, mediana e 3º quartil dos casos de cada semana, com até 7 anos anteriores; quartis por interpolação linear; com menos de 5 anos válidos não há faixa (e nunca uma faixa zero inventada) | `sinan/api/servicos.py`: `anos_do_canal`, `faixa_esperada`, `canal_endemico` | ok |
| D2: anos epidêmicos | Em cada série (a área ou cada município), sai o ano com total maior que 1,5 vez a mediana dos totais dos anos candidatos; mediana zero não tira nenhum ano | `anos_do_canal` (`CANAL_EPIDEMICO`) | ok |
| D3: ano coberto | O ano Y conta quando os arquivos de Y e de Y+1 estão baixados para os estados da série; no município, o estado dele; ano sem arquivo não vira zero | `anos_epi_cobertos`, `consultas.anos_notificacao_cobertos`, `alerta_municipios` | ok |
| D4: nível de alerta | "acima" se os casos da semana passam do 3º quartil; "abaixo" se ficam abaixo do 1º; "dentro" nos outros casos; com faixa zero, a tela avisa "poucos casos, confira" | `nivel_alerta`; telas Mapa e Exige atenção | ok |
| D5: contagem dos alertas | Mapa e Exige atenção contam as notificações não descartadas, seja qual for a contagem escolhida na tela; a curva semanal segue a contagem da tela | `alerta_municipios`, `atencao_item` | ok |
| D6: fichas em aberto há mais de 60 dias | Fichas sem classificação final, notificadas há mais de 60 dias, no ano da semana e no anterior (e no seguinte, na semana 53); sem usar a data de encerramento; "não se aplica" quando o agravo não tem classificação | `consultas.em_aberto_60`, `consultas.classificacao_disponivel` | ok, **com interpretação a validar** (abaixo) |

**Interpretação de D6 a validar.** Quando o DATASUS publica um ano de um agravo que tem classificação final
(dengue, por exemplo) sem nenhuma ficha classificada ainda, o processamento grava as fichas como
"Notificado". O painel conta essas fichas como em aberto, porque D6 diz que a falta de classificação num
período não prova que o indicador não se aplica. Os anos cujo formulário não tem o campo de classificação
ficam fora da conta. Nos dados atuais de Roraima isso ainda não aconteceu.

## 2. Perguntas para a vigilância

Cada resposta muda um ponto específico do painel (entre parênteses).

1. **Anos epidêmicos.** Tirar os anos com mais de 1,5 vez a mediana faz sentido para dengue
   (`CANAL_EPIDEMICO`)? Em Roraima, 2025, o painel **não mostra faixa**: a mediana dos totais de 2018 a 2024
   é 234 casos, o que tira 2019 (1.585), 2020 (488) e 2024 (705) e deixa só 4 anos. A Secretaria de Estado da Saúde
   de Roraima (SES-RR) publica uma faixa para o mesmo ano sem tirar nenhum ano. A seção 3 mostra o que o painel daria sem a exclusão.
2. **Tamanho da série.** O painel usa hoje 7 anos (`CANAL_ANOS`), como a Nota Técnica 01/2023 do Ministério
   da Saúde (chamada aqui de NT); o boletim da SES-RR usa 5. Qual usar? E quantos anos válidos, no mínimo,
   para mostrar a faixa (`CANAL_MINIMO`, hoje 5)?
3. **Forma de calcular.** Quartis lineares (painel) ou o `QUARTIL.EXC` da planilha do Ministério? Cada semana
   sozinha (painel) ou com a janela de cinco semanas da NT? Casos ou incidência por 100 mil habitantes?
4. **Faixa zero.** Quando o 3º quartil é zero, um único caso já basta para "acima" (`nivel_alerta`)? A NT
   01/2023 diz que, onde a doença deixou de ocorrer, um único caso pode configurar surto: a regra do painel
   está alinhada, falta a vigilância confirmar.
5. **Contagens dos alertas.** Contar as notificações não descartadas (D5) está certo? A regra dos 60 dias (D6)
   está certa? Fichas de um ano ainda sem nenhuma classificação contam como em aberto? E num agravo cujo campo
   de classificação existe mas nunca é preenchido?

## 3. Comparação com a faixa publicada

**Recorte:** dengue, Roraima, 2025, casos prováveis (notificações não descartadas), por residência.
**Fonte principal:** boletim de arboviroses da SES-RR (diagrama de Roraima, série de 5 anos, sem exclusão de
anos). **Referência de método:** NT 01/2023 da Coordenação-Geral de Vigilância das Arboviroses do Ministério da Saúde. Os números do painel saem de
`scripts/comparar_canal.py`, que não muda o painel.

### Diferenças de método

| Ponto | Painel (D1–D3) | Ministério (NT 01/2023) | SES-RR (boletim) |
|---|---|---|---|
| Quartis | interpolação linear | `QUARTIL.EXC` da planilha | a confirmar |
| Semana | cada semana sozinha | janela de cinco semanas (a semana, as duas anteriores e as duas seguintes) | a confirmar |
| Série | 7 anos, sem os epidêmicos | 7 anos, sem exclusão | 5 anos, sem exclusão |
| Medida | casos | o passo a passo usa incidência por 100 mil, o texto fala em casos prováveis | a confirmar |

**Escolha nossa, a confirmar no passo a passo da NT:** a janela de cinco semanas foi calculada como média
móvel em cada ano (nas semanas 1, 2, 51 e 52, só com as semanas que existem dentro do ano) e só depois os
quartis entre os anos.

### Totais anuais (casos prováveis, residentes em RR)

Os anos de 2018 a 2024 formam o histórico; 2025 é o ano comparado com a faixa.

| 2018 | 2019 | 2020 | 2021 | 2022 | 2023 | 2024 | 2025 (ano comparado) |
|---|---|---|---|---|---|---|---|
| 109 | 1.585 | 488 | 116 | 60 | 234 | 705 | 472 |

### Faixa por semana (casos), em semanas escolhidas

"1º q." = 1º quartil; "3º q." = 3º quartil (limite de cima da faixa). O script gera todas as 53 semanas,
também em incidência.

| Semana | Painel | Painel sem exclusão (2018–2024) | Ministério, 7 anos (2018–2024) | Ministério, 5 anos (2020–2024) | Boletim SES-RR |
|---|---|---|---|---|---|
| 1 | sem faixa | 1 – 2 – 4 | 0,7 – 3 – 6 | 1,3 – 3 – 22 | a preencher |
| 5 | sem faixa | 1,5 – 3 – 8,5 | 0,2 – 3,4 – 11,2 | 1,6 – 3,4 – 30,6 | a preencher |
| 10 | sem faixa | 0,5 – 1 – 16 | 0,4 – 2 – 13 | 0,6 – 2 – 15,4 | a preencher |
| 20 | sem faixa | 1 – 2 – 12,5 | 0,8 – 2,8 – 15,4 | 1 – 2,8 – 13,4 | a preencher |
| 30 | sem faixa | 0,5 – 4 – 11,5 | 2 – 4,2 – 15,2 | 1,8 – 2,2 – 11,9 | a preencher |
| 40 | sem faixa | 1,5 – 2 – 6,5 | 2 – 5 – 9,8 | 1,3 – 2,2 – 9 | a preencher |
| 52 | sem faixa | 0 – 1 – 1,5 | 0 – 2,3 – 4 | 0 – 1,3 – 3,3 | a preencher |

Cada célula: 1º q. – mediana – 3º q.

**O que já dá para ver, antes do boletim:**
- Só a diferença de método já muda o limite de cima. Com os mesmos anos (2018–2024), o `QUARTIL.EXC` e a
  janela de cinco semanas deixam o 3º quartil mais alto que o do painel sem exclusão na maior parte das semanas
  (semana 30: 15,2 contra 11,5), e mais baixo em algumas (semana 10: 13 contra 16).
- Com o `QUARTIL.EXC`, o número de anos muda o limite de cima. Com 5 anos, o 3º quartil fica no meio do
  caminho entre o 4º e o 5º maior valor de cada semana, isto é, puxa metade do ano mais alto. Com 7 anos, ele
  cai exatamente no 6º valor, e o ano mais alto fica de fora. Por isso, nas semanas 1 a 8, o limite de cima
  vai de 22 a 31 casos por semana com 5 anos (2020–2024), contra 6 a 13,4 com 7 anos (2018–2024), embora a
  série de 7 anos tenha até um ano mais alto (2019, com 1.585 casos).

### Diferenças de dados (a preencher com o boletim)

Depois de copiar os valores do boletim para a última coluna, o que sobrar entre "Ministério, 5 anos" e o
boletim vem dos dados, não do método. Pontos a conferir: a data em que cada um baixou os arquivos (as
notificações atrasadas mudam os números), residência ou local de notificação e se o boletim conta casos
prováveis ou notificações.

## 4. O que não está resolvido: contagens pequenas

A supressão de contagens pequenas (pendência 2 da #30, item 29 do roadmap,
[#53](https://github.com/Rosialdo/Dashboard-SINAN/issues/53)) não foi decidida. Hoje, no site publicado:

- com um município escolhido, o número de casos por município sai das rotas de alerta;
- **sem** município escolhido, o número de casos e o de fichas em aberto da área aparecem exatos na tela
  Exige atenção. Num agravo raro, é uma contagem pequena publicada;
- o nível e a marca de faixa zero continuam: "acima" com faixa zero revela que houve ao menos 1 caso.

**Proposta para a decisão da #53** (proposta, não decisão):

- **Área sem município escolhido (estado ou Brasil):** manter o número exato. Os dados ficha a ficha do DATASUS
  são públicos e o TabNet (a ferramenta de tabelas do DATASUS) já publica o SINAN por município; tirar o
  número do estado protege pouco e atrapalha a
  leitura.
- **Dedução por diferença:** se o município fica escondido, mas a área mostra o total exato e os outros
  municípios mostram 0, o número escondido sai por subtração. Em Roraima, com 15 municípios e um agravo raro,
  isso é fácil. A regra tem de olhar o conjunto, não cada número; o mesmo vale para a faixa zero.
- **Com município escolhido, ou com filtro de sexo ou faixa etária:** mostrar "1 a 4" em vez de esconder,
  porque saber se há caso importa para a vigilância. Na área, manter exato, salvo quando só um município tem
  casos.
- **Agravos raros:** não mostrar o canal. A NT recomenda a curva epidêmica quando há poucos casos ou casos
  concentrados num período, o que resolve parte da #53 pelo lado epidemiológico.
- **Fichas em aberto há mais de 60 dias:** seguem a mesma regra num município pequeno; cada ficha em aberto
  é uma pessoa.
