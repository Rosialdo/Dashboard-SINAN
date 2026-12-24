# Agravos e estados do site publicado: material para a vigilância (#31)

**Situação:** escolha provisória, em uso no site publicado e **pendente da Vigilância Epidemiológica local**
([#31](https://github.com/Rosialdo/Dashboard-SINAN/issues/31)). Este documento mostra o que o site tem hoje, o
que cada escolha muda e as perguntas que a vigilância precisa responder.

## 1. Como está hoje

- **Doenças:** dengue, chikungunya e zika.
- **Estado:** Roraima.
- **Anos:** o servidor guarda os últimos 9 anos (hoje, 2018 a 2026). A tela abre nos últimos 6 (2021 a 2026),
  e quem quiser pode escolher os anos mais antigos. Os 3 anos a mais servem para a faixa esperada da curva
  semanal (canal endêmico), que usa até 7 anos anteriores ao ano escolhido.
- **Atualização:** toda segunda às 3h, no relógio do servidor, com os arquivos que o DATASUS publicou até ali.

## 2. O que cada escolha muda

**Doenças e anos mudam o tamanho do download.** O DATASUS publica um arquivo por doença e ano, sempre com o
Brasil inteiro. Tamanho de cada arquivo em megabytes (MB), a medida do espaço que ele ocupa: quanto maior o número,
mais demorado é o download (lista de arquivos do DATASUS de 23/11/2026):

| Ano | 2018 | 2019 | 2020 | 2021 | 2022 | 2023 | 2024 | 2025 | 2026 |
|---|---|---|---|---|---|---|---|---|---|
| Dengue | 11 | 73 | 48 | 23 | 65 | 62 | 288 | 66 | 25 |
| Chikungunya | 5 | 8 | 5 | 6 | 13 | 10 | 16 | 9 | 7 |
| Zika | 1 | 1 | 1 | 1 | 1 | 1 | 1 | 1 | menos de 1 |

Toda semana o servidor baixa só os arquivos que o DATASUS mudou.

**O estado não muda o download, mas trocar de estado baixa tudo de novo.** O servidor lê do arquivo nacional só
as notificações dos estados escolhidos. Mais estados ocupam mais disco e levam mais tempo para processar. Os
arquivos baixados são apagados depois do processamento, então trocar ou acrescentar um estado (por exemplo,
passar de Roraima para Roraima e Amazonas) faz a atualização seguinte baixar os 9 anos das três doenças de novo:
**uns 750 MB**, uma vez só.

**Doenças novas precisam estar no DATASUS e no painel.** O painel só baixa doenças que estão na lista de
arquivos do DATASUS e na lista do painel. A febre do Oropouche, por exemplo, não aparece na lista do DATASUS
([#55](https://github.com/Rosialdo/Dashboard-SINAN/issues/55)); incluir uma doença assim exige trabalho a mais.

## 3. O que a faixa esperada mostra hoje

- **Dengue:** com 2026 escolhido (o padrão), a faixa aparece, com o histórico de 2020 a 2025 (2019 fica de
  fora por ter muito mais casos). Com 2025 escolhido, a faixa não aparece: a regra dos anos epidêmicos tira
  2019, 2020 e 2024 e sobram 4 anos, menos que os 5 exigidos. Isso depende da pergunta 1 da
  [validação do canal endêmico](2026-12-validacao-canal-endemico.md).
- **Chikungunya e zika:** Roraima tem poucos casos por semana. A faixa tende a ficar em zero na maior parte das
  semanas, e então um único caso já marca a semana como "acima" do esperado. Isso depende da pergunta 4 da
  mesma validação.

## 4. Perguntas para a vigilância

Entre parênteses, a resposta provisória, em uso hoje.

1. Quais doenças o site publicado deve ter? (dengue, chikungunya e zika)
2. Só Roraima, ou também estados vizinhos para comparação, como Amazonas e Pará? (só Roraima)
3. Se entrar uma doença que não é transmitida por mosquito, a faixa esperada e o alerta por município devem
   aparecer para ela? (sim, como para as outras)
4. Os 9 anos guardados bastam, ou a vigilância quer séries mais longas? (9 anos)

## 5. Rascunho de comentário para a #31

Para publicar na issue, se o grupo quiser:

```markdown
## Escolha provisória dos agravos e estados do site publicado

**Responsável pelo registro:** <nome>\
**Data:** <data>\
**Status:** provisório, **pendente da Vigilância Epidemiológica local**.

- **Agravos:** dengue, chikungunya e zika.
- **Estado:** Roraima.
- **Anos:** o servidor guarda 9 anos, para a faixa do canal endêmico ter os 7 anos de histórico; a tela abre
  nos últimos 6.
- **Atualização:** semanal, segunda às 3h no relógio do servidor.

Material para a decisão, com os tamanhos de download e as perguntas:
`docs/analise/2026-12-agravos-e-ufs-principais.md`.
```
