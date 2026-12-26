# Plano — ISSUE #124: zika 2026 em Roraima, nossos descartados e os do painel da SES

**Objetivo:** descobrir por que o nosso arquivo tem o dobro de descartados do painel da SES-RR e registrar a causa na
seção 7.2 de `docs/analise/2026-11-comparacao-painel-ses-rr.md`.

## Critérios de aceite

1. A causa da diferença está no documento de comparação, com fato, dedução e hipótese separados.
2. Se o erro for nosso, correção com teste. Se não for, nenhum código muda.

## Decisões

- **Várias fontes:** o arquivo do DATASUS baixado de novo, o TabNet, o subpainel de zika da SES e a página geral do SINAN
  da própria SES. A causa só vale como fato se aparecer em mais de uma.
- **Coincidência não é causa:** um recorte que dá 29 por acaso não conta. A explicação tem que bater semana a semana e
  servir também para os confirmados.
- **Privacidade:** o documento só traz números do estado. As contagens por município ficam de fora.

## Tarefas

1. Baixar `ZIKABR26.dbc` numa pasta temporária e comparar com o arquivo de 10/11/2026.
2. Refazer a conta com `processar.processar_dbc` e com uma leitura separada do arquivo; comparar com o TabNet.
3. Ler o painel da SES por semana, mês e município, e comparar com zika de 2024 e 2025 e chikungunya de 2026.
4. Olhar os grupos de mesmo município, idade e sexo.
5. Registrar o resultado e um texto para avisar a SES-RR.

## Riscos

- Os painéis e o arquivo de 2026 mudam; os números valem para a data da leitura.
- A leitura mostra o que o painel da SES exibe, não como ele é carregado por dentro.

## Fora do escopo

- Mudar regra de contagem ou tela do nosso painel, enviar mensagem à SES-RR e refazer a comparação dos outros agravos.
