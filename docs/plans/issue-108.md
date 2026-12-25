# Plano — ISSUE #108: data dos arquivos usados em "Exige atenção esta semana"

**Objetivo:** dizer, em cada agravo da tela, de que dia é o arquivo do DATASUS usado, para saber ali mesmo se os dados
estão atualizados. Modo: local e publicado. Nenhum nível, faixa ou contagem muda.

## Critérios de aceite

1. Cada agravo avaliado mostra o ano e a data do arquivo mais recente que a tela usou.
2. A data é a do arquivo usado na conta, mesmo que exista no inventário um arquivo de ano mais novo.
3. Arquivo sem data aparece como "data não informada"; sem arquivo usado, nada é mostrado.
4. O site publicado mostra a mesma informação, também com município escolhido.
5. "Sobre os dados" e o README explicam onde a data aparece.

## Decisões

- **Qual arquivo:** o do ano da data de referência (`servicos.data_referencia`). É o último ano que `semana_coberta` exige
  para avaliar a semana. Exemplos: semana 53 de 2025 avaliada em 10/01/2026 usa o arquivo de 2026; com um arquivo de
  2026 ainda sem fichas, a referência fica em 2025 e a data é a do arquivo de 2025.
- **Por que não montar a data na tela com `/api/meta`:** ele traz as datas de todos os anos, mas não diz qual foi usado.
  `/api/atencao` passa a mandar `arquivo: {ano, data}` em cada item, lido com `processar.data_do_arquivo`.
- **Sem arquivo usado:** `arquivo` é nulo quando a semana não foi baixada, não há dados ou o cálculo falhou. Com arquivo
  baixado e vazio, a data aparece: ele foi lido.
- **Privacidade:** a data é do arquivo nacional, não de fichas, e `/api/meta` já a publica.
- **Texto:** "Arquivo do DATASUS de 2026, gerado em 12/05/2026", na linha de cada agravo.

## Arquivos

| Arquivo | Mudança |
|---|---|
| `sinan/api/servicos.py` | campo `arquivo` em `atencao_item` |
| `web/js/paginas/atencao.js` | texto em cada agravo |
| `web/js/paginas/sobre.js`, `README.md`, `docs/analise/2026-11-analise-e-roadmap.md` | frases sobre a data |
| `tests/test_atencao.py`, `tests/test_publicacao.py`, `tests/test_primeira_tela.py` | testes |

## Tarefas (teste primeiro; `uv run pytest` e `uv run ruff check .` antes de cada commit)

1. **Plano:** este arquivo.
2. **API:** ano usado diferente do último do inventário, virada do ano, sem data, semana não baixada, arquivo vazio, erro
   e site publicado com município.
3. **Tela e textos:** no navegador, com data, sem data e sem arquivo, sem rolagem lateral no celular.

## Riscos

- A faixa histórica usa também arquivos de anos anteriores, que podem ter data diferente. A tela mostra só a do mais
  recente, como pede a issue, e "Sobre os dados" diz isso.

## Fora do escopo

- Datas dos arquivos dos anos da faixa histórica.
- Aviso de arquivo antigo.
- Rodapé das outras telas, que não muda.
