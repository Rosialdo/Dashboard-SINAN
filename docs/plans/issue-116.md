# Plano — ISSUE #116: recorte de imigrantes na tuberculose, só no modo local

**Objetivo:** no bloco de recortes do "Perfil dos casos", mostrar quantos casos de tuberculose são de pessoas
imigrantes, pela pergunta "Imigrante" da ficha (`POP_IMIG`).

**Ficha:** item 27 da seção 7.6 de `docs/analise/2026-11-analise-e-roadmap.md`; continua a ISSUE #51
(`docs/plans/issue-51.md`). Não muda regra epidemiológica.

## Critérios de aceite

1. Casos em imigrantes, base, percentual e quantas fichas estão sem resposta.
2. Agravo sem o campo diz que a informação não existe na ficha, não zero.
3. Só no modo local: o servidor publicado não manda os números e a tela não mostra o bloco.
4. A explicação sobre migrantes, na tela e em "Sobre os dados", passa a citar a tuberculose.
5. No site publicado, a pergunta em "Outras variáveis" segue a regra das variáveis sensíveis (§7.5 do roadmap).
6. Testes da consulta, do bloqueio e da interface.

## Decisões

- **Só tuberculose por enquanto (25/12/2026):** decisão do responsável pelo projeto. O recorte deve valer também para as
  outras doenças, mas hoje só a ficha da tuberculose tem a pergunta. **Pendente:** buscar outra fonte (ISSUE #142).
- **Preenchimento, conferido em 25/12/2026** nos arquivos do DATASUS de Roraima (2012 a 2025): até 2014 quase nenhuma
  ficha tem resposta e não há nenhum "Sim"; a partir de 2015 a maioria tem. "Sim" entre as fichas com resposta de
  residentes em Roraima: 0 de 42 (440 fichas) de 2012 a 2014; 10 de 159 em 2015; 77 de 300 em 2019; 135 de 540 em 2025.
- **Códigos:** 1 é Sim e 2 é Não. Vazio, 0, 9 e qualquer outro contam como "não informado" e ficam fora da base, como nos
  outros recortes.
- **Percentual que engana:** quando há mais fichas sem resposta do que com resposta, a tela mostra os casos e a base, sem
  percentual. Sem isso, 2012 daria "0,0%" com 2 respostas. Com período anterior a 2015, a tela avisa.
- **Variável sensível no site publicado (25/12/2026):** depois da revisão da PR, o responsável pelo projeto decidiu incluir
  `POP_IMIG` em `servicos.CAMPOS_SENSIVEIS`. "Outras variáveis" entregava o número exato até por município. Agora a
  pergunta some com município ou regional e, sem eles, segue o corte "menos de 5". O modo local não muda.
- **API:** chave `imigrantes` dentro de `recortes`, em `/api/perfil`; `null` quando a ficha não tem o campo.

## Tarefas (teste primeiro, `uv run pytest` + `uv run ruff check .`, commit)

1. Consulta, cálculo e resposta de `/api/perfil`: `tests/test_recortes.py`.
2. Bloco na tela, com testes no navegador: `tests/test_recortes_navegador.py`.
3. "Sobre os dados", README e item 27 do roadmap.
4. Conferência na tela com a tuberculose e com um agravo sem o campo, 1366 px e 390 px.
5. Ajuste da revisão: `POP_IMIG` como variável sensível, em `tests/test_publicacao.py`, e "Outras variáveis" conferida no
   modo publicado, com e sem município.

## Riscos

- O preenchimento só foi conferido em Roraima; em outros estados pode ser diferente. A tela sempre mostra as fichas sem
  resposta.
- A pergunta não diz o país de origem nem há quanto tempo a pessoa está no Brasil.

## Fora do escopo

- Tabela por município, outros agravos (ISSUE #142), filtro novo na barra, taxa entre imigrantes (falta a população) e versão publicada.
