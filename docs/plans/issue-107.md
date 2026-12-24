# Plano — ISSUE #107: separar os motivos de "Sem histórico suficiente" no alerta por município

**Objetivo:** no mapa e na tabela, dizer por que o município está sem nível: faltam anos baixados (é preciso baixar mais)
ou sobraram menos de 5 anos depois de tirar os que tiveram muito mais casos (baixar mais pode não resolver). Nenhum
nível, faixa ou contagem muda.

## Critérios de aceite

1. `servicos.alerta_municipios` devolve `sem_cobertura` ou `poucos_anos_validos`, os nomes de `servicos.canal_endemico`,
   no lugar de `sem_historico`. A cobertura é por UF: no mesmo mapa, cada município tem o seu motivo.
2. Um texto em português simples para cada motivo, na dica do mapa, no painel lateral e na tabela.
3. Quando nenhum município tem nível, o aviso "Alerta da semana indisponível" também diz o motivo, inclusive quando os
   dois convivem.
4. No site publicado, os textos dos dois motivos não falam em baixar dados: o visitante não pode fazer isso.
5. Um teste para cada motivo, um para UFs com motivos diferentes e um para o caso geral.

## Decisões

- **Motivo por município:** menos de 5 anos anteriores cobertos na UF, dos 7 usados, é `sem_cobertura`; com 5 ou mais e
  sem faixa, é `poucos_anos_validos`. É a mesma ordem de decisão da Visão geral. "Semana não baixada" continua igual, e
  a falta de histórico continua vindo antes dela.
- **Caso geral:** sem nenhuma faixa, a função devolve a semana vazia, como hoje, mas com os municípios e o motivo de cada
  um. `api_mapa` resume: um só motivo repete o nome dele; os dois juntos viram `motivos_diferentes`.
- **Textos** (no publicado, sem a parte sobre baixar):

| Motivo | Município (mapa e tabela) | Aviso geral |
|---|---|---|
| `sem_cobertura` | Sem histórico suficiente (são precisos 5 anos anteriores completos: baixe mais anos para poder comparar) | são precisos pelo menos 5 anos anteriores completos. Baixe mais anos para poder comparar. |
| `poucos_anos_validos` | Sem histórico suficiente (sobraram menos de 5 anos depois de tirar os que tiveram muito mais casos: baixar mais anos pode não resolver) | sobraram menos de 5 anos depois de tirar os que tiveram muito mais casos. Baixar mais anos pode não resolver. |
| `motivos_diferentes` | o de cada um | em alguns municípios faltam anos anteriores completos (baixe mais anos para poder comparar); nos outros, sobraram menos de 5 anos depois de tirar os que tiveram muito mais casos (baixar mais anos pode não resolver). |

- **Sem falar em "surto":** em município pequeno, um ano com 2 casos já pode sair da conta (mais de 1,5 vez a mediana). O
  texto segue o da Visão geral. "Exige atenção" ainda diz "sem surto"; fica para outra issue.
- **O que não muda:** legenda do mapa ("Sem nível nesta semana"), ordem da tabela (sem nível fica por último, em ordem
  de nome), exportação (não traz o alerta) e o estado `sem_historico` da tela "Exige atenção", que é outra coisa e já
  traz o motivo à parte.

## Arquivos

| Arquivo | Mudança |
|---|---|
| `sinan/api/servicos.py` | motivo por município em `alerta_municipios` |
| `sinan/api/rotas/painel.py` | motivo geral em `api_mapa` |
| `web/js/paginas/mapa.js` | textos, no painel instalado e no publicado |
| `web/js/paginas/sobre.js` | uma frase no item "Alerta da semana" |
| `tests/test_servicos_canal.py`, `tests/test_api.py` | motivos por município e geral |
| `tests/test_mapa_layout_navegador.py` | textos na tela, nos dois modos |

## Tarefas (teste primeiro; suíte completa e `uv run ruff check .` antes de cada commit)

1. **Servidor e tela**, no mesmo commit, para a tela nunca receber um motivo sem texto.
2. **"Sobre os dados".**
3. **Conferência:** dengue de Roraima (a issue fala em 7 de 15 municípios, todos pelo segundo motivo); tela em tema claro
   e escuro, instalada e publicada.

## Riscos

- O texto fica mais longo na tabela: conferir que ela continua cabendo em 1366 px e no celular (regra da #65).
- Depois de baixar os anos que faltam, o município ainda pode cair no segundo motivo. Por isso o texto pede para baixar
  mais anos, mas não garante o nível (ajuste da revisão).

## Fora do escopo

Mudar a regra dos anos com muito mais casos ou o mínimo de 5 anos; mudar textos da Visão geral e de "Exige atenção";
dizer quais anos faltam em cada UF.
