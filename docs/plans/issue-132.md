# ISSUE #132: mesma explicação para o histórico insuficiente em "Exige atenção"

**Objetivo:** a tela "Exige atenção" explica a falta de histórico com o mesmo texto do mapa, que segue a Visão geral, sem falar em "surto".

## Critérios de aceite

1. "Exige atenção" usa a explicação da Visão geral e do mapa ("muito mais casos").
2. O teste que confere o texto cobre a tela, no modo local e no publicado.

## Decisões

- **Um texto só:** `MOTIVOS` e `seInstalado` saem de `mapa.js` para `web/js/nucleo/historico.js`, e as duas telas usam. As
  chaves já são as mesmas: `motivo_historico` e `alerta_motivo` trazem `sem_cobertura` ou `poucos_anos_validos`.
- **O outro motivo entra junto:** "5 anos anteriores completos baixados" falava em baixar também no site publicado. Com o
  texto do mapa, o convite para baixar mais anos só aparece no painel instalado.
- A regra que tira anos do histórico (mais de 1,5 vez a mediana) não muda, nem a resposta da API.

## Tarefas

1. Teste no navegador, em 1366 px e 390 px, nos dois modos: `tests/test_mapa_layout_navegador.py`. Tem que falhar antes da mudança.
2. Módulo compartilhado, `mapa.js` e `atencao.js`; comentário com "sem surto" em `tests/test_servicos_canal.py`.
3. Suíte completa, lint e conferência na tela.

## Riscos

- O texto fica mais longo: conferir a quebra de linha no celular.
- A ISSUE #125 pode mexer em `atencao.js`: aqui só mudam os `import` e `SEM_INFO`.

## Fora do escopo

- Texto da Visão geral, que ainda diz "baixados" no site publicado quando faltam anos (`visao.js`), e planos antigos em `docs/`.
